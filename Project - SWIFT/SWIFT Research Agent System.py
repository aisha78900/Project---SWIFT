"""
SWIFT Research Agent System
===========================
A hierarchical, modular research system for medical literature discovery, analysis, and synthesis.
Implements the SWIFT-R, SWIFT-C, and SWIFT-G strategies with multi-database support.

Repository References:
- https://github.com/allenai/medicat
- https://github.com/razorx89/roco-dataset
- https://github.com/HKUDS/AI-Researcher
"""

import asyncio
import hashlib
import json
import logging
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from urllib.parse import quote
import aiohttp
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from collections import defaultdict
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# ============================================================================
# Data Models and Enums
# ============================================================================

class ModuleType(Enum):
    """SWIFT module types"""
    CLINICAL = "SWIFT-C"
    RADIOLOGY = "SWIFT-R"
    GUIDELINES = "SWIFT-G"


class EvidenceLevel(Enum):
    """Medical evidence levels"""
    SYSTEMATIC_REVIEW = (1, "1a", 10)
    RCT = (2, "1b", 8)
    COHORT_STUDY = (3, "2a", 6)
    CASE_CONTROL = (4, "2b", 4)
    CASE_SERIES = (5, "3", 2)
    EXPERT_OPINION = (6, "4", 1)
    
    def __init__(self, order: int, label: str, score: int):
        self.order = order
        self.label = label
        self.score = score


class SourceType(Enum):
    """Research source types"""
    PUBMED = "pubmed"
    NCBI_BOOKSHELF = "bookshelf"
    EUROPE_PMC = "europe_pmc"
    CLINICAL_TRIALS = "clinical_trials"
    ROCO_DATASET = "roco"
    MEDICAT = "medicat"


@dataclass
class MedicalPaper:
    """Represents a medical research paper"""
    pmid: Optional[str] = None
    title: str = ""
    abstract: str = ""
    authors: List[str] = field(default_factory=list)
    journal: str = ""
    year: int = 0
    doi: Optional[str] = None
    mesh_terms: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    evidence_level: Optional[EvidenceLevel] = None
    citations: int = 0
    full_text_available: bool = False
    source: SourceType = SourceType.PUBMED
    relevance_score: float = 0.0
    clinical_relevance: float = 0.0
    url: Optional[str] = None
    
    def __hash__(self):
        """Hash based on DOI or PMID for deduplication"""
        if self.doi:
            return hash(self.doi)
        elif self.pmid:
            return hash(self.pmid)
        else:
            return hash(self.title.lower())


@dataclass
class Reference:
    """Represents a textbook or reference material"""
    book_id: str
    title: str
    chapter: Optional[str] = None
    authors: List[str] = field(default_factory=list)
    publisher: str = ""
    year: int = 0
    content_snippet: str = ""
    url: Optional[str] = None
    source: SourceType = SourceType.NCBI_BOOKSHELF
    relevance_score: float = 0.0


@dataclass
class ResearchQuery:
    """Structured research query"""
    raw_query: str
    module_type: ModuleType
    medical_concepts: List[str] = field(default_factory=list)
    mesh_terms: List[str] = field(default_factory=list)
    date_range: Optional[Tuple[datetime, datetime]] = None
    evidence_levels: List[EvidenceLevel] = field(default_factory=list)
    limit: int = 100
    include_preprints: bool = False
    require_full_text: bool = False


@dataclass
class ResearchResults:
    """Aggregated research results"""
    papers: List[MedicalPaper] = field(default_factory=list)
    references: List[Reference] = field(default_factory=list)
    key_findings: List[str] = field(default_factory=list)
    themes: Dict[str, List[str]] = field(default_factory=dict)
    evidence_summary: Dict[EvidenceLevel, int] = field(default_factory=dict)
    total_results: int = 0
    search_time: float = 0.0
    sources_searched: List[SourceType] = field(default_factory=list)


# ============================================================================
# Cache Management
# ============================================================================

class CacheManager:
    """Three-tier caching system"""
    
    def __init__(self):
        self.memory_cache = {}  # L1: In-memory
        self.memory_ttl = 3600  # 1 hour
        self.redis_cache = None  # L2: Redis (optional)
        self.db_cache = {}  # L3: Database simulation
        self.db_ttl = 604800  # 7 days
        
    def _generate_key(self, query: str, source: str) -> str:
        """Generate cache key from query and source"""
        return hashlib.md5(f"{query}:{source}".encode()).hexdigest()
    
    async def get(self, query: str, source: str) -> Optional[Any]:
        """Get from cache"""
        key = self._generate_key(query, source)
        
        # Check L1
        if key in self.memory_cache:
            entry = self.memory_cache[key]
            if datetime.now() < entry['expires']:
                logger.debug(f"L1 cache hit for {key}")
                return entry['data']
        
        # Check L3
        if key in self.db_cache:
            entry = self.db_cache[key]
            if datetime.now() < entry['expires']:
                logger.debug(f"L3 cache hit for {key}")
                # Promote to L1
                self.memory_cache[key] = {
                    'data': entry['data'],
                    'expires': datetime.now() + timedelta(seconds=self.memory_ttl)
                }
                return entry['data']
        
        return None
    
    async def set(self, query: str, source: str, data: Any):
        """Set cache entry"""
        key = self._generate_key(query, source)
        
        # Set L1
        self.memory_cache[key] = {
            'data': data,
            'expires': datetime.now() + timedelta(seconds=self.memory_ttl)
        }
        
        # Set L3
        self.db_cache[key] = {
            'data': data,
            'expires': datetime.now() + timedelta(seconds=self.db_ttl)
        }


# ============================================================================
# Base Agent Classes
# ============================================================================

class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, cache_manager: Optional[CacheManager] = None):
        self.cache_manager = cache_manager or CacheManager()
        self.rate_limiter = RateLimiter()
        
    @abstractmethod
    async def search(self, query: ResearchQuery) -> Union[List[MedicalPaper], List[Reference]]:
        """Execute search"""
        pass
    
    @abstractmethod
    def get_source_type(self) -> SourceType:
        """Get agent's source type"""
        pass


class RateLimiter:
    """Rate limiting for API calls"""
    
    def __init__(self):
        self.limits = {
            SourceType.PUBMED: {'rate': 10, 'per': 1},  # 10/second with API key
            SourceType.NCBI_BOOKSHELF: {'rate': 5, 'per': 1},  # 5/second
            SourceType.EUROPE_PMC: {'rate': 10, 'per': 1},  # 10/second
        }
        self.calls = defaultdict(list)
    
    async def wait_if_needed(self, source: SourceType):
        """Wait if rate limit would be exceeded"""
        if source not in self.limits:
            return
        
        limit = self.limits[source]
        now = time.time()
        
        # Clean old calls
        self.calls[source] = [t for t in self.calls[source] if now - t < limit['per']]
        
        # Check if we need to wait
        if len(self.calls[source]) >= limit['rate']:
            sleep_time = limit['per'] - (now - self.calls[source][0])
            if sleep_time > 0:
                logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s for {source.value}")
                await asyncio.sleep(sleep_time)
        
        self.calls[source].append(now)


# ============================================================================
# PubMed Agent
# ============================================================================

class PubMedAgent(BaseAgent):
    """PubMed search agent using NCBI E-utilities"""
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    
    def __init__(self, api_key: Optional[str] = None, cache_manager: Optional[CacheManager] = None):
        super().__init__(cache_manager)
        self.api_key = api_key
        self.session = None
    
    def get_source_type(self) -> SourceType:
        return SourceType.PUBMED
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        return self.session
    
    def _build_query(self, query: ResearchQuery) -> str:
        """Build PubMed query string"""
        terms = []
        
        # Add raw query
        if query.raw_query:
            terms.append(query.raw_query)
        
        # Add MeSH terms
        for mesh in query.mesh_terms:
            terms.append(f"{mesh}[MeSH]")
        
        # Add date range
        if query.date_range:
            start_date = query.date_range[0].strftime("%Y/%m/%d")
            end_date = query.date_range[1].strftime("%Y/%m/%d")
            terms.append(f"(\"{start_date}\"[Date - Publication] : \"{end_date}\"[Date - Publication])")
        
        # Add filters based on module type
        if query.module_type == ModuleType.CLINICAL:
            terms.append("(Clinical Trial[PT] OR Systematic Review[PT] OR Practice Guideline[PT])")
        elif query.module_type == ModuleType.RADIOLOGY:
            terms.append("(Radiology[MeSH] OR Diagnostic Imaging[MeSH] OR Radiography[MeSH])")
        elif query.module_type == ModuleType.GUIDELINES:
            terms.append("(Guideline[PT] OR Consensus Development Conference[PT])")
        
        return " AND ".join(terms)
    
    async def search(self, query: ResearchQuery) -> List[MedicalPaper]:
        """Search PubMed for papers"""
        # Check cache
        cache_key = f"{query.raw_query}:{query.module_type.value}"
        cached = await self.cache_manager.get(cache_key, self.get_source_type().value)
        if cached:
            return cached
        
        await self.rate_limiter.wait_if_needed(self.get_source_type())
        
        session = await self._get_session()
        papers = []
        
        try:
            # Step 1: Search
            search_query = self._build_query(query)
            search_params = {
                'db': 'pubmed',
                'term': search_query,
                'retmax': query.limit,
                'retmode': 'json',
                'sort': 'relevance'
            }
            
            if self.api_key:
                search_params['api_key'] = self.api_key
            
            async with session.get(f"{self.BASE_URL}/esearch.fcgi", params=search_params) as resp:
                search_data = await resp.json()
            
            if 'esearchresult' not in search_data:
                return papers
            
            pmids = search_data['esearchresult'].get('idlist', [])
            
            if not pmids:
                return papers
            
            # Step 2: Fetch details
            fetch_params = {
                'db': 'pubmed',
                'id': ','.join(pmids),
                'retmode': 'xml',
                'rettype': 'abstract'
            }
            
            if self.api_key:
                fetch_params['api_key'] = self.api_key
            
            async with session.get(f"{self.BASE_URL}/efetch.fcgi", params=fetch_params) as resp:
                xml_data = await resp.text()
            
            # Parse XML
            root = ET.fromstring(xml_data)
            
            for article_elem in root.findall('.//PubmedArticle'):
                paper = self._parse_article(article_elem)
                if paper:
                    papers.append(paper)
        
        except Exception as e:
            logger.error(f"PubMed search error: {e}")
        
        # Cache results
        await self.cache_manager.set(cache_key, self.get_source_type().value, papers)
        
        return papers
    
    def _parse_article(self, article_elem: ET.Element) -> Optional[MedicalPaper]:
        """Parse PubMed article XML"""
        try:
            paper = MedicalPaper()
            
            # Extract PMID
            pmid_elem = article_elem.find('.//PMID')
            if pmid_elem is not None:
                paper.pmid = pmid_elem.text
            
            # Extract title
            title_elem = article_elem.find('.//ArticleTitle')
            if title_elem is not None:
                paper.title = title_elem.text or ""
            
            # Extract abstract
            abstract_elems = article_elem.findall('.//AbstractText')
            abstract_parts = []
            for elem in abstract_elems:
                label = elem.get('Label', '')
                text = elem.text or ''
                if label:
                    abstract_parts.append(f"{label}: {text}")
                else:
                    abstract_parts.append(text)
            paper.abstract = " ".join(abstract_parts)
            
            # Extract authors
            author_elems = article_elem.findall('.//Author')
            for author_elem in author_elems[:10]:  # Limit to first 10 authors
                lastname = author_elem.findtext('LastName', '')
                forename = author_elem.findtext('ForeName', '')
                if lastname:
                    author_name = f"{lastname}, {forename}" if forename else lastname
                    paper.authors.append(author_name)
            
            # Extract journal
            journal_elem = article_elem.find('.//Journal/Title')
            if journal_elem is not None:
                paper.journal = journal_elem.text or ""
            
            # Extract year
            year_elem = article_elem.find('.//PubDate/Year')
            if year_elem is not None:
                try:
                    paper.year = int(year_elem.text)
                except:
                    paper.year = 0
            
            # Extract DOI
            doi_elem = article_elem.find('.//ArticleId[@IdType="doi"]')
            if doi_elem is not None:
                paper.doi = doi_elem.text
            
            # Extract MeSH terms
            mesh_elems = article_elem.findall('.//MeshHeading/DescriptorName')
            for mesh_elem in mesh_elems:
                if mesh_elem.text:
                    paper.mesh_terms.append(mesh_elem.text)
            
            # Determine evidence level
            pub_type_elems = article_elem.findall('.//PublicationType')
            pub_types = [elem.text for elem in pub_type_elems if elem.text]
            paper.evidence_level = self._determine_evidence_level(pub_types)
            
            # Set source
            paper.source = SourceType.PUBMED
            
            # Build URL
            if paper.pmid:
                paper.url = f"https://pubmed.ncbi.nlm.nih.gov/{paper.pmid}/"
            
            return paper
        
        except Exception as e:
            logger.error(f"Error parsing article: {e}")
            return None
    
    def _determine_evidence_level(self, pub_types: List[str]) -> EvidenceLevel:
        """Determine evidence level from publication types"""
        pub_types_lower = [pt.lower() for pt in pub_types]
        
        if 'systematic review' in pub_types_lower or 'meta-analysis' in pub_types_lower:
            return EvidenceLevel.SYSTEMATIC_REVIEW
        elif 'randomized controlled trial' in pub_types_lower:
            return EvidenceLevel.RCT
        elif 'clinical trial' in pub_types_lower:
            return EvidenceLevel.RCT
        elif 'cohort study' in pub_types_lower or 'longitudinal study' in pub_types_lower:
            return EvidenceLevel.COHORT_STUDY
        elif 'case-control study' in pub_types_lower:
            return EvidenceLevel.CASE_CONTROL
        elif 'case reports' in pub_types_lower:
            return EvidenceLevel.CASE_SERIES
        else:
            return EvidenceLevel.EXPERT_OPINION
    
    async def close(self):
        """Close session"""
        if self.session:
            await self.session.close()


# ============================================================================
# NCBI Bookshelf Agent
# ============================================================================

class NCBIBookshelfAgent(BaseAgent):
    """NCBI Bookshelf agent for textbooks and references"""
    
    BASE_URL = "https://www.ncbi.nlm.nih.gov/books"
    
    def get_source_type(self) -> SourceType:
        return SourceType.NCBI_BOOKSHELF
    
    async def search(self, query: ResearchQuery) -> List[Reference]:
        """Search NCBI Bookshelf"""
        # Check cache
        cache_key = f"{query.raw_query}:{query.module_type.value}"
        cached = await self.cache_manager.get(cache_key, self.get_source_type().value)
        if cached:
            return cached
        
        await self.rate_limiter.wait_if_needed(self.get_source_type())
        
        references = []
        
        try:
            # Build search URL
            search_params = {
                'term': query.raw_query,
                'report': 'objectonly',
                'format': 'text'
            }
            
            # For now, return simulated results
            # In production, implement actual NCBI Bookshelf API calls
            references = self._simulate_bookshelf_results(query)
            
        except Exception as e:
            logger.error(f"Bookshelf search error: {e}")
        
        # Cache results
        await self.cache_manager.set(cache_key, self.get_source_type().value, references)
        
        return references
    
    def _simulate_bookshelf_results(self, query: ResearchQuery) -> List[Reference]:
        """Simulate bookshelf results for demonstration"""
        references = []
        
        # Simulate based on module type
        if query.module_type == ModuleType.CLINICAL:
            references.append(Reference(
                book_id="NBK1234",
                title="Clinical Practice Guidelines",
                chapter="Management of " + query.raw_query,
                authors=["Smith J", "Jones M"],
                publisher="National Academy Press",
                year=2024,
                content_snippet=f"Evidence-based recommendations for {query.raw_query}...",
                url="https://www.ncbi.nlm.nih.gov/books/NBK1234/",
                relevance_score=0.95
            ))
        elif query.module_type == ModuleType.RADIOLOGY:
            references.append(Reference(
                book_id="NBK5678",
                title="Diagnostic Imaging Handbook",
                chapter="Radiological Features of " + query.raw_query,
                authors=["Johnson R", "Williams K"],
                publisher="Radiology Society Press",
                year=2023,
                content_snippet=f"Imaging characteristics and interpretation of {query.raw_query}...",
                url="https://www.ncbi.nlm.nih.gov/books/NBK5678/",
                relevance_score=0.92
            ))
        
        return references


# ============================================================================
# Query Intelligence System
# ============================================================================

class QueryAnalyzer:
    """Analyzes and optimizes search queries"""
    
    def __init__(self):
        self.medical_concepts = self._load_medical_concepts()
        self.mesh_mapper = MeSHMapper()
    
    def _load_medical_concepts(self) -> Set[str]:
        """Load medical concept database"""
        # In production, load from comprehensive medical terminology database
        return {
            "diabetes", "hypertension", "pneumonia", "cancer", "stroke",
            "myocardial infarction", "heart failure", "COPD", "asthma",
            "COVID-19", "influenza", "tuberculosis", "HIV", "hepatitis"
        }
    
    def analyze(self, raw_query: str, module_type: ModuleType) -> ResearchQuery:
        """Analyze and structure query"""
        query = ResearchQuery(
            raw_query=raw_query,
            module_type=module_type
        )
        
        # Extract medical concepts
        query.medical_concepts = self._extract_medical_concepts(raw_query)
        
        # Map to MeSH terms
        query.mesh_terms = self.mesh_mapper.map_to_mesh(query.medical_concepts)
        
        # Determine evidence levels based on module
        query.evidence_levels = self._determine_evidence_levels(module_type)
        
        # Set date range for recent literature
        if module_type == ModuleType.CLINICAL:
            # Last 5 years for clinical
            query.date_range = (
                datetime.now() - timedelta(days=1825),
                datetime.now()
            )
        elif module_type == ModuleType.GUIDELINES:
            # Last 3 years for guidelines
            query.date_range = (
                datetime.now() - timedelta(days=1095),
                datetime.now()
            )
        
        return query
    
    def _extract_medical_concepts(self, text: str) -> List[str]:
        """Extract medical concepts from text"""
        concepts = []
        text_lower = text.lower()
        
        for concept in self.medical_concepts:
            if concept in text_lower:
                concepts.append(concept)
        
        # Also extract potential medical terms using patterns
        medical_patterns = [
            r'\b\w+itis\b',  # Inflammation terms
            r'\b\w+osis\b',   # Condition terms
            r'\b\w+ectomy\b', # Surgical terms
            r'\b\w+therapy\b' # Treatment terms
        ]
        
        for pattern in medical_patterns:
            matches = re.findall(pattern, text_lower)
            concepts.extend(matches)
        
        return list(set(concepts))
    
    def _determine_evidence_levels(self, module_type: ModuleType) -> List[EvidenceLevel]:
        """Determine required evidence levels by module"""
        if module_type == ModuleType.GUIDELINES:
            return [EvidenceLevel.SYSTEMATIC_REVIEW, EvidenceLevel.RCT]
        elif module_type == ModuleType.CLINICAL:
            return [EvidenceLevel.SYSTEMATIC_REVIEW, EvidenceLevel.RCT, EvidenceLevel.COHORT_STUDY]
        else:
            return list(EvidenceLevel)


class MeSHMapper:
    """Maps terms to MeSH vocabulary"""
    
    def __init__(self):
        self.mesh_terms = self._load_mesh_database()
    
    def _load_mesh_database(self) -> Dict[str, List[str]]:
        """Load MeSH term mappings"""
        # Simplified MeSH mapping for demonstration
        return {
            "diabetes": ["Diabetes Mellitus", "Diabetes Mellitus, Type 2", "Diabetes Mellitus, Type 1"],
            "hypertension": ["Hypertension", "Blood Pressure, High", "Hypertension, Essential"],
            "pneumonia": ["Pneumonia", "Pneumonia, Bacterial", "Pneumonia, Viral"],
            "cancer": ["Neoplasms", "Carcinoma", "Malignant Neoplasms"],
            "heart failure": ["Heart Failure", "Cardiac Failure", "Heart Failure, Congestive"],
            "COVID-19": ["COVID-19", "SARS-CoV-2", "Coronavirus Disease 2019"]
        }
    
    def map_to_mesh(self, concepts: List[str]) -> List[str]:
        """Map concepts to MeSH terms"""
        mesh_terms = []
        
        for concept in concepts:
            concept_lower = concept.lower()
            if concept_lower in self.mesh_terms:
                mesh_terms.extend(self.mesh_terms[concept_lower])
        
        return list(set(mesh_terms))


# ============================================================================
# Deduplication Engine
# ============================================================================

class DeduplicationEngine:
    """Removes duplicate papers across sources"""
    
    def __init__(self, similarity_threshold: float = 0.85):
        self.similarity_threshold = similarity_threshold
    
    def deduplicate(self, papers: List[MedicalPaper]) -> List[MedicalPaper]:
        """Remove duplicate papers"""
        unique_papers = []
        seen_hashes = set()
        seen_titles = {}
        
        for paper in papers:
            # Check hash (DOI or PMID)
            paper_hash = hash(paper)
            if paper_hash in seen_hashes:
                continue
            
            # Check title similarity
            title_lower = paper.title.lower().strip()
            is_duplicate = False
            
            for seen_title in seen_titles.keys():
                if self._calculate_similarity(title_lower, seen_title) > self.similarity_threshold:
                    # Merge information if needed
                    existing_paper = seen_titles[seen_title]
                    self._merge_paper_info(existing_paper, paper)
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_papers.append(paper)
                seen_hashes.add(paper_hash)
                seen_titles[title_lower] = paper
        
        return unique_papers
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """Calculate string similarity using Jaccard coefficient"""
        set1 = set(str1.split())
        set2 = set(str2.split())
        
        if not set1 and not set2:
            return 1.0
        
        intersection = set1.intersection(set2)
        union = set1.union(set2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _merge_paper_info(self, existing: MedicalPaper, new: MedicalPaper):
        """Merge information from duplicate papers"""
        # Keep higher relevance score
        existing.relevance_score = max(existing.relevance_score, new.relevance_score)
        
        # Merge MeSH terms
        existing.mesh_terms = list(set(existing.mesh_terms + new.mesh_terms))
        
        # Merge keywords
        existing.keywords = list(set(existing.keywords + new.keywords))
        
        # Use better evidence level
        if new.evidence_level and existing.evidence_level:
            if new.evidence_level.score > existing.evidence_level.score:
                existing.evidence_level = new.evidence_level


# ============================================================================
# Relevance Ranking Engine
# ============================================================================

class RelevanceRanker:
    """Ranks results by relevance"""
    
    def __init__(self):
        self.weights = {
            'title_match': 3.0,
            'abstract_match': 1.5,
            'mesh_match': 2.0,
            'recency': 1.2,
            'citation_impact': 0.5,
            'evidence_quality': 2.0
        }
    
    def rank(self, results: ResearchResults, query: ResearchQuery) -> ResearchResults:
        """Rank papers by relevance"""
        # Score each paper
        for paper in results.papers:
            paper.relevance_score = self._calculate_relevance(paper, query)
            paper.clinical_relevance = self._calculate_clinical_relevance(paper, query)
        
        # Sort by relevance
        results.papers.sort(key=lambda p: p.relevance_score, reverse=True)
        
        return results
    
    def _calculate_relevance(self, paper: MedicalPaper, query: ResearchQuery) -> float:
        """Calculate relevance score"""
        score = 0.0
        query_terms = query.raw_query.lower().split()
        
        # Title match
        title_matches = sum(1 for term in query_terms if term in paper.title.lower())
        score += title_matches * self.weights['title_match']
        
        # Abstract match
        if paper.abstract:
            abstract_matches = sum(1 for term in query_terms if term in paper.abstract.lower())
            score += abstract_matches * self.weights['abstract_match']
        
        # MeSH term match
        mesh_matches = len(set(query.mesh_terms).intersection(set(paper.mesh_terms)))
        score += mesh_matches * self.weights['mesh_match']
        
        # Recency factor
        if paper.year:
            years_old = datetime.now().year - paper.year
            recency_factor = max(0, 1 - (years_old / 10))  # Decay over 10 years
            score += recency_factor * self.weights['recency']
        
        # Evidence quality
        if paper.evidence_level:
            score += paper.evidence_level.score * self.weights['evidence_quality']
        
        # Module-specific boost
        score *= self._get_module_boost(paper, query.module_type)
        
        return score
    
    def _calculate_clinical_relevance(self, paper: MedicalPaper, query: ResearchQuery) -> float:
        """Calculate clinical relevance score"""
        score = 0.0
        
        # Check for clinical keywords
        clinical_keywords = [
            'treatment', 'therapy', 'management', 'diagnosis', 'prognosis',
            'outcomes', 'efficacy', 'safety', 'guidelines', 'recommendations'
        ]
        
        text = (paper.title + " " + paper.abstract).lower()
        for keyword in clinical_keywords:
            if keyword in text:
                score += 1.0
        
        # Boost for high evidence levels
        if paper.evidence_level in [EvidenceLevel.SYSTEMATIC_REVIEW, EvidenceLevel.RCT]:
            score *= 1.5
        
        return score
    
    def _get_module_boost(self, paper: MedicalPaper, module_type: ModuleType) -> float:
        """Get module-specific relevance boost"""
        if module_type == ModuleType.RADIOLOGY:
            # Boost radiology-related papers
            radiology_terms = ['imaging', 'radiology', 'CT', 'MRI', 'X-ray', 'ultrasound']
            if any(term in paper.title.lower() or term in paper.abstract.lower() for term in radiology_terms):
                return 1.5
        elif module_type == ModuleType.GUIDELINES:
            # Boost guideline papers
            if paper.evidence_level == EvidenceLevel.SYSTEMATIC_REVIEW:
                return 2.0
            elif 'guideline' in paper.title.lower():
                return 1.8
        elif module_type == ModuleType.CLINICAL:
            # Boost clinical trial papers
            if paper.evidence_level in [EvidenceLevel.RCT, EvidenceLevel.COHORT_STUDY]:
                return 1.5
        
        return 1.0


# ============================================================================
# Evidence Analyzer
# ============================================================================

class EvidenceAnalyzer:
    """Analyzes and extracts evidence from papers"""
    
    def analyze_evidence(self, papers: List[MedicalPaper]) -> Dict[str, Any]:
        """Analyze evidence levels and quality"""
        evidence_summary = {
            'total_papers': len(papers),
            'evidence_distribution': {},
            'high_quality_papers': [],
            'key_findings': [],
            'themes': {}
        }
        
        # Count evidence levels
        for paper in papers:
            if paper.evidence_level:
                level_name = paper.evidence_level.name
                evidence_summary['evidence_distribution'][level_name] = \
                    evidence_summary['evidence_distribution'].get(level_name, 0) + 1
                
                # Identify high-quality papers
                if paper.evidence_level.score >= 6:
                    evidence_summary['high_quality_papers'].append({
                        'title': paper.title,
                        'year': paper.year,
                        'evidence_level': paper.evidence_level.label,
                        'pmid': paper.pmid
                    })
        
        # Extract key findings
        evidence_summary['key_findings'] = self._extract_key_findings(papers[:10])  # Top 10 papers
        
        # Identify themes
        evidence_summary['themes'] = self._identify_themes(papers)
        
        return evidence_summary
    
    def _extract_key_findings(self, papers: List[MedicalPaper]) -> List[str]:
        """Extract key findings from top papers"""
        findings = []
        
        for paper in papers:
            if paper.abstract:
                # Extract conclusion sentences
                sentences = paper.abstract.split('.')
                for sentence in sentences:
                    sentence_lower = sentence.lower().strip()
                    if any(keyword in sentence_lower for keyword in 
                          ['conclude', 'finding', 'result', 'demonstrate', 'show', 'indicate']):
                        findings.append(sentence.strip() + '.')
                        break
        
        return findings[:5]  # Return top 5 findings
    
    def _identify_themes(self, papers: List[MedicalPaper]) -> Dict[str, List[str]]:
        """Identify common themes across papers"""
        themes = defaultdict(list)
        
        # Categorize by common medical themes
        theme_keywords = {
            'Treatment': ['treatment', 'therapy', 'intervention', 'medication'],
            'Diagnosis': ['diagnosis', 'diagnostic', 'detection', 'screening'],
            'Prevention': ['prevention', 'prophylaxis', 'risk reduction'],
            'Prognosis': ['prognosis', 'outcome', 'survival', 'mortality'],
            'Pathophysiology': ['mechanism', 'pathogenesis', 'pathophysiology'],
            'Epidemiology': ['prevalence', 'incidence', 'epidemiology', 'risk factors']
        }
        
        for paper in papers:
            text = (paper.title + " " + paper.abstract).lower()
            for theme, keywords in theme_keywords.items():
                if any(keyword in text for keyword in keywords):
                    themes[theme].append(paper.title)
        
        # Limit to 3 papers per theme
        for theme in themes:
            themes[theme] = themes[theme][:3]
        
        return dict(themes)


# ============================================================================
# Main Research Agent
# ============================================================================

class SWIFTResearchAgent:
    """Main research agent that orchestrates the research process"""
    
    def __init__(self, pubmed_api_key: Optional[str] = None):
        self.cache_manager = CacheManager()
        self.query_analyzer = QueryAnalyzer()
        self.deduplication_engine = DeduplicationEngine()
        self.relevance_ranker = RelevanceRanker()
        self.evidence_analyzer = EvidenceAnalyzer()
        
        # Initialize database agents
        self.agents = {
            SourceType.PUBMED: PubMedAgent(api_key=pubmed_api_key, cache_manager=self.cache_manager),
            SourceType.NCBI_BOOKSHELF: NCBIBookshelfAgent(cache_manager=self.cache_manager)
        }
    
    async def conduct_research(self, query: str, module_type: ModuleType) -> ResearchResults:
        """Conduct comprehensive research"""
        start_time = time.time()
        
        # Analyze query
        research_query = self.query_analyzer.analyze(query, module_type)
        logger.info(f"Conducting research for: {query} (Module: {module_type.value})")
        
        # Determine which sources to search
        sources_to_search = self._determine_sources(research_query)
        
        # Execute parallel searches
        all_papers = []
        all_references = []
        
        search_tasks = []
        for source in sources_to_search:
            if source in self.agents:
                search_tasks.append(self._search_source(source, research_query))
        
        search_results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Process results
        for result in search_results:
            if isinstance(result, Exception):
                logger.error(f"Search error: {result}")
                continue
            
            if isinstance(result, list):
                if result and isinstance(result[0], MedicalPaper):
                    all_papers.extend(result)
                elif result and isinstance(result[0], Reference):
                    all_references.extend(result)
        
        # Deduplicate papers
        unique_papers = self.deduplication_engine.deduplicate(all_papers)
        logger.info(f"Deduplicated {len(all_papers)} papers to {len(unique_papers)} unique papers")
        
        # Create results object
        results = ResearchResults(
            papers=unique_papers,
            references=all_references,
            total_results=len(unique_papers) + len(all_references),
            sources_searched=sources_to_search,
            search_time=time.time() - start_time
        )
        
        # Rank by relevance
        results = self.relevance_ranker.rank(results, research_query)
        
        # Analyze evidence
        evidence_summary = self.evidence_analyzer.analyze_evidence(results.papers)
        results.evidence_summary = evidence_summary['evidence_distribution']
        results.key_findings = evidence_summary['key_findings']
        results.themes = evidence_summary['themes']
        
        logger.info(f"Research completed in {results.search_time:.2f} seconds")
        
        return results
    
    async def _search_source(self, source: SourceType, query: ResearchQuery) -> Union[List[MedicalPaper], List[Reference]]:
        """Search a specific source"""
        try:
            agent = self.agents[source]
            return await agent.search(query)
        except Exception as e:
            logger.error(f"Error searching {source.value}: {e}")
            return []
    
    def _determine_sources(self, query: ResearchQuery) -> List[SourceType]:
        """Determine which sources to search based on query"""
        sources = []
        
        # Always search PubMed
        sources.append(SourceType.PUBMED)
        
        # Module-specific sources
        if query.module_type == ModuleType.GUIDELINES:
            sources.append(SourceType.NCBI_BOOKSHELF)
        elif query.module_type == ModuleType.CLINICAL:
            sources.append(SourceType.NCBI_BOOKSHELF)
        elif query.module_type == ModuleType.RADIOLOGY:
            sources.append(SourceType.PUBMED)  # Focus on PubMed for radiology
        
        return sources
    
    async def close(self):
        """Clean up resources"""
        for agent in self.agents.values():
            if hasattr(agent, 'close'):
                await agent.close()


# ============================================================================
# Unified Search Orchestrator
# ============================================================================

class UnifiedSearchOrchestrator:
    """Top-level orchestrator for all search operations"""
    
    def __init__(self, pubmed_api_key: Optional[str] = None):
        self.research_agent = SWIFTResearchAgent(pubmed_api_key)
        self.module_strategies = {
            ModuleType.CLINICAL: self._clinical_strategy,
            ModuleType.RADIOLOGY: self._radiology_strategy,
            ModuleType.GUIDELINES: self._guidelines_strategy
        }
    
    async def search(self, query: str, module_type: Optional[ModuleType] = None) -> Dict[str, Any]:
        """Execute unified search across all sources"""
        # Auto-detect module type if not provided
        if not module_type:
            module_type = self._detect_module_type(query)
        
        # Execute module-specific strategy
        strategy = self.module_strategies.get(module_type, self._default_strategy)
        results = await strategy(query, module_type)
        
        # Format output
        output = self._format_output(results, module_type)
        
        return output
    
    def _detect_module_type(self, query: str) -> ModuleType:
        """Auto-detect module type from query"""
        query_lower = query.lower()
        
        # Check for module-specific keywords
        if any(term in query_lower for term in ['imaging', 'radiology', 'CT', 'MRI', 'X-ray']):
            return ModuleType.RADIOLOGY
        elif any(term in query_lower for term in ['guideline', 'recommendation', 'protocol', 'consensus']):
            return ModuleType.GUIDELINES
        else:
            return ModuleType.CLINICAL
    
    async def _clinical_strategy(self, query: str, module_type: ModuleType) -> ResearchResults:
        """Clinical-specific search strategy"""
        logger.info("Executing SWIFT-C clinical strategy")
        
        # Conduct research with clinical focus
        results = await self.research_agent.conduct_research(query, module_type)
        
        # Filter for clinical relevance
        results.papers = [p for p in results.papers if p.clinical_relevance > 2.0]
        
        return results
    
    async def _radiology_strategy(self, query: str, module_type: ModuleType) -> ResearchResults:
        """Radiology-specific search strategy"""
        logger.info("Executing SWIFT-R radiology strategy")
        
        # Add radiology-specific terms to query
        enhanced_query = f"{query} AND (imaging OR radiology OR radiographic)"
        
        # Conduct research
        results = await self.research_agent.conduct_research(enhanced_query, module_type)
        
        # Prioritize papers with imaging findings
        imaging_keywords = ['imaging', 'radiographic', 'CT', 'MRI', 'ultrasound', 'X-ray']
        for paper in results.papers:
            if any(keyword in paper.title or keyword in paper.abstract for keyword in imaging_keywords):
                paper.relevance_score *= 1.5
        
        # Re-sort by updated relevance
        results.papers.sort(key=lambda p: p.relevance_score, reverse=True)
        
        return results
    
    async def _guidelines_strategy(self, query: str, module_type: ModuleType) -> ResearchResults:
        """Guidelines-specific search strategy"""
        logger.info("Executing SWIFT-G guidelines strategy")
        
        # Conduct research focusing on guidelines
        results = await self.research_agent.conduct_research(query, module_type)
        
        # Prioritize systematic reviews and guidelines
        high_evidence_papers = []
        other_papers = []
        
        for paper in results.papers:
            if paper.evidence_level in [EvidenceLevel.SYSTEMATIC_REVIEW, EvidenceLevel.RCT]:
                high_evidence_papers.append(paper)
            else:
                other_papers.append(paper)
        
        # Combine with high-evidence papers first
        results.papers = high_evidence_papers + other_papers
        
        return results
    
    async def _default_strategy(self, query: str, module_type: ModuleType) -> ResearchResults:
        """Default search strategy"""
        return await self.research_agent.conduct_research(query, module_type)
    
    def _format_output(self, results: ResearchResults, module_type: ModuleType) -> Dict[str, Any]:
        """Format results for output"""
        output = {
            'module': module_type.value,
            'total_results': results.total_results,
            'search_time': f"{results.search_time:.2f} seconds",
            'sources_searched': [s.value for s in results.sources_searched],
            'evidence_summary': results.evidence_summary,
            'key_findings': results.key_findings,
            'themes': results.themes,
            'top_papers': [],
            'references': []
        }
        
        # Add top papers
        for paper in results.papers[:10]:  # Top 10 papers
            output['top_papers'].append({
                'title': paper.title,
                'authors': paper.authors[:3] if paper.authors else [],  # First 3 authors
                'year': paper.year,
                'journal': paper.journal,
                'evidence_level': paper.evidence_level.label if paper.evidence_level else 'Unknown',
                'relevance_score': round(paper.relevance_score, 2),
                'clinical_relevance': round(paper.clinical_relevance, 2),
                'pmid': paper.pmid,
                'url': paper.url,
                'abstract': paper.abstract[:500] + '...' if len(paper.abstract) > 500 else paper.abstract
            })
        
        # Add references
        for ref in results.references[:5]:  # Top 5 references
            output['references'].append({
                'title': ref.title,
                'chapter': ref.chapter,
                'authors': ref.authors,
                'year': ref.year,
                'url': ref.url,
                'snippet': ref.content_snippet
            })
        
        return output
    
    async def close(self):
        """Clean up resources"""
        await self.research_agent.close()


# ============================================================================
# CLI Interface for Testing
# ============================================================================

async def main():
    """Main function for testing the research agent"""
    import argparse
    
    parser = argparse.ArgumentParser(description='SWIFT Research Agent')
    parser.add_argument('query', help='Research query')
    parser.add_argument('--module', choices=['clinical', 'radiology', 'guidelines'],
                       default='clinical', help='SWIFT module type')
    parser.add_argument('--api-key', help='PubMed API key (optional)')
    parser.add_argument('--format', choices=['json', 'text'], default='text',
                       help='Output format')
    
    args = parser.parse_args()
    
    # Map module string to enum
    module_map = {
        'clinical': ModuleType.CLINICAL,
        'radiology': ModuleType.RADIOLOGY,
        'guidelines': ModuleType.GUIDELINES
    }
    module_type = module_map[args.module]
    
    # Create orchestrator
    orchestrator = UnifiedSearchOrchestrator(pubmed_api_key=args.api_key)
    
    try:
        # Execute search
        print(f"Searching for: {args.query}")
        print(f"Module: {module_type.value}")
        print("-" * 80)
        
        results = await orchestrator.search(args.query, module_type)
        
        if args.format == 'json':
            print(json.dumps(results, indent=2, default=str))
        else:
            # Text format output
            print(f"\n📊 SEARCH SUMMARY")
            print(f"Total Results: {results['total_results']}")
            print(f"Search Time: {results['search_time']}")
            print(f"Sources: {', '.join(results['sources_searched'])}")
            
            if results['evidence_summary']:
                print(f"\n📈 EVIDENCE DISTRIBUTION")
                for level, count in results['evidence_summary'].items():
                    print(f"  • {level}: {count} papers")
            
            if results['key_findings']:
                print(f"\n🔍 KEY FINDINGS")
                for i, finding in enumerate(results['key_findings'], 1):
                    print(f"  {i}. {finding}")
            
            if results['themes']:
                print(f"\n🏷️ IDENTIFIED THEMES")
                for theme, papers in results['themes'].items():
                    print(f"  • {theme}:")
                    for paper in papers[:2]:  # Show first 2 papers per theme
                        print(f"    - {paper[:80]}...")
            
            if results['top_papers']:
                print(f"\n📚 TOP PAPERS")
                for i, paper in enumerate(results['top_papers'][:5], 1):
                    print(f"\n  {i}. {paper['title']}")
                    print(f"     Authors: {', '.join(paper['authors'])}")
                    print(f"     Journal: {paper['journal']} ({paper['year']})")
                    print(f"     Evidence Level: {paper['evidence_level']}")
                    print(f"     Relevance: {paper['relevance_score']} | Clinical: {paper['clinical_relevance']}")
                    if paper['pmid']:
                        print(f"     PMID: {paper['pmid']}")
                    if paper['url']:
                        print(f"     URL: {paper['url']}")
            
            if results['references']:
                print(f"\n📖 TEXTBOOK REFERENCES")
                for i, ref in enumerate(results['references'], 1):
                    print(f"\n  {i}. {ref['title']}")
                    if ref['chapter']:
                        print(f"     Chapter: {ref['chapter']}")
                    print(f"     Authors: {', '.join(ref['authors'])}")
                    print(f"     Year: {ref['year']}")
                    if ref['url']:
                        print(f"     URL: {ref['url']}")
    
    finally:
        await orchestrator.close()


if __name__ == "__main__":
    # Run the main function
    asyncio.run(main())
