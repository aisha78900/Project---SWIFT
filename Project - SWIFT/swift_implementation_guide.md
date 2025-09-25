# SWIFT Platform Implementation Guide
## Adapting AI-Researcher for Medical Knowledge Distillation

**Version**: 1.0  
**Date**: January 2025  
**Project**: SWIFT (Synthesized Wisdom in Field Technologies)

---

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Prerequisites & Setup](#prerequisites--setup)
3. [Phase 1: Foundation Setup](#phase-1-foundation-setup)
4. [Phase 2: Adapting AI-Researcher Core](#phase-2-adapting-ai-researcher-core)
5. [Phase 3: Medical Agent Implementation](#phase-3-medical-agent-implementation)
6. [Phase 4: Image Integration](#phase-4-image-integration)
7. [Phase 5: Module-Specific Development](#phase-5-module-specific-development)
8. [Phase 6: Testing & Deployment](#phase-6-testing--deployment)
9. [Code Examples](#code-examples)
10. [Troubleshooting Guide](#troubleshooting-guide)

---

## Executive Summary

This guide provides step-by-step instructions for transforming the AI-Researcher framework into the SWIFT medical knowledge platform. The implementation leverages AI-Researcher's multi-agent architecture while adding medical-specific capabilities including PubMed integration, clinical content validation, and medical image curation from MediCat and ROCO datasets.

### Key Transformations
- **Research Agent** → Medical Literature Research Agent (PubMed/PMC integration)
- **Paper Agent** → Clinical Content Writer Agent (SWIFT format generation)
- **Web Interface** → Medical Knowledge Platform UI (Gradio-based)
- **New Addition** → Image Selection & Integration Agent (MediCat/ROCO)

### Repository References
- **AI-Researcher**: https://github.com/HKUDS/AI-Researcher
- **MediCat Dataset**: https://github.com/allenai/medicat
- **ROCO Dataset**: https://github.com/razorx89/roco-dataset

---

## Prerequisites & Setup

### System Requirements
```bash
# Minimum requirements
- Python 3.9+
- 16GB RAM (32GB recommended for image processing)
- 100GB storage for datasets
- CUDA-capable GPU (optional but recommended)
```

### Initial Setup
```bash
# 1. Clone AI-Researcher base
git clone https://github.com/HKUDS/AI-Researcher.git swift-platform
cd swift-platform

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install base dependencies
pip install -r requirements.txt

# 4. Install medical-specific packages
pip install biopython scispacy medspacy pymed
pip install torch torchvision transformers
pip install sentence-transformers faiss-cpu
```

### API Keys Configuration
```python
# config/api_keys.py
GEMINI_API_KEY = "your-gemini-pro-2.5-key"
PUBMED_API_KEY = "your-ncbi-api-key"
PUBMED_EMAIL = "your-email@domain.com"
```

---

## Phase 1: Foundation Setup

### Step 1.1: Project Structure Reorganization

Create the following directory structure:

```
swift-platform/
│
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py          # Main coordinator (adapted from main_ai_researcher.py)
│   ├── research_agent.py        # Medical literature research
│   ├── content_writer_agent.py  # SWIFT article generation
│   ├── image_agent.py           # Image selection and integration
│   └── qa_agent.py              # Medical validation
│
├── modules/
│   ├── swift_r/                 # Radiology module
│   ├── swift_c/                 # Clinical module
│   └── swift_g/                 # Guidelines module
│
├── datasets/
│   ├── medicat/                 # MediCat dataset
│   ├── roco/                    # ROCO dataset
│   └── indexes/                 # Processed indexes
│
├── templates/
│   ├── swift_r_template.json
│   ├── swift_c_template.json
│   └── swift_g_template.json
│
├── web/
│   ├── app.py                   # Gradio interface (adapted from web_ai_researcher.py)
│   └── components/
│
└── config/
    ├── api_keys.py
    └── settings.py
```

### Step 1.2: Adapt Core Orchestrator

Transform `main_ai_researcher.py` into SWIFT orchestrator:

```python
# agents/orchestrator.py
import asyncio
from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging

@dataclass
class SWIFTRequest:
    topic: str
    module_type: str  # 'SWIFT-R', 'SWIFT-C', or 'SWIFT-G'
    include_images: bool = True
    custom_outline: Optional[Dict] = None

class SWIFTOrchestrator:
    """
    Central orchestrator adapted from AI-Researcher's main_ai_researcher.py
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.setup_agents()
        
    def setup_agents(self):
        """Initialize all SWIFT agents"""
        from agents.research_agent import MedicalResearchAgent
        from agents.content_writer_agent import SWIFTContentWriter
        from agents.image_agent import ImageSelectionAgent
        from agents.qa_agent import MedicalQAAgent
        
        self.research_agent = MedicalResearchAgent()
        self.content_writers = {
            'SWIFT-R': SWIFTContentWriter('radiology'),
            'SWIFT-C': SWIFTContentWriter('clinical'),
            'SWIFT-G': SWIFTContentWriter('guidelines')
        }
        self.image_agent = ImageSelectionAgent()
        self.qa_agent = MedicalQAAgent()
        
    async def generate_article(self, request: SWIFTRequest):
        """
        Main pipeline for article generation
        Adapted from AI-Researcher's research workflow
        """
        self.logger.info(f"Starting SWIFT article generation for: {request.topic}")
        
        try:
            # Phase 1: Research
            self.logger.info("Phase 1: Conducting medical research...")
            research_results = await self.research_agent.conduct_research(
                topic=request.topic,
                module_type=request.module_type
            )
            
            # Phase 2: Content Generation
            self.logger.info("Phase 2: Generating SWIFT content...")
            content_writer = self.content_writers[request.module_type]
            article_draft = await content_writer.generate_article(
                research_results=research_results,
                outline=request.custom_outline
            )
            
            # Phase 3: Image Integration
            if request.include_images:
                self.logger.info("Phase 3: Selecting and integrating images...")
                enhanced_article = await self.image_agent.enhance_with_images(
                    article=article_draft,
                    topic=request.topic
                )
            else:
                enhanced_article = article_draft
                
            # Phase 4: Quality Assurance
            self.logger.info("Phase 4: Validating medical content...")
            validated_article = await self.qa_agent.validate_and_refine(
                article=enhanced_article,
                research_base=research_results
            )
            
            self.logger.info("Article generation completed successfully")
            return validated_article
            
        except Exception as e:
            self.logger.error(f"Article generation failed: {str(e)}")
            raise
```

---

## Phase 2: Adapting AI-Researcher Core

### Step 2.1: Transform Research Agent

Adapt AI-Researcher's research_agent for medical literature:

```python
# agents/research_agent.py
import asyncio
from typing import List, Dict
from Bio import Entrez
import requests

class MedicalResearchAgent:
    """
    Adapted from AI-Researcher's research_agent
    Specialized for medical literature from PubMed/PMC
    """
    
    def __init__(self):
        # Configure PubMed access
        Entrez.email = "your-email@domain.com"
        Entrez.api_key = "your-ncbi-api-key"
        
    async def conduct_research(self, topic: str, module_type: str) -> Dict:
        """
        Multi-stage medical research pipeline
        """
        # Stage 1: Generate search strategy
        search_queries = self.generate_search_queries(topic, module_type)
        
        # Stage 2: Search PubMed/PMC
        papers = await self.search_medical_literature(search_queries)
        
        # Stage 3: Filter and rank
        relevant_papers = self.filter_by_relevance(papers, topic)
        
        # Stage 4: Extract key findings
        findings = await self.extract_findings(relevant_papers)
        
        return {
            'papers': relevant_papers,
            'findings': findings,
            'evidence_levels': self.grade_evidence(findings)
        }
    
    def generate_search_queries(self, topic: str, module_type: str) -> List[str]:
        """Generate specialized search queries based on module type"""
        base_query = topic
        
        if module_type == 'SWIFT-R':
            # Radiology-specific terms
            queries = [
                f"{base_query} AND (imaging OR radiology OR CT OR MRI)",
                f"{base_query} AND (radiographic findings OR imaging characteristics)"
            ]
        elif module_type == 'SWIFT-C':
            # Clinical practice terms
            queries = [
                f"{base_query} AND (clinical practice OR management)",
                f"{base_query} AND (diagnosis OR treatment OR therapy)"
            ]
        else:  # SWIFT-G
            # Guidelines terms
            queries = [
                f"{base_query} AND (guidelines OR protocol OR recommendations)",
                f"{base_query} AND (implementation OR compliance OR quality)"
            ]
            
        return queries
    
    async def search_medical_literature(self, queries: List[str]) -> List[Dict]:
        """Search PubMed/PMC for relevant papers"""
        all_papers = []
        
        for query in queries:
            # Search PubMed
            handle = Entrez.esearch(db="pubmed", term=query, retmax=20)
            record = Entrez.read(handle)
            handle.close()
            
            # Fetch abstracts
            ids = record["IdList"]
            if ids:
                handle = Entrez.efetch(db="pubmed", id=ids, rettype="abstract", retmode="xml")
                papers = Entrez.read(handle)
                handle.close()
                all_papers.extend(self.parse_papers(papers))
                
        return self.deduplicate_papers(all_papers)
```

### Step 2.2: Adapt Content Generation

Transform paper_agent into SWIFT content writer:

```python
# agents/content_writer_agent.py
import json
from typing import Dict, List
import google.generativeai as genai

class SWIFTContentWriter:
    """
    Adapted from AI-Researcher's paper_agent
    Generates SWIFT-formatted medical articles
    """
    
    def __init__(self, module_type: str):
        self.module_type = module_type
        self.load_template()
        genai.configure(api_key="your-gemini-api-key")
        self.model = genai.GenerativeModel('gemini-pro-2.5')
        
    def load_template(self):
        """Load module-specific SWIFT template"""
        template_map = {
            'radiology': 'templates/swift_r_template.json',
            'clinical': 'templates/swift_c_template.json',
            'guidelines': 'templates/swift_g_template.json'
        }
        
        with open(template_map[self.module_type], 'r') as f:
            self.template = json.load(f)
            
    async def generate_article(self, research_results: Dict, outline: Dict = None) -> Dict:
        """Generate SWIFT-formatted article"""
        
        article_sections = {}
        
        for section in self.template['sections']:
            # Generate section-specific prompt
            prompt = self.create_section_prompt(
                section_name=section['name'],
                research_data=research_results,
                requirements=section['requirements']
            )
            
            # Generate content using Gemini
            response = await self.generate_with_gemini(prompt)
            
            # Format according to SWIFT standards
            formatted_content = self.format_swift_content(
                content=response,
                section_type=section['type']
            )
            
            article_sections[section['name']] = formatted_content
            
        return self.assemble_article(article_sections)
    
    def create_section_prompt(self, section_name: str, research_data: Dict, requirements: Dict) -> str:
        """Create specialized prompts for each section"""
        
        base_prompt = f"""
        Generate content for the '{section_name}' section of a SWIFT medical article.
        
        Research findings:
        {json.dumps(research_data['findings'], indent=2)}
        
        Requirements:
        - Maximum {requirements['max_bullets']} bullet points
        - Each point ≤ {requirements['max_words']} words
        - Include evidence level [A/B/C] for each point
        - Use active voice and medical terminology
        - Focus on actionable, practical information
        
        Output format: Bullet points with clear, concise medical information.
        """
        
        return base_prompt
```

### Step 2.3: Adapt Web Interface

Transform web_ai_researcher.py into SWIFT interface:

```python
# web/app.py
import gradio as gr
import asyncio
from agents.orchestrator import SWIFTOrchestrator, SWIFTRequest
import logging

class SWIFTWebInterface:
    """
    Adapted from AI-Researcher's web_ai_researcher.py
    Gradio-based interface for SWIFT platform
    """
    
    def __init__(self):
        self.orchestrator = SWIFTOrchestrator()
        self.setup_logging()
        
    def setup_logging(self):
        """Configure logging (adapted from AI-Researcher)"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
    def create_interface(self):
        """Create Gradio interface"""
        
        with gr.Blocks(title="SWIFT Medical Knowledge Platform") as interface:
            gr.Markdown("# SWIFT: Synthesized Wisdom in Field Technologies")
            gr.Markdown("Transform medical literature into actionable clinical insights")
            
            with gr.Row():
                with gr.Column(scale=1):
                    # Input controls
                    topic_input = gr.Textbox(
                        label="Medical Topic",
                        placeholder="e.g., Pulmonary Nodule, Sepsis Management",
                        lines=2
                    )
                    
                    module_select = gr.Dropdown(
                        label="SWIFT Module",
                        choices=["SWIFT-R (Radiology)", "SWIFT-C (Clinical)", "SWIFT-G (Guidelines)"],
                        value="SWIFT-C (Clinical)"
                    )
                    
                    include_images = gr.Checkbox(
                        label="Include Medical Images",
                        value=True
                    )
                    
                    generate_btn = gr.Button("Generate SWIFT Article", variant="primary")
                    
                with gr.Column(scale=2):
                    # Output display
                    output_display = gr.Markdown(label="Generated Article")
                    
                    # Progress logs (like AI-Researcher)
                    with gr.Accordion("Generation Logs", open=False):
                        log_display = gr.Textbox(
                            label="Process Logs",
                            lines=10,
                            interactive=False
                        )
            
            # Event handlers
            generate_btn.click(
                fn=self.generate_article,
                inputs=[topic_input, module_select, include_images],
                outputs=[output_display, log_display]
            )
            
        return interface
    
    async def generate_article(self, topic: str, module: str, include_images: bool):
        """Handle article generation request"""
        
        # Parse module selection
        module_map = {
            "SWIFT-R (Radiology)": "SWIFT-R",
            "SWIFT-C (Clinical)": "SWIFT-C",
            "SWIFT-G (Guidelines)": "SWIFT-G"
        }
        
        request = SWIFTRequest(
            topic=topic,
            module_type=module_map[module],
            include_images=include_images
        )
        
        # Generate article
        article = await self.orchestrator.generate_article(request)
        
        # Format for display
        formatted_article = self.format_for_display(article)
        logs = self.get_generation_logs()
        
        return formatted_article, logs

# Launch interface
if __name__ == "__main__":
    app = SWIFTWebInterface()
    interface = app.create_interface()
    interface.launch(share=True)
```

---

## Phase 3: Medical Agent Implementation

### Step 3.1: Implement Medical Research Agent

```python
# agents/research_agent_medical.py
import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET

class MedicalLiteratureSearcher:
    """
    Enhanced medical literature search capabilities
    """
    
    def __init__(self):
        self.pubmed_base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        self.pmc_base = "https://www.ncbi.nlm.nih.gov/pmc/"
        
    async def search_pubmed_advanced(self, topic: str, filters: Dict) -> List[Dict]:
        """
        Advanced PubMed search with filters
        """
        # Build query with filters
        query_parts = [topic]
        
        if filters.get('publication_types'):
            query_parts.append(f"AND ({' OR '.join(filters['publication_types'])}[pt])")
            
        if filters.get('date_range'):
            start_date = (datetime.now() - timedelta(days=filters['date_range'])).strftime('%Y/%m/%d')
            query_parts.append(f"AND ({start_date}[pdat] : 3000[pdat])")
            
        query = ' '.join(query_parts)
        
        async with aiohttp.ClientSession() as session:
            # Search
            search_url = f"{self.pubmed_base}esearch.fcgi"
            params = {
                'db': 'pubmed',
                'term': query,
                'retmax': 50,
                'retmode': 'json',
                'sort': 'relevance'
            }
            
            async with session.get(search_url, params=params) as response:
                data = await response.json()
                ids = data['esearchresult']['idlist']
                
            # Fetch details
            if ids:
                fetch_url = f"{self.pubmed_base}efetch.fcgi"
                params = {
                    'db': 'pubmed',
                    'id': ','.join(ids),
                    'retmode': 'xml'
                }
                
                async with session.get(fetch_url, params=params) as response:
                    xml_data = await response.text()
                    papers = self.parse_pubmed_xml(xml_data)
                    
        return papers
    
    def parse_pubmed_xml(self, xml_data: str) -> List[Dict]:
        """Parse PubMed XML response"""
        papers = []
        root = ET.fromstring(xml_data)
        
        for article in root.findall('.//PubmedArticle'):
            paper = {}
            
            # Extract title
            title_elem = article.find('.//ArticleTitle')
            paper['title'] = title_elem.text if title_elem is not None else ''
            
            # Extract abstract
            abstract_elem = article.find('.//AbstractText')
            paper['abstract'] = abstract_elem.text if abstract_elem is not None else ''
            
            # Extract authors
            authors = []
            for author in article.findall('.//Author'):
                last_name = author.find('LastName')
                fore_name = author.find('ForeName')
                if last_name is not None and fore_name is not None:
                    authors.append(f"{fore_name.text} {last_name.text}")
            paper['authors'] = authors
            
            # Extract publication date
            pub_date = article.find('.//PubDate')
            if pub_date is not None:
                year = pub_date.find('Year')
                paper['year'] = year.text if year is not None else ''
                
            # Extract PMID
            pmid = article.find('.//PMID')
            paper['pmid'] = pmid.text if pmid is not None else ''
            
            papers.append(paper)
            
        return papers
    
    def filter_by_evidence_level(self, papers: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Categorize papers by evidence level
        """
        levels = {
            'level_a': [],  # Meta-analyses, systematic reviews
            'level_b': [],  # RCTs, large observational studies
            'level_c': [],  # Smaller studies, expert opinion
        }
        
        for paper in papers:
            abstract_lower = paper.get('abstract', '').lower()
            title_lower = paper.get('title', '').lower()
            
            if 'meta-analysis' in abstract_lower or 'systematic review' in abstract_lower:
                levels['level_a'].append(paper)
            elif 'randomized' in abstract_lower or 'rct' in abstract_lower:
                levels['level_b'].append(paper)
            else:
                levels['level_c'].append(paper)
                
        return levels
```

### Step 3.2: Implement SWIFT-Specific Content Generation

```python
# agents/swift_content_generator.py
from typing import Dict, List
import re

class SWIFTFormatter:
    """
    SWIFT-specific formatting and content structuring
    """
    
    def __init__(self, module_type: str):
        self.module_type = module_type
        self.section_templates = self.load_section_templates()
        
    def load_section_templates(self) -> Dict:
        """Load module-specific section templates"""
        
        if self.module_type == 'SWIFT-R':
            return {
                'synopsis': {
                    'max_words': 50,
                    'format': 'paragraph'
                },
                'key_points': {
                    'max_bullets': 5,
                    'max_words_per_bullet': 20,
                    'include_evidence': True
                },
                'imaging_characteristics': {
                    'subsections': ['Benign Features', 'Malignant Features'],
                    'use_warnings': True
                },
                'measurement_protocol': {
                    'include_technical_params': True,
                    'format': 'structured'
                }
            }
        elif self.module_type == 'SWIFT-C':
            return {
                'synopsis': {
                    'max_words': 50,
                    'format': 'paragraph'
                },
                'key_points': {
                    'max_bullets': 5,
                    'max_words_per_bullet': 20,
                    'include_evidence': True
                },
                'etiology': {
                    'subsections': ['Common Causes', 'Risk Factors', 'Red Flags'],
                    'use_warnings': True
                },
                'management': {
                    'include_dosing': True,
                    'include_contraindications': True
                }
            }
        else:  # SWIFT-G
            return {
                'synopsis': {
                    'max_words': 50,
                    'format': 'paragraph'
                },
                'implementation_points': {
                    'max_bullets': 5,
                    'max_words_per_bullet': 20,
                    'include_evidence': True
                },
                'protocol_activation': {
                    'include_triggers': True,
                    'include_timelines': True
                },
                'compliance': {
                    'include_metrics': True,
                    'include_audit_requirements': True
                }
            }
            
    def format_bullet_points(self, content: List[str], include_evidence: bool = False) -> str:
        """Format content as SWIFT bullet points"""
        formatted = []
        
        for item in content:
            # Ensure proper bullet formatting
            if not item.startswith('•'):
                item = f"• {item}"
                
            # Add evidence level if required
            if include_evidence and '[Level' not in item:
                # Auto-detect evidence level based on content
                level = self.detect_evidence_level(item)
                item = f"{item} [Level {level}]"
                
            # Enforce word limit
            words = item.split()
            if len(words) > 20:
                item = ' '.join(words[:20]) + '...'
                
            formatted.append(item)
            
        return '\n'.join(formatted)
    
    def detect_evidence_level(self, content: str) -> str:
        """Auto-detect evidence level from content"""
        content_lower = content.lower()
        
        if any(term in content_lower for term in ['meta-analysis', 'systematic review', 'guidelines']):
            return 'A'
        elif any(term in content_lower for term in ['rct', 'randomized', 'trial', 'study']):
            return 'B'
        else:
            return 'C'
            
    def add_clinical_warnings(self, content: str) -> str:
        """Add warning symbols for critical information"""
        
        warning_terms = [
            'contraindicated', 'avoid', 'warning', 'caution',
            'life-threatening', 'emergency', 'immediate'
        ]
        
        for term in warning_terms:
            if term in content.lower():
                content = f"⚠️ {content}"
                break
                
        return content
```

---

## Phase 4: Image Integration

### Step 4.1: Setup Image Datasets

```python
# datasets/setup_datasets.py
import os
import json
import requests
from pathlib import Path

class DatasetSetup:
    """
    Setup and index MediCat and ROCO datasets
    """
    
    def __init__(self, base_path: str = "datasets"):
        self.base_path = Path(base_path)
        self.medicat_path = self.base_path / "medicat"
        self.roco_path = self.base_path / "roco"
        
    def setup_medicat(self):
        """
        Setup MediCat dataset
        Reference: https://github.com/allenai/medicat
        """
        print("Setting up MediCat dataset...")
        
        # Create directories
        self.medicat_path.mkdir(parents=True, exist_ok=True)
        (self.medicat_path / "images").mkdir(exist_ok=True)
        (self.medicat_path / "annotations").mkdir(exist_ok=True)
        
        # Download instructions (actual download requires dataset access)
        instructions = """
        To complete MediCat setup:
        1. Request access at: https://github.com/allenai/medicat
        2. Download the dataset files
        3. Extract images to: datasets/medicat/images/
        4. Extract annotations to: datasets/medicat/annotations/
        """
        
        print(instructions)
        
        # Create index structure
        self.create_medicat_index()
        
    def setup_roco(self):
        """
        Setup ROCO dataset
        Reference: https://github.com/razorx89/roco-dataset
        """
        print("Setting up ROCO dataset...")
        
        # Create directories
        self.roco_path.mkdir(parents=True, exist_ok=True)
        (self.roco_path / "images").mkdir(exist_ok=True)
        (self.roco_path / "annotations").mkdir(exist_ok=True)
        
        # Download instructions
        instructions = """
        To complete ROCO setup:
        1. Visit: https://github.com/razorx89/roco-dataset
        2. Download ROCOv2 dataset
        3. Extract images by modality to: datasets/roco/images/
        4. Place CSV files in: datasets/roco/annotations/
        """
        
        print(instructions)
        
        # Create index structure
        self.create_roco_index()
        
    def create_medicat_index(self):
        """Create searchable index for MediCat"""
        index = {
            'images': [],
            'concepts': {},
            'captions': []
        }
        
        # Process annotations when available
        annotations_path = self.medicat_path / "annotations"
        if annotations_path.exists():
            for ann_file in annotations_path.glob("*.json"):
                with open(ann_file, 'r') as f:
                    data = json.load(f)
                    # Process and index data
                    self.process_medicat_annotation(data, index)
                    
        # Save index
        with open(self.base_path / "indexes" / "medicat_index.json", 'w') as f:
            json.dump(index, f)
            
    def create_roco_index(self):
        """Create searchable index for ROCO"""
        index = {
            'modalities': {},
            'umls_concepts': {},
            'images': []
        }
        
        # Process CSV files when available
        annotations_path = self.roco_path / "annotations"
        if annotations_path.exists():
            import pandas as pd
            for csv_file in annotations_path.glob("*.csv"):
                df = pd.read_csv(csv_file)
                # Process and index data
                self.process_roco_data(df, index)
                
        # Save index
        with open(self.base_path / "indexes" / "roco_index.json", 'w') as f:
            json.dump(index, f)

# Run setup
if __name__ == "__main__":
    setup = DatasetSetup()
    setup.setup_medicat()
    setup.setup_roco()
```

### Step 4.2: Implement Image Selection Agent

```python
# agents/image_agent.py
import json
import numpy as np
from typing import List, Dict, Optional
from pathlib import Path
import torch
from sentence_transformers import SentenceTransformer

class ImageSelectionAgent:
    """
    Intelligent medical image selection and integration
    """
    
    def __init__(self):
        self.load_indexes()
        self.setup_embedding_model()
        
    def load_indexes(self):
        """Load pre-built dataset indexes"""
        with open('datasets/indexes/medicat_index.json', 'r') as f:
            self.medicat_index = json.load(f)
            
        with open('datasets/indexes/roco_index.json', 'r') as f:
            self.roco_index = json.load(f)
            
    def setup_embedding_model(self):
        """Setup sentence embedding model for semantic search"""
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
    async def enhance_with_images(self, article: Dict, topic: str) -> Dict:
        """
        Enhance article with relevant medical images
        """
        enhanced_article = article.copy()
        
        # Extract key concepts from article
        concepts = self.extract_medical_concepts(article)
        
        # Search for relevant images
        images = await self.search_relevant_images(concepts, topic)
        
        # Place images optimally in article
        enhanced_article = self.integrate_images(enhanced_article, images)
        
        return enhanced_article
    
    def extract_medical_concepts(self, article: Dict) -> List[str]:
        """Extract medical concepts from article text"""
        concepts = []
        
        # Extract from key sections
        for section_name, content in article.items():
            if isinstance(content, str):
                # Use simple extraction (can be enhanced with scispaCy)
                medical_terms = self.extract_medical_terms(content)
                concepts.extend(medical_terms)
                
        return list(set(concepts))
    
    def extract_medical_terms(self, text: str) -> List[str]:
        """Simple medical term extraction"""
        # This is a simplified version - use scispaCy for production
        import re
        
        # Common medical patterns
        patterns = [
            r'\b[A-Z]{2,}\b',  # Abbreviations (CT, MRI, etc.)
            r'\b\w+oma\b',      # Tumors
            r'\b\w+itis\b',     # Inflammations
            r'\b\w+osis\b',     # Conditions
        ]
        
        terms = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            terms.extend(matches)
            
        return terms
    
    async def search_relevant_images(self, concepts: List[str], topic: str) -> List[Dict]:
        """
        Search for relevant images in datasets
        """
        relevant_images = []
        
        # Search MediCat
        medicat_results = self.search_medicat(concepts, topic)
        relevant_images.extend(medicat_results[:3])  # Top 3 from MediCat
        
        # Search ROCO (especially for radiology)
        if 'radiology' in topic.lower() or any(modal in topic.lower() for modal in ['ct', 'mri', 'xray']):
            roco_results = self.search_roco(concepts, topic)
            relevant_images.extend(roco_results[:2])  # Top 2 from ROCO
            
        return relevant_images
    
    def search_medicat(self, concepts: List[str], topic: str) -> List[Dict]:
        """Search MediCat dataset"""
        results = []
        
        # Encode search query
        query_embedding = self.encoder.encode(f"{topic} {' '.join(concepts)}")
        
        # Search through index
        for image_entry in self.medicat_index.get('images', []):
            # Calculate similarity
            caption_embedding = self.encoder.encode(image_entry.get('caption', ''))
            similarity = np.dot(query_embedding, caption_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(caption_embedding)
            )
            
            if similarity > 0.5:  # Threshold
                results.append({
                    'source': 'medicat',
                    'path': image_entry['path'],
                    'caption': image_entry['caption'],
                    'similarity': similarity,
                    'concepts': image_entry.get('concepts', [])
                })
                
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results
    
    def search_roco(self, concepts: List[str], topic: str) -> List[Dict]:
        """Search ROCO dataset for radiology images"""
        results = []
        
        # Focus on radiology modalities
        for modality in ['CT', 'MRI', 'X-Ray', 'Ultrasound']:
            if modality.lower() in topic.lower():
                modality_images = self.roco_index.get('modalities', {}).get(modality, [])
                
                for image_entry in modality_images[:10]:  # Check top 10
                    # Check UMLS concept overlap
                    image_concepts = set(image_entry.get('umls_concepts', []))
                    search_concepts = set(concepts)
                    
                    overlap = len(image_concepts.intersection(search_concepts))
                    if overlap > 0:
                        results.append({
                            'source': 'roco',
                            'path': image_entry['path'],
                            'caption': image_entry['caption'],
                            'modality': modality,
                            'relevance': overlap,
                            'umls_concepts': list(image_concepts)
                        })
                        
        # Sort by relevance
        results.sort(key=lambda x: x['relevance'], reverse=True)
        return results
    
    def integrate_images(self, article: Dict, images: List[Dict]) -> Dict:
        """
        Integrate images into article structure
        """
        if not images:
            return article
            
        # Add images section
        article['images'] = []
        
        # Generate markdown for each image
        for idx, image in enumerate(images):
            markdown = self.create_image_markdown(image, idx)
            article['images'].append(markdown)
            
            # Also integrate inline where relevant
            article = self.add_inline_references(article, image, idx)
            
        return article
    
    def create_image_markdown(self, image: Dict, idx: int) -> str:
        """Create markdown for image display"""
        
        caption = image.get('caption', 'Medical image')
        source = image.get('source', 'unknown')
        
        markdown = f"""
![Medical Figure {idx + 1}]({image['path']})
*Figure {idx + 1}: {caption} (Source: {source.upper()})*
"""
        
        if image.get('modality'):
            markdown += f"\n*Modality: {image['modality']}*"
            
        return markdown
    
    def add_inline_references(self, article: Dict, image: Dict, idx: int) -> Dict:
        """Add inline image references where relevant"""
        
        # Find most relevant section for this image
        best_section = self.find_best_section(article, image)
        
        if best_section:
            # Add reference at end of section
            reference = f"\n\n(See Figure {idx + 1})"
            article[best_section] = article.get(best_section, '') + reference
            
        return article
    
    def find_best_section(self, article: Dict, image: Dict) -> Optional[str]:
        """Find the most relevant section for an image"""
        
        # Map image characteristics to sections
        if image.get('modality'):
            # Radiology images go to imaging sections
            for section in ['imaging_characteristics', 'measurement_protocol', 'differential_diagnosis']:
                if section in article:
                    return section
                    
        # Check concept overlap with sections
        image_concepts = set(image.get('concepts', []) + image.get('umls_concepts', []))
        
        best_match = None
        best_overlap = 0
        
        for section_name, content in article.items():
            if isinstance(content, str):
                section_concepts = set(self.extract_medical_terms(content))
                overlap = len(image_concepts.intersection(section_concepts))
                
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_match = section_name
                    
        return best_match
```

---

## Phase 5: Module-Specific Development

### Step 5.1: SWIFT-R (Radiology) Module

```python
# modules/swift_r/radiology_module.py
class SWIFTRadiologyModule:
    """
    SWIFT-R specific implementation
    """
    
    def __init__(self):
        self.template = self.load_template()
        self.imaging_terms = self.load_imaging_terminology()
        
    def load_template(self):
        """Load SWIFT-R template"""
        return {
            'sections': [
                'Quick Imaging Synopsis',
                'Key Imaging Points',
                'Imaging Characteristics',
                'Measurement Protocol',
                'Differential Diagnosis',
                'Management Strategy',
                'Reporting Essentials',
                'Imaging Pearls',
                'Follow-up Protocol',
                'Quick Reference Card'
            ]
        }
        
    def process_radiology_content(self, raw_content: str) -> Dict:
        """Process radiology-specific content"""
        
        processed = {}
        
        # Extract imaging findings
        processed['findings'] = self.extract_imaging_findings(raw_content)
        
        # Extract measurements
        processed['measurements'] = self.extract_measurements(raw_content)
        
        # Extract differential diagnoses
        processed['differentials'] = self.extract_differentials(raw_content)
        
        return processed
    
    def format_measurement_protocol(self, measurements: List[Dict]) -> str:
        """Format measurement protocols for SWIFT-R"""
        
        formatted = "### Measurement Protocol\n\n"
        
        for measure in measurements:
            formatted += f"""
• **{measure['name']}**: {measure['technique']}
  - Window/Level: {measure.get('window_level', 'Standard')}
  - Slice Thickness: {measure.get('slice_thickness', 'As per protocol')}
  - Plane: {measure.get('plane', 'Axial')}
"""
        
        return formatted
```

### Step 5.2: SWIFT-C (Clinical) Module

```python
# modules/swift_c/clinical_module.py
class SWIFTClinicalModule:
    """
    SWIFT-C specific implementation
    """
    
    def __init__(self):
        self.template = self.load_template()
        self.drug_database = self.load_drug_database()
        
    def load_template(self):
        """Load SWIFT-C template"""
        return {
            'sections': [
                'Quick Clinical Synopsis',
                'Key Clinical Points',
                'Etiology & Risk Factors',
                'Clinical Assessment',
                'Diagnostic Approach',
                'Differential Diagnosis',
                'Management Strategy',
                'Clinical Pearls',
                'Prognosis & Follow-up',
                'Quick Reference Card'
            ]
        }
        
    def process_clinical_content(self, raw_content: str) -> Dict:
        """Process clinical practice content"""
        
        processed = {}
        
        # Extract clinical findings
        processed['clinical_findings'] = self.extract_clinical_findings(raw_content)
        
        # Extract management strategies
        processed['management'] = self.extract_management_strategies(raw_content)
        
        # Extract drug information
        processed['medications'] = self.extract_medication_info(raw_content)
        
        return processed
    
    def format_management_strategy(self, strategies: List[Dict]) -> str:
        """Format management strategies for SWIFT-C"""
        
        formatted = "### Management Strategy\n\n"
        
        # First-line interventions
        formatted += "#### First-Line Interventions\n"
        for strategy in strategies:
            if strategy['line'] == 'first':
                formatted += f"• {strategy['intervention']}"
                if strategy.get('dose'):
                    formatted += f" - Dose: {strategy['dose']}"
                if strategy.get('evidence'):
                    formatted += f" [Level {strategy['evidence']}]"
                formatted += "\n"
                
        return formatted
```

### Step 5.3: SWIFT-G (Guidelines) Module

```python
# modules/swift_g/guidelines_module.py
class SWIFTGuidelinesModule:
    """
    SWIFT-G specific implementation
    """
    
    def __init__(self):
        self.template = self.load_template()
        self.compliance_metrics = self.load_compliance_metrics()
        
    def load_template(self):
        """Load SWIFT-G template"""
        return {
            'sections': [
                'Quick Guideline Synopsis',
                'Key Implementation Points',
                'Protocol Activation Criteria',
                'Core Protocol Components',
                'Intervention Strategy',
                'Quality Metrics & Compliance',
                'Special Populations',
                'Implementation Checklist',
                'Compliance Framework',
                'Quick Reference Card'
            ]
        }
        
    def process_guideline_content(self, raw_content: str) -> Dict:
        """Process guideline content"""
        
        processed = {}
        
        # Extract protocol steps
        processed['protocol_steps'] = self.extract_protocol_steps(raw_content)
        
        # Extract compliance requirements
        processed['compliance'] = self.extract_compliance_requirements(raw_content)
        
        # Extract quality metrics
        processed['metrics'] = self.extract_quality_metrics(raw_content)
        
        return processed
    
    def format_implementation_checklist(self, items: List[str]) -> str:
        """Format implementation checklist for SWIFT-G"""
        
        formatted = "### Implementation Checklist\n\n"
        formatted += "#### Pre-Implementation\n"
        
        for idx, item in enumerate(items):
            formatted += f"☐ {item}\n"
            
        formatted += "\n#### Go-Live Requirements\n"
        formatted += "☐ All staff trained\n"
        formatted += "☐ EMR updates complete\n"
        formatted += "☐ Monitoring systems active\n"
        
        return formatted
```

---

## Phase 6: Testing & Deployment

### Step 6.1: Testing Framework

```python
# tests/test_swift_generation.py
import unittest
import asyncio
from agents.orchestrator import SWIFTOrchestrator, SWIFTRequest

class TestSWIFTGeneration(unittest.TestCase):
    """
    Test suite for SWIFT article generation
    """
    
    def setUp(self):
        self.orchestrator = SWIFTOrchestrator()
        
    def test_swift_c_generation(self):
        """Test SWIFT-C article generation"""
        
        request = SWIFTRequest(
            topic="Enhanced Physiological Tremor",
            module_type="SWIFT-C",
            include_images=True
        )
        
        # Run async generation
        loop = asyncio.get_event_loop()
        article = loop.run_until_complete(
            self.orchestrator.generate_article(request)
        )
        
        # Verify structure
        self.assertIn('Quick Clinical Synopsis', article)
        self.assertIn('Key Clinical Points', article)
        self.assertIn('Management Strategy', article)
        
        # Verify formatting
        self.assertTrue(any('•' in str(v) for v in article.values()))
        self.assertTrue(any('[Level' in str(v) for v in article.values()))
        
    def test_image_integration(self):
        """Test image integration functionality"""
        
        from agents.image_agent import ImageSelectionAgent
        agent = ImageSelectionAgent()
        
        # Test concept extraction
        concepts = agent.extract_medical_concepts({
            'content': 'Patient presents with pneumonia showing consolidation on CT scan'
        })
        
        self.assertIn('CT', concepts)
        self.assertTrue(len(concepts) > 0)
        
    def test_medical_validation(self):
        """Test medical content validation"""
        
        from agents.qa_agent import MedicalQAAgent
        qa_agent = MedicalQAAgent()
        
        # Test drug dosage validation
        content = "Administer aspirin 81mg daily for cardiac protection"
        validation = qa_agent.validate_drug_dosage(content)
        
        self.assertTrue(validation['valid'])
        
if __name__ == '__main__':
    unittest.main()
```

### Step 6.2: Deployment Configuration

```python
# deploy/docker-compose.yml
"""
version: '3.8'

services:
  swift-web:
    build: .
    ports:
      - "7860:7860"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - PUBMED_API_KEY=${PUBMED_API_KEY}
    volumes:
      - ./datasets:/app/datasets
      - ./outputs:/app/outputs
    
  postgres:
    image: postgres:13
    environment:
      - POSTGRES_DB=swift_db
      - POSTGRES_USER=swift_user
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

volumes:
  pgdata:
"""

# Dockerfile
"""
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Setup datasets
RUN python datasets/setup_datasets.py

# Launch application
CMD ["python", "web/app.py"]
"""
```

### Step 6.3: Production Monitoring

```python
# monitoring/monitor.py
import logging
import time
from datetime import datetime
from typing import Dict

class SWIFTMonitor:
    """
    Production monitoring for SWIFT platform
    """
    
    def __init__(self):
        self.setup_logging()
        self.metrics = {}
        
    def setup_logging(self):
        """Configure production logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/swift.log'),
                logging.StreamHandler()
            ]
        )
        
    def track_generation(self, request_id: str, metrics: Dict):
        """Track article generation metrics"""
        
        self.metrics[request_id] = {
            'timestamp': datetime.now(),
            'topic': metrics.get('topic'),
            'module': metrics.get('module'),
            'generation_time': metrics.get('generation_time'),
            'images_added': metrics.get('images_added', 0),
            'validation_passed': metrics.get('validation_passed'),
            'error': metrics.get('error')
        }
        
        # Log metrics
        logging.info(f"Generation completed: {request_id}")
        logging.info(f"Metrics: {self.metrics[request_id]}")
        
    def get_performance_stats(self):
        """Get platform performance statistics"""
        
        total_generations = len(self.metrics)
        successful = sum(1 for m in self.metrics.values() if m['validation_passed'])
        
        avg_time = sum(m['generation_time'] for m in self.metrics.values()) / total_generations
        
        return {
            'total_generations': total_generations,
            'success_rate': successful / total_generations,
            'average_generation_time': avg_time,
            'modules_usage': self.get_module_usage()
        }
        
    def get_module_usage(self):
        """Get usage statistics by module"""
        
        usage = {'SWIFT-R': 0, 'SWIFT-C': 0, 'SWIFT-G': 0}
        
        for metric in self.metrics.values():
            module = metric.get('module')
            if module in usage:
                usage[module] += 1
                
        return usage
```

---

## Code Examples

### Example 1: Complete Article Generation

```python
# examples/generate_article.py
import asyncio
from agents.orchestrator import SWIFTOrchestrator, SWIFTRequest

async def generate_swift_article():
    """
    Example of generating a complete SWIFT article
    """
    
    # Initialize orchestrator
    orchestrator = SWIFTOrchestrator()
    
    # Create request
    request = SWIFTRequest(
        topic="Pulmonary Nodule Management",
        module_type="SWIFT-R",
        include_images=True
    )
    
    # Generate article
    print("Generating SWIFT-R article...")
    article = await orchestrator.generate_article(request)
    
    # Display results
    print("\n" + "="*60)
    print("GENERATED ARTICLE")
    print("="*60 + "\n")
    
    for section, content in article.items():
        print(f"\n### {section}")
        print(content)
        
    # Save to file
    with open('outputs/pulmonary_nodule_swift_r.md', 'w') as f:
        for section, content in article.items():
            f.write(f"## {section}\n\n")
            f.write(f"{content}\n\n")
            
    print("\nArticle saved to outputs/pulmonary_nodule_swift_r.md")

if __name__ == "__main__":
    asyncio.run(generate_swift_article())
```

### Example 2: Custom Module Integration

```python
# examples/custom_module.py
from agents.content_writer_agent import SWIFTContentWriter

class CustomSWIFTModule(SWIFTContentWriter):
    """
    Example of creating a custom SWIFT module
    """
    
    def __init__(self):
        super().__init__('custom')
        self.custom_sections = self.define_custom_sections()
        
    def define_custom_sections(self):
        """Define custom sections for specialized content"""
        
        return [
            {
                'name': 'Emergency Protocol',
                'requirements': {
                    'max_bullets': 5,
                    'max_words': 15,
                    'include_timing': True
                }
            },
            {
                'name': 'Rapid Assessment',
                'requirements': {
                    'max_bullets': 4,
                    'max_words': 20,
                    'include_red_flags': True
                }
            }
        ]
        
    async def generate_emergency_content(self, topic: str):
        """Generate emergency-focused content"""
        
        prompt = f"""
        Generate emergency protocol for {topic}.
        Focus on:
        - Immediate life-saving interventions
        - Time-critical decisions
        - Red flags requiring escalation
        
        Format as bullet points with specific timing.
        """
        
        response = await self.generate_with_gemini(prompt)
        return self.format_emergency_protocol(response)
```

---

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. PubMed API Rate Limiting
```python
# Solution: Implement rate limiting
import time

class RateLimitedPubMedSearcher:
    def __init__(self, requests_per_second=3):
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0
        
    async def search(self, query):
        # Enforce rate limit
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_interval:
            await asyncio.sleep(self.min_interval - elapsed)
            
        self.last_request_time = time.time()
        # Perform search...
```

#### 2. Image Dataset Memory Issues
```python
# Solution: Lazy loading and caching
class LazyImageLoader:
    def __init__(self, max_cache_size=100):
        self.cache = {}
        self.max_cache_size = max_cache_size
        
    def load_image(self, path):
        if path in self.cache:
            return self.cache[path]
            
        # Load image
        image = self._load_from_disk(path)
        
        # Manage cache size
        if len(self.cache) >= self.max_cache_size:
            # Remove oldest entry
            oldest = min(self.cache.keys())
            del self.cache[oldest]
            
        self.cache[path] = image
        return image
```

#### 3. Gemini API Token Limits
```python
# Solution: Content chunking
class ContentChunker:
    def __init__(self, max_tokens=4000):
        self.max_tokens = max_tokens
        
    def chunk_content(self, content):
        # Estimate tokens (rough: 1 token ≈ 4 characters)
        chunks = []
        current_chunk = ""
        
        for paragraph in content.split('\n\n'):
            if len(current_chunk) + len(paragraph) < self.max_tokens * 4:
                current_chunk += paragraph + '\n\n'
            else:
                chunks.append(current_chunk)
                current_chunk = paragraph + '\n\n'
                
        if current_chunk:
            chunks.append(current_chunk)
            
        return chunks
```

#### 4. Validation Failures
```python
# Solution: Iterative refinement
class IterativeRefiner:
    def __init__(self, max_iterations=3):
        self.max_iterations = max_iterations
        
    async def refine_until_valid(self, content, validator):
        for iteration in range(self.max_iterations):
            validation_result = await validator.validate(content)
            
            if validation_result.is_valid():
                return content
                
            # Generate refinement prompt based on issues
            refinement_prompt = self.create_refinement_prompt(
                content,
                validation_result.issues
            )
            
            # Apply refinement
            content = await self.apply_refinement(content, refinement_prompt)
            
        return content  # Return best effort
```

---

## Conclusion

This implementation guide provides a comprehensive roadmap for transforming the AI-Researcher framework into the SWIFT medical knowledge platform. Key aspects covered:

1. **Foundation Setup**: Restructuring AI-Researcher for medical domain
2. **Agent Adaptation**: Converting research and paper agents for medical use
3. **Medical Integration**: Adding PubMed search and medical validation
4. **Image Enhancement**: Integrating MediCat and ROCO datasets
5. **Module Development**: Creating SWIFT-R, SWIFT-C, and SWIFT-G modules
6. **Testing & Deployment**: Production-ready setup with monitoring

The modular architecture allows for incremental development and testing, while maintaining the robust multi-agent foundation from AI-Researcher.

### Next Steps

1. **Dataset Acquisition**: Obtain MediCat and ROCO datasets
2. **API Setup**: Configure Gemini Pro 2.5 and PubMed API keys
3. **Prototype Development**: Start with one module (recommend SWIFT-C)
4. **Iterative Enhancement**: Add features based on user feedback
5. **Scale Testing**: Validate with real medical professionals

### Support Resources

- **AI-Researcher Documentation**: https://github.com/HKUDS/AI-Researcher
- **MediCat Dataset**: https://github.com/allenai/medicat
- **ROCO Dataset**: https://github.com/razorx89/roco-dataset
- **PubMed API**: https://www.ncbi.nlm.nih.gov/books/NBK25501/

---

*Document Version: 1.0*  
*Last Updated: January 2025*  
*Project: SWIFT Medical Knowledge Platform*
