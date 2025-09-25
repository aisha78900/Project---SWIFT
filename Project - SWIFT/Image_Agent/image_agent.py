"""
SWIFT Image Selection and Management Agent
==========================================
Integrates MediCat and ROCO datasets for intelligent medical image selection
and embedding into SWIFT articles (SWIFT-R, SWIFT-C, SWIFT-G).

GitHub References:
- https://github.com/allenai/medicat
- https://github.com/razorx89/roco-dataset

Author: SWIFT Development Team
Date: January 2025
Version: 1.0
"""

import asyncio
import json
import logging
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

import numpy as np
import torch
from PIL import Image
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
from transformers import CLIPModel, CLIPProcessor
import spacy
from scispacy.linking import EntityLinker
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import aiofiles
import aiohttp
from tqdm.asyncio import tqdm

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# Data Models and Enums
# ============================================================================

class ImageModality(Enum):
    """Medical imaging modalities"""
    CT = "CT"
    MRI = "MRI"
    XRAY = "X-Ray"
    ULTRASOUND = "Ultrasound"
    PET = "PET"
    MAMMOGRAPHY = "Mammography"
    FLUOROSCOPY = "Fluoroscopy"
    ANGIOGRAPHY = "Angiography"
    GENERAL = "General Medical"
    CLINICAL_PHOTO = "Clinical Photography"
    MICROSCOPY = "Microscopy"
    ENDOSCOPY = "Endoscopy"

class ImageSource(Enum):
    """Image dataset sources"""
    MEDICAT = "MediCat"
    ROCO = "ROCO"
    CUSTOM = "Custom"

class RelevanceLevel(Enum):
    """Image relevance scoring"""
    PERFECT = 5  # Exact match to medical concept
    HIGH = 4     # Very relevant
    MEDIUM = 3   # Moderately relevant
    LOW = 2      # Somewhat relevant
    MINIMAL = 1  # Barely relevant

@dataclass
class MedicalImage:
    """Medical image metadata structure"""
    image_id: str
    source: ImageSource
    modality: ImageModality
    file_path: str
    caption: str
    pmid: Optional[str] = None
    umls_concepts: List[str] = field(default_factory=list)
    mesh_terms: List[str] = field(default_factory=list)
    anatomical_region: Optional[str] = None
    clinical_finding: Optional[str] = None
    embedding_vector: Optional[np.ndarray] = None
    quality_score: float = 0.0
    resolution: Tuple[int, int] = (0, 0)
    file_size_kb: int = 0
    date_added: datetime = field(default_factory=datetime.now)
    usage_count: int = 0
    inline_references: List[str] = field(default_factory=list)
    subfigures: List[Dict] = field(default_factory=list)

@dataclass
class ImageSearchQuery:
    """Query parameters for image search"""
    text_query: str
    medical_concepts: List[str] = field(default_factory=list)
    modality_filter: Optional[ImageModality] = None
    source_filter: Optional[ImageSource] = None
    min_quality_score: float = 0.0
    max_results: int = 10
    swift_module: str = "SWIFT-C"  # SWIFT-C, SWIFT-R, or SWIFT-G

@dataclass
class ImageSearchResult:
    """Search result with relevance scoring"""
    image: MedicalImage
    relevance_score: float
    concept_matches: List[str]
    explanation: str

# ============================================================================
# Database Manager
# ============================================================================

class ImageDatabaseManager:
    """Manages local SQLite/PostgreSQL database for medical images"""
    
    def __init__(self, db_path: str = "swift_images.db", use_postgres: bool = False):
        """
        Initialize database connection
        
        Args:
            db_path: Path to database file (SQLite) or connection string (PostgreSQL)
            use_postgres: Use PostgreSQL instead of SQLite
        """
        self.db_path = db_path
        self.use_postgres = use_postgres
        
        if use_postgres:
            self.engine = create_async_engine(
                f"postgresql+asyncpg://{db_path}",
                echo=False,
                pool_size=20,
                max_overflow=0
            )
        else:
            self.engine = create_async_engine(
                f"sqlite+aiosqlite:///{db_path}",
                echo=False
            )
        
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
        
    async def initialize_schema(self):
        """Create database tables and indexes"""
        
        create_images_table = """
        CREATE TABLE IF NOT EXISTS medical_images (
            image_id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            modality TEXT NOT NULL,
            file_path TEXT NOT NULL,
            caption TEXT,
            pmid TEXT,
            umls_concepts TEXT,
            mesh_terms TEXT,
            anatomical_region TEXT,
            clinical_finding TEXT,
            quality_score REAL DEFAULT 0.0,
            width INTEGER,
            height INTEGER,
            file_size_kb INTEGER,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            usage_count INTEGER DEFAULT 0,
            inline_references TEXT,
            subfigures TEXT,
            metadata JSON
        );
        """
        
        create_embeddings_table = """
        CREATE TABLE IF NOT EXISTS image_embeddings (
            image_id TEXT PRIMARY KEY,
            text_embedding BLOB,
            visual_embedding BLOB,
            combined_embedding BLOB,
            model_version TEXT,
            FOREIGN KEY (image_id) REFERENCES medical_images(image_id)
        );
        """
        
        create_concepts_table = """
        CREATE TABLE IF NOT EXISTS medical_concepts (
            concept_id TEXT PRIMARY KEY,
            concept_name TEXT NOT NULL,
            concept_type TEXT,
            umls_cui TEXT,
            mesh_id TEXT,
            description TEXT,
            synonyms TEXT,
            parent_concepts TEXT,
            child_concepts TEXT
        );
        """
        
        create_image_concepts_table = """
        CREATE TABLE IF NOT EXISTS image_concept_mappings (
            image_id TEXT,
            concept_id TEXT,
            confidence_score REAL,
            mapping_type TEXT,
            PRIMARY KEY (image_id, concept_id),
            FOREIGN KEY (image_id) REFERENCES medical_images(image_id),
            FOREIGN KEY (concept_id) REFERENCES medical_concepts(concept_id)
        );
        """
        
        create_usage_log_table = """
        CREATE TABLE IF NOT EXISTS image_usage_log (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id TEXT,
            swift_module TEXT,
            article_id TEXT,
            usage_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_feedback INTEGER,
            FOREIGN KEY (image_id) REFERENCES medical_images(image_id)
        );
        """
        
        # Create indexes for faster queries
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_modality ON medical_images(modality);",
            "CREATE INDEX IF NOT EXISTS idx_source ON medical_images(source);",
            "CREATE INDEX IF NOT EXISTS idx_pmid ON medical_images(pmid);",
            "CREATE INDEX IF NOT EXISTS idx_quality ON medical_images(quality_score);",
            "CREATE INDEX IF NOT EXISTS idx_anatomical ON medical_images(anatomical_region);",
            "CREATE INDEX IF NOT EXISTS idx_clinical ON medical_images(clinical_finding);",
            "CREATE INDEX IF NOT EXISTS idx_concept_mapping ON image_concept_mappings(concept_id);",
            "CREATE INDEX IF NOT EXISTS idx_usage_image ON image_usage_log(image_id);",
            "CREATE INDEX IF NOT EXISTS idx_usage_module ON image_usage_log(swift_module);"
        ]
        
        async with self.async_session() as session:
            # Create tables
            await session.execute(text(create_images_table))
            await session.execute(text(create_embeddings_table))
            await session.execute(text(create_concepts_table))
            await session.execute(text(create_image_concepts_table))
            await session.execute(text(create_usage_log_table))
            
            # Create indexes
            for index_query in indexes:
                await session.execute(text(index_query))
            
            await session.commit()
            
        logger.info("Database schema initialized successfully")

    async def insert_image(self, image: MedicalImage) -> bool:
        """Insert or update image metadata in database"""
        
        query = """
        INSERT OR REPLACE INTO medical_images (
            image_id, source, modality, file_path, caption, pmid,
            umls_concepts, mesh_terms, anatomical_region, clinical_finding,
            quality_score, width, height, file_size_kb, date_added,
            usage_count, inline_references, subfigures
        ) VALUES (
            :image_id, :source, :modality, :file_path, :caption, :pmid,
            :umls_concepts, :mesh_terms, :anatomical_region, :clinical_finding,
            :quality_score, :width, :height, :file_size_kb, :date_added,
            :usage_count, :inline_references, :subfigures
        )
        """
        
        async with self.async_session() as session:
            try:
                await session.execute(text(query), {
                    'image_id': image.image_id,
                    'source': image.source.value,
                    'modality': image.modality.value,
                    'file_path': image.file_path,
                    'caption': image.caption,
                    'pmid': image.pmid,
                    'umls_concepts': json.dumps(image.umls_concepts),
                    'mesh_terms': json.dumps(image.mesh_terms),
                    'anatomical_region': image.anatomical_region,
                    'clinical_finding': image.clinical_finding,
                    'quality_score': image.quality_score,
                    'width': image.resolution[0],
                    'height': image.resolution[1],
                    'file_size_kb': image.file_size_kb,
                    'date_added': image.date_added,
                    'usage_count': image.usage_count,
                    'inline_references': json.dumps(image.inline_references),
                    'subfigures': json.dumps(image.subfigures)
                })
                await session.commit()
                return True
            except Exception as e:
                logger.error(f"Error inserting image {image.image_id}: {e}")
                await session.rollback()
                return False

    async def search_images(self, query: ImageSearchQuery) -> List[MedicalImage]:
        """Search images based on query parameters"""
        
        base_query = """
        SELECT * FROM medical_images WHERE 1=1
        """
        
        conditions = []
        params = {}
        
        if query.modality_filter:
            conditions.append("modality = :modality")
            params['modality'] = query.modality_filter.value
            
        if query.source_filter:
            conditions.append("source = :source")
            params['source'] = query.source_filter.value
            
        if query.min_quality_score > 0:
            conditions.append("quality_score >= :min_quality")
            params['min_quality'] = query.min_quality_score
            
        if conditions:
            base_query += " AND " + " AND ".join(conditions)
            
        base_query += " ORDER BY quality_score DESC, usage_count DESC"
        base_query += f" LIMIT {query.max_results}"
        
        async with self.async_session() as session:
            result = await session.execute(text(base_query), params)
            rows = result.fetchall()
            
            images = []
            for row in rows:
                image = self._row_to_image(row)
                images.append(image)
                
            return images
    
    def _row_to_image(self, row) -> MedicalImage:
        """Convert database row to MedicalImage object"""
        return MedicalImage(
            image_id=row[0],
            source=ImageSource(row[1]),
            modality=ImageModality(row[2]),
            file_path=row[3],
            caption=row[4],
            pmid=row[5],
            umls_concepts=json.loads(row[6]) if row[6] else [],
            mesh_terms=json.loads(row[7]) if row[7] else [],
            anatomical_region=row[8],
            clinical_finding=row[9],
            quality_score=row[10],
            resolution=(row[11], row[12]),
            file_size_kb=row[13],
            date_added=row[14],
            usage_count=row[15],
            inline_references=json.loads(row[16]) if row[16] else [],
            subfigures=json.loads(row[17]) if row[17] else []
        )

# ============================================================================
# Vector Index Manager
# ============================================================================

class VectorIndexManager:
    """Manages FAISS vector indexes for semantic image search"""
    
    def __init__(self, embedding_dim: int = 768):
        """
        Initialize vector index manager
        
        Args:
            embedding_dim: Dimension of embedding vectors
        """
        self.embedding_dim = embedding_dim
        self.text_index = None
        self.visual_index = None
        self.combined_index = None
        self.id_map = {}  # Maps FAISS index to image_id
        
        # Initialize indexes
        self._initialize_indexes()
        
    def _initialize_indexes(self):
        """Create FAISS indexes"""
        # Using IndexFlatIP for inner product (cosine similarity after L2 normalization)
        self.text_index = faiss.IndexFlatIP(self.embedding_dim)
        self.visual_index = faiss.IndexFlatIP(self.embedding_dim)
        self.combined_index = faiss.IndexFlatIP(self.embedding_dim * 2)
        
        logger.info(f"Initialized FAISS indexes with dimension {self.embedding_dim}")
        
    def add_embeddings(self, image_id: str, text_emb: np.ndarray, 
                       visual_emb: np.ndarray = None):
        """Add embeddings to indexes"""
        
        # L2 normalize for cosine similarity
        text_emb = text_emb / np.linalg.norm(text_emb)
        
        # Add to text index
        idx = self.text_index.ntotal
        self.text_index.add(text_emb.reshape(1, -1))
        self.id_map[idx] = image_id
        
        if visual_emb is not None:
            visual_emb = visual_emb / np.linalg.norm(visual_emb)
            self.visual_index.add(visual_emb.reshape(1, -1))
            
            # Combined embedding
            combined = np.concatenate([text_emb, visual_emb])
            combined = combined / np.linalg.norm(combined)
            self.combined_index.add(combined.reshape(1, -1))
            
    def search(self, query_embedding: np.ndarray, k: int = 10, 
              index_type: str = "text") -> List[Tuple[str, float]]:
        """
        Search for similar images
        
        Args:
            query_embedding: Query vector
            k: Number of results
            index_type: Which index to search ("text", "visual", "combined")
            
        Returns:
            List of (image_id, similarity_score) tuples
        """
        
        # Select index
        if index_type == "text":
            index = self.text_index
        elif index_type == "visual":
            index = self.visual_index
        else:
            index = self.combined_index
            
        # L2 normalize query
        query_embedding = query_embedding / np.linalg.norm(query_embedding)
        
        # Search
        scores, indices = index.search(query_embedding.reshape(1, -1), k)
        
        # Map back to image IDs
        results = []
        for i, idx in enumerate(indices[0]):
            if idx in self.id_map:
                results.append((self.id_map[idx], float(scores[0][i])))
                
        return results
    
    def save_index(self, path: str):
        """Save indexes to disk"""
        faiss.write_index(self.text_index, f"{path}_text.index")
        faiss.write_index(self.visual_index, f"{path}_visual.index")
        faiss.write_index(self.combined_index, f"{path}_combined.index")
        
        with open(f"{path}_idmap.json", 'w') as f:
            json.dump(self.id_map, f)
            
    def load_index(self, path: str):
        """Load indexes from disk"""
        self.text_index = faiss.read_index(f"{path}_text.index")
        self.visual_index = faiss.read_index(f"{path}_visual.index")
        self.combined_index = faiss.read_index(f"{path}_combined.index")
        
        with open(f"{path}_idmap.json", 'r') as f:
            self.id_map = json.load(f)
            # Convert string keys back to integers
            self.id_map = {int(k): v for k, v in self.id_map.items()}

# ============================================================================
# Dataset Processors
# ============================================================================

class MediCatProcessor:
    """Processes MediCat dataset for SWIFT integration"""
    
    def __init__(self, medicat_path: str, db_manager: ImageDatabaseManager):
        """
        Initialize MediCat processor
        
        Args:
            medicat_path: Path to MediCat dataset
            db_manager: Database manager instance
        """
        self.medicat_path = Path(medicat_path)
        self.db_manager = db_manager
        self.images_dir = self.medicat_path / "images"
        self.annotations_dir = self.medicat_path / "annotations"
        
    async def process_dataset(self, batch_size: int = 100):
        """Process entire MediCat dataset"""
        
        logger.info("Starting MediCat dataset processing...")
        
        # Load annotations
        annotations = self._load_annotations()
        
        # Process in batches
        total = len(annotations)
        for i in range(0, total, batch_size):
            batch = annotations[i:i+batch_size]
            await self._process_batch(batch)
            logger.info(f"Processed {min(i+batch_size, total)}/{total} images")
            
        logger.info("MediCat processing complete")
        
    def _load_annotations(self) -> List[Dict]:
        """Load all annotation files"""
        
        annotations = []
        annotation_files = list(self.annotations_dir.glob("*.json"))
        
        for ann_file in annotation_files:
            with open(ann_file, 'r') as f:
                data = json.load(f)
                annotations.extend(data)
                
        return annotations
    
    async def _process_batch(self, batch: List[Dict]):
        """Process a batch of images"""
        
        for item in batch:
            try:
                image = self._create_medical_image(item)
                await self.db_manager.insert_image(image)
            except Exception as e:
                logger.error(f"Error processing image {item.get('image_id')}: {e}")
                
    def _create_medical_image(self, item: Dict) -> MedicalImage:
        """Create MedicalImage object from MediCat annotation"""
        
        # Generate unique ID
        image_id = f"medicat_{item.get('pmcid', '')}_{item.get('figure_id', '')}"
        
        # Determine modality from caption/text
        modality = self._detect_modality(item.get('caption', ''))
        
        # Extract inline references
        inline_refs = item.get('inline_references', [])
        
        # Extract subfigures
        subfigures = item.get('subfigures', [])
        
        return MedicalImage(
            image_id=image_id,
            source=ImageSource.MEDICAT,
            modality=modality,
            file_path=str(self.images_dir / item.get('image_filename', '')),
            caption=item.get('caption', ''),
            pmid=item.get('pmid'),
            inline_references=inline_refs,
            subfigures=subfigures,
            quality_score=self._calculate_quality_score(item)
        )
    
    def _detect_modality(self, text: str) -> ImageModality:
        """Detect imaging modality from text"""
        
        text_lower = text.lower()
        
        modality_keywords = {
            ImageModality.CT: ['ct', 'computed tomography', 'ct scan'],
            ImageModality.MRI: ['mri', 'magnetic resonance', 'mr imaging'],
            ImageModality.XRAY: ['x-ray', 'xray', 'radiograph', 'chest x-ray'],
            ImageModality.ULTRASOUND: ['ultrasound', 'sonography', 'ultrasonography'],
            ImageModality.PET: ['pet', 'positron emission'],
            ImageModality.MAMMOGRAPHY: ['mammography', 'mammogram'],
            ImageModality.FLUOROSCOPY: ['fluoroscopy', 'fluoroscopic'],
            ImageModality.ANGIOGRAPHY: ['angiography', 'angiogram'],
            ImageModality.MICROSCOPY: ['microscopy', 'microscopic', 'histology'],
            ImageModality.ENDOSCOPY: ['endoscopy', 'endoscopic'],
            ImageModality.CLINICAL_PHOTO: ['photograph', 'clinical photo']
        }
        
        for modality, keywords in modality_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return modality
                
        return ImageModality.GENERAL
    
    def _calculate_quality_score(self, item: Dict) -> float:
        """Calculate quality score for image"""
        
        score = 0.0
        
        # Has caption
        if item.get('caption'):
            score += 2.0
            
        # Has inline references
        if item.get('inline_references'):
            score += 1.5
            
        # Has subfigures (indicates detailed annotation)
        if item.get('subfigures'):
            score += 1.0
            
        # Has PMID (published paper)
        if item.get('pmid'):
            score += 0.5
            
        # Normalize to 0-5 scale
        return min(score, 5.0)

class ROCOProcessor:
    """Processes ROCO dataset for SWIFT integration"""
    
    def __init__(self, roco_path: str, db_manager: ImageDatabaseManager):
        """
        Initialize ROCO processor
        
        Args:
            roco_path: Path to ROCO dataset
            db_manager: Database manager instance
        """
        self.roco_path = Path(roco_path)
        self.db_manager = db_manager
        
    async def process_dataset(self, batch_size: int = 100):
        """Process entire ROCO dataset"""
        
        logger.info("Starting ROCO dataset processing...")
        
        # Process train and test sets
        for split in ['train', 'test', 'validation']:
            split_dir = self.roco_path / split
            if split_dir.exists():
                await self._process_split(split_dir, split, batch_size)
                
        logger.info("ROCO processing complete")
        
    async def _process_split(self, split_dir: Path, split_name: str, 
                            batch_size: int):
        """Process a dataset split"""
        
        # Load metadata
        metadata_file = split_dir / f"radiology_{split_name}.csv"
        if not metadata_file.exists():
            logger.warning(f"Metadata file not found: {metadata_file}")
            return
            
        df = pd.read_csv(metadata_file)
        
        # Process in batches
        total = len(df)
        for i in range(0, total, batch_size):
            batch = df.iloc[i:i+batch_size]
            await self._process_batch(batch, split_dir)
            logger.info(f"Processed {min(i+batch_size, total)}/{total} {split_name} images")
            
    async def _process_batch(self, batch: pd.DataFrame, split_dir: Path):
        """Process a batch of ROCO images"""
        
        for _, row in batch.iterrows():
            try:
                image = self._create_medical_image(row, split_dir)
                await self.db_manager.insert_image(image)
            except Exception as e:
                logger.error(f"Error processing ROCO image {row.get('ID')}: {e}")
                
    def _create_medical_image(self, row: pd.Series, split_dir: Path) -> MedicalImage:
        """Create MedicalImage object from ROCO data"""
        
        # Parse UMLS concepts
        umls_concepts = []
        if pd.notna(row.get('UMLS_CUIs')):
            umls_concepts = str(row['UMLS_CUIs']).split(';')
            
        # Parse modality
        modality = self._parse_roco_modality(row.get('modality', ''))
        
        return MedicalImage(
            image_id=f"roco_{row['ID']}",
            source=ImageSource.ROCO,
            modality=modality,
            file_path=str(split_dir / "images" / f"{row['ID']}.jpg"),
            caption=row.get('caption', ''),
            pmid=str(row.get('pmid')) if pd.notna(row.get('pmid')) else None,
            umls_concepts=umls_concepts,
            quality_score=self._calculate_roco_quality(row)
        )
    
    def _parse_roco_modality(self, modality_str: str) -> ImageModality:
        """Parse ROCO modality string"""
        
        modality_map = {
            'ct': ImageModality.CT,
            'mr': ImageModality.MRI,
            'mri': ImageModality.MRI,
            'x-ray': ImageModality.XRAY,
            'xr': ImageModality.XRAY,
            'ultrasound': ImageModality.ULTRASOUND,
            'us': ImageModality.ULTRASOUND,
            'pet': ImageModality.PET,
            'mammography': ImageModality.MAMMOGRAPHY,
            'fluoroscopy': ImageModality.FLUOROSCOPY,
            'angiography': ImageModality.ANGIOGRAPHY
        }
        
        modality_lower = str(modality_str).lower()
        return modality_map.get(modality_lower, ImageModality.GENERAL)
    
    def _calculate_roco_quality(self, row: pd.Series) -> float:
        """Calculate quality score for ROCO image"""
        
        score = 2.5  # Base score for ROCO (radiology-specific)
        
        # Has UMLS concepts
        if pd.notna(row.get('UMLS_CUIs')):
            score += 1.5
            
        # Has semantic types
        if pd.notna(row.get('UMLS_SemTypes')):
            score += 0.5
            
        # Has PMID
        if pd.notna(row.get('pmid')):
            score += 0.5
            
        return min(score, 5.0)

# ============================================================================
# Embedding Generator
# ============================================================================

class EmbeddingGenerator:
    """Generates embeddings for images and text"""
    
    def __init__(self, device: str = None):
        """
        Initialize embedding models
        
        Args:
            device: Device to use ('cuda' or 'cpu')
        """
        if device is None:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        else:
            self.device = device
            
        logger.info(f"Initializing embedding models on {self.device}")
        
        # Text embedding model (BioBERT or SciBERT)
        self.text_model = SentenceTransformer('allenai/scibert_scivocab_uncased')
        self.text_model.to(self.device)
        
        # Visual embedding model (CLIP)
        self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
        self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        self.clip_model.to(self.device)
        
        # Medical NLP model
        self.nlp = spacy.load("en_core_sci_md")
        self.nlp.add_pipe("scispacy_linker", config={"resolve_abbreviations": True, 
                                                     "linker_name": "umls"})
        
    def generate_text_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text"""
        
        with torch.no_grad():
            embedding = self.text_model.encode(text, convert_to_numpy=True)
            
        return embedding
    
    def generate_visual_embedding(self, image_path: str) -> np.ndarray:
        """Generate embedding for image"""
        
        try:
            image = Image.open(image_path).convert('RGB')
            
            with torch.no_grad():
                inputs = self.clip_processor(images=image, return_tensors="pt")
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
                outputs = self.clip_model.get_image_features(**inputs)
                embedding = outputs.cpu().numpy().squeeze()
                
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating visual embedding for {image_path}: {e}")
            return np.zeros(512)  # Return zero vector on error
    
    def extract_medical_concepts(self, text: str) -> Dict[str, List[str]]:
        """Extract medical concepts from text"""
        
        doc = self.nlp(text)
        
        concepts = {
            'umls_concepts': [],
            'entities': [],
            'mesh_terms': []
        }
        
        # Extract named entities
        for ent in doc.ents:
            concepts['entities'].append({
                'text': ent.text,
                'label': ent.label_
            })
            
            # Get UMLS concepts if available
            if hasattr(ent, 'kb_id_') and ent.kb_id_:
                concepts['umls_concepts'].append(ent.kb_id_)
                
        return concepts

# ============================================================================
# Main Image Agent
# ============================================================================

class SWIFTImageAgent:
    """Main agent for image selection and management in SWIFT platform"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize SWIFT Image Agent
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        
        # Initialize components
        self.db_manager = ImageDatabaseManager(
            config.get('db_path', 'swift_images.db'),
            config.get('use_postgres', False)
        )
        
        self.vector_manager = VectorIndexManager(
            config.get('embedding_dim', 768)
        )
        
        self.embedding_generator = EmbeddingGenerator(
            config.get('device', None)
        )
        
        # Initialize processors
        if config.get('medicat_path'):
            self.medicat_processor = MediCatProcessor(
                config['medicat_path'],
                self.db_manager
            )
            
        if config.get('roco_path'):
            self.roco_processor = ROCOProcessor(
                config['roco_path'],
                self.db_manager
            )
            
        self.initialized = False
        
    async def initialize(self):
        """Initialize agent and database"""
        
        if self.initialized:
            return
            
        logger.info("Initializing SWIFT Image Agent...")
        
        # Initialize database schema
        await self.db_manager.initialize_schema()
        
        # Load or build vector indexes
        index_path = self.config.get('index_path', 'swift_image_index')
        if Path(f"{index_path}_idmap.json").exists():
            logger.info("Loading existing vector indexes...")
            self.vector_manager.load_index(index_path)
        else:
            logger.info("Vector indexes will be built during dataset processing")
            
        self.initialized = True
        logger.info("SWIFT Image Agent initialized successfully")
        
    async def process_datasets(self):
        """Process MediCat and ROCO datasets"""
        
        if not self.initialized:
            await self.initialize()
            
        # Process MediCat
        if hasattr(self, 'medicat_processor'):
            logger.info("Processing MediCat dataset...")
            await self.medicat_processor.process_dataset()
            
        # Process ROCO
        if hasattr(self, 'roco_processor'):
            logger.info("Processing ROCO dataset...")
            await self.roco_processor.process_dataset()
            
        # Build embeddings and indexes
        await self._build_embeddings()
        
        # Save indexes
        index_path = self.config.get('index_path', 'swift_image_index')
        self.vector_manager.save_index(index_path)
        
        logger.info("Dataset processing complete")
        
    async def _build_embeddings(self):
        """Generate embeddings for all images"""
        
        logger.info("Building embeddings for all images...")
        
        # Get all images from database
        query = ImageSearchQuery(
            text_query="",
            max_results=1000000  # Get all
        )
        images = await self.db_manager.search_images(query)
        
        # Process in batches
        batch_size = 100
        for i in range(0, len(images), batch_size):
            batch = images[i:i+batch_size]
            
            for image in batch:
                try:
                    # Generate text embedding from caption
                    if image.caption:
                        text_emb = self.embedding_generator.generate_text_embedding(
                            image.caption
                        )
                        
                        # Generate visual embedding if file exists
                        visual_emb = None
                        if Path(image.file_path).exists():
                            visual_emb = self.embedding_generator.generate_visual_embedding(
                                image.file_path
                            )
                            
                        # Add to index
                        self.vector_manager.add_embeddings(
                            image.image_id,
                            text_emb,
                            visual_emb
                        )
                        
                except Exception as e:
                    logger.error(f"Error generating embeddings for {image.image_id}: {e}")
                    
            logger.info(f"Processed embeddings for {min(i+batch_size, len(images))}/{len(images)} images")
            
    async def search_images(self, query: ImageSearchQuery) -> List[ImageSearchResult]:
        """
        Search for relevant medical images
        
        Args:
            query: Search query parameters
            
        Returns:
            List of search results with relevance scores
        """
        
        if not self.initialized:
            await self.initialize()
            
        results = []
        
        # Extract medical concepts from query
        concepts = self.embedding_generator.extract_medical_concepts(query.text_query)
        
        # Generate query embedding
        query_embedding = self.embedding_generator.generate_text_embedding(query.text_query)
        
        # Search vector index
        vector_results = self.vector_manager.search(
            query_embedding,
            k=query.max_results * 2,  # Get more for filtering
            index_type="text"
        )
        
        # Get full image data and calculate final scores
        for image_id, similarity_score in vector_results:
            # Get image from database
            db_query = f"SELECT * FROM medical_images WHERE image_id = '{image_id}'"
            async with self.db_manager.async_session() as session:
                result = await session.execute(text(db_query))
                row = result.fetchone()
                
                if row:
                    image = self.db_manager._row_to_image(row)
                    
                    # Apply filters
                    if query.modality_filter and image.modality != query.modality_filter:
                        continue
                        
                    if query.source_filter and image.source != query.source_filter:
                        continue
                        
                    if image.quality_score < query.min_quality_score:
                        continue
                        
                    # Calculate relevance score
                    relevance_score = self._calculate_relevance(
                        image, query, concepts, similarity_score
                    )
                    
                    # Find concept matches
                    concept_matches = self._find_concept_matches(
                        image, concepts['umls_concepts']
                    )
                    
                    # Generate explanation
                    explanation = self._generate_explanation(
                        image, query, concept_matches, relevance_score
                    )
                    
                    results.append(ImageSearchResult(
                        image=image,
                        relevance_score=relevance_score,
                        concept_matches=concept_matches,
                        explanation=explanation
                    ))
                    
        # Sort by relevance score
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        # Return top results
        return results[:query.max_results]
    
    def _calculate_relevance(self, image: MedicalImage, query: ImageSearchQuery,
                            concepts: Dict, similarity_score: float) -> float:
        """Calculate final relevance score"""
        
        score = similarity_score * 0.5  # Base similarity weight
        
        # Concept matching bonus
        query_umls = set(concepts.get('umls_concepts', []))
        image_umls = set(image.umls_concepts)
        
        if query_umls and image_umls:
            overlap = len(query_umls & image_umls)
            if overlap > 0:
                score += 0.2 * min(overlap / len(query_umls), 1.0)
                
        # Module-specific bonus
        if query.swift_module == "SWIFT-R" and image.modality != ImageModality.GENERAL:
            score += 0.1  # Bonus for specific radiology modality
            
        # Quality score factor
        score += 0.1 * (image.quality_score / 5.0)
        
        # Source preference
        if query.swift_module == "SWIFT-R" and image.source == ImageSource.ROCO:
            score += 0.1  # ROCO preference for radiology
            
        return min(score, 1.0)  # Cap at 1.0
    
    def _find_concept_matches(self, image: MedicalImage, 
                             query_concepts: List[str]) -> List[str]:
        """Find matching medical concepts"""
        
        matches = []
        
        image_concepts = set(image.umls_concepts)
        query_concepts = set(query_concepts)
        
        # Direct matches
        direct_matches = image_concepts & query_concepts
        matches.extend(direct_matches)
        
        # TODO: Add semantic similarity matching using UMLS relationships
        
        return list(set(matches))
    
    def _generate_explanation(self, image: MedicalImage, query: ImageSearchQuery,
                             concept_matches: List[str], relevance_score: float) -> str:
        """Generate explanation for why image was selected"""
        
        explanation_parts = []
        
        # Relevance level
        if relevance_score >= 0.8:
            explanation_parts.append("Highly relevant match")
        elif relevance_score >= 0.6:
            explanation_parts.append("Good match")
        else:
            explanation_parts.append("Partial match")
            
        # Concept matches
        if concept_matches:
            explanation_parts.append(f"Matches {len(concept_matches)} medical concepts")
            
        # Modality match
        if query.modality_filter and image.modality == query.modality_filter:
            explanation_parts.append(f"Correct modality: {image.modality.value}")
            
        # Quality
        if image.quality_score >= 4.0:
            explanation_parts.append("High quality annotation")
            
        return " | ".join(explanation_parts)
    
    async def select_images_for_article(self, article_content: str, 
                                       swift_module: str,
                                       max_images: int = 5) -> List[ImageSearchResult]:
        """
        Select best images for a SWIFT article
        
        Args:
            article_content: The article text
            swift_module: SWIFT-C, SWIFT-R, or SWIFT-G
            max_images: Maximum number of images to select
            
        Returns:
            List of selected images with metadata
        """
        
        # Extract key concepts from article
        concepts = self.embedding_generator.extract_medical_concepts(article_content)
        
        # Determine modality preference based on module
        modality_filter = None
        if swift_module == "SWIFT-R":
            # Try to detect modality from article
            modality_filter = self._detect_article_modality(article_content)
            
        # Create search query
        query = ImageSearchQuery(
            text_query=self._extract_key_sentences(article_content),
            medical_concepts=concepts['umls_concepts'],
            modality_filter=modality_filter,
            min_quality_score=3.0,  # Minimum quality threshold
            max_results=max_images * 2,  # Get extra for diversity selection
            swift_module=swift_module
        )
        
        # Search for images
        search_results = await self.search_images(query)
        
        # Select diverse set
        selected = self._select_diverse_images(search_results, max_images)
        
        # Log usage
        for result in selected:
            await self._log_image_usage(result.image.image_id, swift_module)
            
        return selected
    
    def _extract_key_sentences(self, text: str, max_sentences: int = 3) -> str:
        """Extract key sentences from article for search"""
        
        # Simple extraction - take first paragraph or key findings section
        lines = text.split('\n')
        key_lines = []
        
        for line in lines:
            if any(keyword in line.lower() for keyword in 
                  ['key finding', 'diagnosis', 'treatment', 'conclusion']):
                key_lines.append(line)
                
        if not key_lines:
            # Take first non-empty lines
            key_lines = [line for line in lines if line.strip()][:max_sentences]
            
        return ' '.join(key_lines[:max_sentences])
    
    def _detect_article_modality(self, text: str) -> Optional[ImageModality]:
        """Detect primary imaging modality from article text"""
        
        text_lower = text.lower()
        
        # Count modality mentions
        modality_counts = {}
        
        for modality in ImageModality:
            if modality == ImageModality.GENERAL:
                continue
                
            keywords = self._get_modality_keywords(modality)
            count = sum(text_lower.count(keyword) for keyword in keywords)
            
            if count > 0:
                modality_counts[modality] = count
                
        # Return most mentioned modality
        if modality_counts:
            return max(modality_counts, key=modality_counts.get)
            
        return None
    
    def _get_modality_keywords(self, modality: ImageModality) -> List[str]:
        """Get keywords for a modality"""
        
        keywords = {
            ImageModality.CT: ['ct', 'computed tomography'],
            ImageModality.MRI: ['mri', 'magnetic resonance'],
            ImageModality.XRAY: ['x-ray', 'radiograph'],
            ImageModality.ULTRASOUND: ['ultrasound', 'sonography'],
            ImageModality.PET: ['pet scan', 'positron emission'],
            ImageModality.MAMMOGRAPHY: ['mammography', 'mammogram'],
            ImageModality.FLUOROSCOPY: ['fluoroscopy'],
            ImageModality.ANGIOGRAPHY: ['angiography', 'angiogram']
        }
        
        return keywords.get(modality, [])
    
    def _select_diverse_images(self, results: List[ImageSearchResult], 
                              max_images: int) -> List[ImageSearchResult]:
        """Select diverse set of images avoiding redundancy"""
        
        if len(results) <= max_images:
            return results
            
        selected = []
        used_modalities = set()
        used_findings = set()
        
        for result in results:
            # Skip if we already have this modality (for diversity)
            if len(selected) > 0 and result.image.modality in used_modalities:
                if len(selected) >= max_images // 2:  # Allow some duplicates
                    continue
                    
            # Skip if clinical finding is too similar
            if result.image.clinical_finding and result.image.clinical_finding in used_findings:
                continue
                
            selected.append(result)
            used_modalities.add(result.image.modality)
            
            if result.image.clinical_finding:
                used_findings.add(result.image.clinical_finding)
                
            if len(selected) >= max_images:
                break
                
        return selected
    
    async def _log_image_usage(self, image_id: str, swift_module: str):
        """Log image usage for analytics"""
        
        query = """
        INSERT INTO image_usage_log (image_id, swift_module, article_id)
        VALUES (:image_id, :swift_module, :article_id)
        """
        
        async with self.db_manager.async_session() as session:
            await session.execute(text(query), {
                'image_id': image_id,
                'swift_module': swift_module,
                'article_id': f"{swift_module}_{datetime.now().isoformat()}"
            })
            
            # Update usage count
            update_query = """
            UPDATE medical_images 
            SET usage_count = usage_count + 1 
            WHERE image_id = :image_id
            """
            await session.execute(text(update_query), {'image_id': image_id})
            
            await session.commit()

# ============================================================================
# Main execution and testing
# ============================================================================

async def main():
    """Main function for testing and initialization"""
    
    # Configuration
    config = {
        'db_path': 'swift_images.db',
        'use_postgres': False,
        'medicat_path': '/path/to/medicat/dataset',
        'roco_path': '/path/to/roco/dataset',
        'index_path': 'swift_image_index',
        'embedding_dim': 768,
        'device': 'cuda' if torch.cuda.is_available() else 'cpu'
    }
    
    # Initialize agent
    agent = SWIFTImageAgent(config)
    await agent.initialize()
    
    # Process datasets (run once for initial setup)
    # await agent.process_datasets()
    
    # Test search
    test_query = ImageSearchQuery(
        text_query="chest x-ray showing pneumonia with consolidation",
        modality_filter=ImageModality.XRAY,
        min_quality_score=3.0,
        max_results=5,
        swift_module="SWIFT-R"
    )
    
    results = await agent.search_images(test_query)
    
    print(f"Found {len(results)} images:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Image ID: {result.image.image_id}")
        print(f"   Source: {result.image.source.value}")
        print(f"   Modality: {result.image.modality.value}")
        print(f"   Relevance: {result.relevance_score:.3f}")
        print(f"   Explanation: {result.explanation}")
        print(f"   Caption: {result.image.caption[:100]}...")

if __name__ == "__main__":
    asyncio.run(main())
