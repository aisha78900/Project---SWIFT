# SWIFT Platform: Expanded Medical Literature Search Integration

## Executive Summary

While PubMed remains the gold standard for biomedical literature, expanding SWIFT's search capabilities to include multiple open-source medical databases will significantly enhance the platform's comprehensiveness and global reach. This document outlines integration strategies for key open-access medical literature resources.

---

## 1. Primary Integration Targets

### 1.1 Europe PMC (Priority: HIGH)
**Database**: Europe PMC  
**URL**: https://europepmc.org  
**Coverage**: 41+ million abstracts, 8+ million full-text articles  

#### Key Advantages:
- Access to over 41 million life science publications and preprints, all freely accessible via the website, RESTful application programming interface (API), and bulk download
- Unique as an aggregator of biomedical preprints alongside peer-reviewed articles, with over 180,000 preprints available to search
- Includes content from PubMed Central, Agricola, and 15+ preprint servers
- Well documented, reliable, and production-ready API allowing any user and service to build an open ecosystem of tools

#### Integration Implementation:
```python
# agents/europe_pmc_agent.py
import aiohttp
import asyncio
from typing import List, Dict

class EuropePMCAgent:
    """Agent for searching Europe PMC database"""
    
    def __init__(self):
        self.base_url = "https://www.ebi.ac.uk/europepmc/webservices/rest"
        self.search_endpoint = "/search"
        
    async def search(self, query: str, result_type: str = "core") -> List[Dict]:
        """
        Search Europe PMC with enhanced metadata
        result_type: 'core' includes author affiliations, 'lite' for basic
        """
        params = {
            "query": query,
            "resultType": result_type,
            "pageSize": 100,
            "format": "json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.base_url}{self.search_endpoint}",
                params=params
            ) as response:
                data = await response.json()
                return self.parse_results(data)
    
    async def get_annotations(self, pmcid: str) -> Dict:
        """Get text-mined annotations via Annotations API"""
        annotations_url = f"{self.base_url}/annotations/annotationsByArticleIds"
        params = {
            "articleIds": f"PMC:{pmcid}",
            "type": "Diseases,Gene_Proteins,Organisms",
            "format": "json"
        }
        # Implementation continues...
```

### 1.2 DOAJ (Directory of Open Access Journals) (Priority: HIGH)
**Database**: DOAJ  
**URL**: https://doaj.org  
**Coverage**: 3,627 OA journals related to the field of medicine indexed in DOAJ

#### Key Advantages:
- Most of the medical journals (n = 1,874 or 51.7%) do not charge any Author Processing Charges (APC)
- Comprehensive coverage of global open-access medical journals
- RESTful API with multiple query options
- High-quality peer-reviewed content only

#### Integration Implementation:
```python
# agents/doaj_agent.py
class DOAJAgent:
    """Agent for searching DOAJ medical journals"""
    
    def __init__(self):
        self.api_url = "https://doaj.org/api/v3"
        self.search_endpoint = "/search/articles"
        
    async def search_medical(self, query: str, page: int = 1) -> List[Dict]:
        """
        Search DOAJ for medical literature
        Note: Limited to 1000 records per search
        """
        search_query = {
            "query": {
                "bool": {
                    "must": [
                        {"query_string": {"query": query}},
                        {"term": {"bibjson.subject": "Medicine"}}
                    ]
                }
            },
            "size": 100,
            "from": (page - 1) * 100
        }
        # Implementation continues...
```

### 1.3 Global Index Medicus (Priority: MEDIUM)
**Database**: WHO Global Index Medicus  
**Coverage**: Regional medical literature from developing countries

#### Key Advantages:
- Access to a variety of international sources including the WHO regional indexes (AIM, IMEMR, IMSEAR, LILACS, and WPRO)
- Covers literature often missing from Western databases
- Focus on regional health issues and local research

### 1.4 OpenFDA (Priority: MEDIUM)
**Database**: FDA Open Data  
**URL**: https://open.fda.gov  
**Coverage**: Drug, device, and food safety data

#### Key Advantages:
- openFDA is an Elasticsearch-based API that serves public FDA data about nouns like drugs, devices, and foods
- Critical for SWIFT-G (Guidelines) module
- Real-time safety and regulatory information

---

## 2. Complete National Library of Medicine Ecosystem

### 2.1 NLM Core Resources (Priority: HIGH)
The National Library of Medicine offers far more than just PubMed. Here's the complete ecosystem:

#### **MedlinePlus API**
- **Coverage**: Consumer health information for patients and families
- **API**: RESTful with structured health topics
- **Use Case**: Patient education materials for SWIFT-C

#### **ClinicalTrials.gov API**
- **Coverage**: 400,000+ clinical studies worldwide
- **API**: Full RESTful API with comprehensive trial data
- **Use Case**: Latest treatment protocols and research opportunities

#### **RxNorm API**
- **Coverage**: Normalized drug naming system
- **API**: Multiple endpoints for drug information
- **Use Case**: Drug standardization across all SWIFT modules

#### **DailyMed API**
- **Coverage**: FDA-approved drug labels (package inserts)
- **API**: REST-based with structured product labeling
- **Use Case**: Official drug information for prescribing

#### **MeSH RDF API**
- **Coverage**: Medical Subject Headings vocabulary
- **API**: Linked data/SPARQL endpoint
- **Use Case**: Enhanced search term expansion

#### **TOXNET Resources**
- **Coverage**: Toxicology and environmental health
- **API**: Various endpoints for chemical/toxicology data
- **Use Case**: Drug interactions and safety data

### 2.2 Implementation for NLM Resources
```python
class NLMUnifiedAgent:
    """
    Unified agent for all NLM resources beyond PubMed
    """
    
    def __init__(self):
        self.apis = {
            'medlineplus': {
                'base_url': 'https://connect.medlineplus.gov/service',
                'endpoints': {
                    'health_topics': '/json',
                    'drug_info': '/drugs/json'
                }
            },
            'clinicaltrials': {
                'base_url': 'https://clinicaltrials.gov/api/v2',
                'endpoints': {
                    'studies': '/studies',
                    'stats': '/stats/size'
                }
            },
            'rxnorm': {
                'base_url': 'https://rxnav.nlm.nih.gov/REST',
                'endpoints': {
                    'rxcui': '/rxcui.json',
                    'interaction': '/interaction/interaction.json'
                }
            },
            'dailymed': {
                'base_url': 'https://dailymed.nlm.nih.gov/dailymed',
                'endpoints': {
                    'druginfo': '/services/v2/druginfo.json'
                }
            }
        }
    
    async def get_drug_interactions(self, drug_names: List[str]) -> Dict:
        """Check drug interactions using RxNorm"""
        rxcuis = []
        for drug in drug_names:
            rxcui = await self.get_rxcui(drug)
            if rxcui:
                rxcuis.append(rxcui)
        
        if len(rxcuis) >= 2:
            return await self.check_interactions(rxcuis)
        return {}
    
    async def get_clinical_trials(self, condition: str, status: str = "RECRUITING") -> List[Dict]:
        """Find active clinical trials for a condition"""
        params = {
            'query.cond': condition,
            'query.status': status,
            'pageSize': 50
        }
        # API call implementation
        pass
```

---

## 3. Open-Source Medical Textbooks & Educational Resources

### 3.1 NCBI Bookshelf (Priority: HIGH)
**URL**: https://www.ncbi.nlm.nih.gov/books  
**Coverage**: 7,000+ biomedical books and documents  
**Access**: Free full-text, searchable via E-utilities API

#### Integration Strategy:
```python
class NCBIBookshelfAgent:
    """
    Access NCBI Bookshelf for medical textbooks
    """
    
    def __init__(self):
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        
    async def search_books(self, query: str) -> List[Dict]:
        """
        Search NCBI Bookshelf for relevant textbooks
        """
        # Use E-utilities to search books database
        search_url = f"{self.base_url}/esearch.fcgi"
        params = {
            'db': 'books',
            'term': query,
            'retmode': 'json',
            'retmax': 20
        }
        # Returns book IDs for further fetching
        pass
    
    async def get_book_content(self, book_id: str, chapter: str = None) -> str:
        """
        Retrieve specific book or chapter content
        """
        fetch_url = f"{self.base_url}/efetch.fcgi"
        params = {
            'db': 'books',
            'id': book_id,
            'rettype': 'text',
            'retmode': 'xml'
        }
        # Parse and extract relevant content
        pass
```

### 3.2 OpenStax Medical Textbooks (Priority: MEDIUM)
**URL**: https://openstax.org  
**Coverage**: Peer-reviewed textbooks including Anatomy & Physiology, Microbiology  
**License**: Creative Commons (CC BY)

#### Available Medical Textbooks:
- Anatomy and Physiology (comprehensive 2-volume set)
- Microbiology (for health professionals)
- Biology 2e (foundational concepts)
- Chemistry (pharmaceutical chemistry foundation)
- Psychology (for healthcare providers)

### 3.3 Open Textbook Library - Medicine (Priority: MEDIUM)
**URL**: https://open.umn.edu/opentextbooks  
**Coverage**: 100+ medical and health-related open textbooks  
**Access**: Direct download, various formats (PDF, EPUB, HTML)

### 3.4 Integration for Open Textbooks
```python
class OpenTextbookAggregator:
    """
    Aggregates open-source medical textbooks from multiple sources
    """
    
    def __init__(self):
        self.sources = {
            'openstax': {
                'base_url': 'https://openstax.org/api/v2',
                'books': [
                    'anatomy-and-physiology-2e',
                    'microbiology',
                    'biology-2e'
                ]
            },
            'open_textbook_library': {
                'api_url': 'https://open.umn.edu/opentextbooks/api',
                'subject': 'medicine'
            },
            'libre_texts': {
                'base_url': 'https://med.libretexts.org',
                'api_endpoint': '/api/contents'
            }
        }
    
    async def search_textbooks(self, topic: str) -> List[Dict]:
        """
        Search across all open textbook sources
        """
        results = []
        
        # Search each source in parallel
        tasks = []
        for source, config in self.sources.items():
            task = self.search_source(source, config, topic)
            tasks.append(task)
        
        all_results = await asyncio.gather(*tasks)
        
        # Combine and rank results
        for source_results in all_results:
            results.extend(source_results)
        
        return self.rank_textbook_results(results, topic)
    
    def extract_relevant_sections(self, textbook_url: str, query: str) -> List[Dict]:
        """
        Extract relevant sections from textbooks for quick reference
        """
        # Implementation for parsing textbook content
        # and extracting relevant sections
        pass
```

---

## 4. Medical Knowledge Bases & Wikis

### 4.1 WikiDoc Integration (Priority: LOW)
**URL**: https://www.wikidoc.org  
**Coverage**: Medical wiki with professional content  
**Access**: MediaWiki API

### 4.2 WikEM (Emergency Medicine) (Priority: MEDIUM)
**Coverage**: Emergency medicine quick references  
**Access**: Available via API for clinical protocols

### 4.3 Integration Strategy
```python
class MedicalWikiAgent:
    """
    Access medical wikis for quick clinical references
    """
    
    def __init__(self):
        self.wikis = {
            'wikidoc': {
                'api_url': 'https://www.wikidoc.org/api.php',
                'focus': 'general_medicine'
            },
            'wikem': {
                'api_url': 'https://wikem.org/w/api.php',
                'focus': 'emergency_medicine'
            }
        }
    
    async def get_clinical_guideline(self, condition: str, wiki: str = 'wikidoc') -> Dict:
        """
        Retrieve clinical guidelines from medical wikis
        """
        params = {
            'action': 'query',
            'format': 'json',
            'prop': 'extracts|info',
            'titles': condition,
            'exintro': True,
            'explaintext': True
        }
        # MediaWiki API call
        pass
```

---

## 5. Electronic Health Record Systems (Open Source)

### 5.1 OpenEMR API Integration (Priority: LOW)
**Purpose**: Integration with existing EHR data  
**API**: FHIR-compliant REST API  

#### Use Cases:
- Import patient data from OpenEMR installations
- Export SWIFT insights back to EHR
- Bidirectional data flow for clinical decision support

```python
class OpenEMRConnector:
    """
    Connect to OpenEMR installations for data exchange
    """
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
    
    async def get_patient_records(self, patient_id: str) -> Dict:
        """
        Retrieve patient medical records from OpenEMR
        """
        endpoint = f"{self.base_url}/apis/default/api/patient/{patient_id}"
        # FHIR-compliant data retrieval
        pass
    
    async def push_swift_insights(self, patient_id: str, insights: Dict) -> bool:
        """
        Push SWIFT-generated insights back to EHR
        """
        endpoint = f"{self.base_url}/apis/default/api/patient/{patient_id}/documents"
        # Create clinical document with SWIFT insights
        pass
```

---

## 6. Specialized Medical Databases

### 6.1 Additional Open Resources

#### **Hesperian Health Guides**
- **Coverage**: Community health guides for resource-limited settings
- **Access**: Free PDFs and online content
- **Use Case**: Global health and primary care

#### **National Academies Press (Health & Medicine)**
- **Coverage**: 5,000+ authoritative reports on health policy
- **Access**: Free PDF downloads
- **Use Case**: Evidence-based policy and guidelines

#### **HEAT (Health Education and Training)**
- **Coverage**: Ethiopian Open University health modules
- **Access**: Open courseware
- **Use Case**: Training materials for healthcare workers

### 6.2 Preprint Servers
```python
class PreprintAggregator:
    """
    Aggregate medical preprints from multiple servers
    """
    
    def __init__(self):
        self.servers = {
            'medrxiv': {
                'api_url': 'https://api.medrxiv.org/details',
                'focus': 'clinical_medicine'
            },
            'biorxiv': {
                'api_url': 'https://api.biorxiv.org/details',
                'focus': 'biomedical_sciences'
            },
            'arxiv': {
                'api_url': 'http://export.arxiv.org/api/query',
                'category': 'q-bio'  # Quantitative biology
            }
        }
    
    async def get_latest_preprints(self, topic: str, days: int = 30) -> List[Dict]:
        """
        Get recent preprints on a topic
        """
        # Aggregate from all preprint servers
        pass
```

---

## 7. Enhanced Architecture with Complete Resources

### 7.1 Updated Unified Search Agent
```python
class ComprehensiveSwiftSearchAgent:
    """
    Complete search orchestration across all medical resources
    """
    
    def __init__(self):
        self.resource_categories = {
            'peer_reviewed': ['pubmed', 'europe_pmc', 'doaj'],
            'textbooks': ['ncbi_bookshelf', 'openstax', 'open_textbook_library'],
            'clinical_tools': ['clinicaltrials', 'dailymed', 'rxnorm'],
            'consumer_health': ['medlineplus'],
            'regulatory': ['openfda'],
            'preprints': ['medrxiv', 'biorxiv'],
            'wikis': ['wikidoc', 'wikem'],
            'ehr': ['openemr']
        }
        
        self.module_resource_map = {
            'SWIFT-C': ['peer_reviewed', 'clinical_tools', 'textbooks'],
            'SWIFT-R': ['peer_reviewed', 'textbooks'],  # Radiology focus
            'SWIFT-G': ['regulatory', 'clinical_tools', 'peer_reviewed']
        }
    
    async def intelligent_search(
        self, 
        query: str, 
        module: str,
        include_textbooks: bool = True,
        include_consumer: bool = False
    ) -> Dict:
        """
        Intelligently search across all relevant resources
        """
        # Determine resource categories based on module
        categories = self.module_resource_map.get(module, ['peer_reviewed'])
        
        # Add optional categories
        if include_textbooks and 'textbooks' not in categories:
            categories.append('textbooks')
        if include_consumer:
            categories.append('consumer_health')
        
        # Execute parallel searches
        results = await self.parallel_category_search(categories, query)
        
        # Process and rank results
        return self.process_comprehensive_results(results, query)
```

---

## 8. Complete Resource Summary Table

| Resource | Type | API Available | Priority | Records/Items |
|----------|------|--------------|----------|---------------|
| PubMed | Literature | Yes (E-utilities) | HIGH | 39M citations |
| Europe PMC | Literature | Yes (REST) | HIGH | 41M abstracts |
| DOAJ | Open Access | Yes (REST) | HIGH | 3,600 journals |
| NCBI Bookshelf | Textbooks | Yes (E-utilities) | HIGH | 7,000+ books |
| ClinicalTrials.gov | Trials | Yes (REST) | HIGH | 400K+ trials |
| MedlinePlus | Consumer | Yes (Connect) | MEDIUM | 1,000+ topics |
| RxNorm | Drug Data | Yes (REST) | HIGH | All US drugs |
| DailyMed | Drug Labels | Yes (REST) | MEDIUM | All FDA labels |
| OpenStax | Textbooks | Limited | MEDIUM | 10+ medical books |
| Open Textbook Library | Textbooks | No | MEDIUM | 100+ books |
| OpenFDA | Regulatory | Yes (REST) | MEDIUM | FDA data |
| Global Index Medicus | Regional | Limited | MEDIUM | Regional lit |
| WikiDoc | Wiki | Yes (MediaWiki) | LOW | Medical wiki |
| OpenEMR | EHR | Yes (FHIR) | LOW | Patient data |
| MedRxiv/BioRxiv | Preprints | Yes (API) | MEDIUM | 200K+ preprints |

---

## 9. Orchestrated Search Architecture

### 2.1 Unified Search Agent
```python
# agents/unified_search_agent.py
from typing import List, Dict, Set
import asyncio
from agents.pubmed_agent import PubMedAgent
from agents.europe_pmc_agent import EuropePMCAgent
from agents.doaj_agent import DOAJAgent
from agents.openfda_agent import OpenFDAAgent

class UnifiedMedicalSearchAgent:
    """
    Orchestrates searches across multiple medical databases
    """
    
    def __init__(self):
        self.agents = {
            'pubmed': PubMedAgent(),
            'europe_pmc': EuropePMCAgent(),
            'doaj': DOAJAgent(),
            'openfda': OpenFDAAgent()
        }
        self.deduplication_engine = DeduplicationEngine()
        
    async def comprehensive_search(
        self, 
        query: str, 
        module_type: str,
        sources: List[str] = None
    ) -> Dict:
        """
        Execute parallel searches across multiple databases
        """
        # Determine which sources to search based on module type
        if sources is None:
            sources = self.select_sources(module_type)
        
        # Execute searches in parallel
        search_tasks = []
        for source in sources:
            if source in self.agents:
                task = self.agents[source].search(query)
                search_tasks.append((source, task))
        
        # Gather results
        results = {}
        for source, task in search_tasks:
            try:
                results[source] = await task
            except Exception as e:
                logging.error(f"Search failed for {source}: {e}")
                results[source] = []
        
        # Deduplicate and merge
        merged_results = self.merge_and_deduplicate(results)
        
        # Rank by relevance and source quality
        ranked_results = self.rank_results(merged_results, query)
        
        return {
            'total_results': len(ranked_results),
            'sources_searched': sources,
            'papers': ranked_results,
            'source_distribution': self.calculate_distribution(results)
        }
    
    def select_sources(self, module_type: str) -> List[str]:
        """
        Select appropriate databases based on SWIFT module
        """
        source_map = {
            'SWIFT-C': ['pubmed', 'europe_pmc', 'doaj'],
            'SWIFT-R': ['pubmed', 'europe_pmc'],  # Radiology focus
            'SWIFT-G': ['pubmed', 'openfda', 'europe_pmc']  # Guidelines + regulatory
        }
        return source_map.get(module_type, ['pubmed', 'europe_pmc'])
    
    def merge_and_deduplicate(self, results: Dict[str, List]) -> List[Dict]:
        """
        Merge results and remove duplicates based on DOI/PMID
        """
        seen_ids = set()
        merged = []
        
        for source, papers in results.items():
            for paper in papers:
                # Create unique identifier
                paper_id = self.get_paper_id(paper)
                
                if paper_id not in seen_ids:
                    seen_ids.add(paper_id)
                    paper['sources'] = [source]
                    merged.append(paper)
                else:
                    # Add source to existing paper
                    for existing in merged:
                        if self.get_paper_id(existing) == paper_id:
                            existing['sources'].append(source)
                            break
        
        return merged
```

### 2.2 Intelligent Source Selection
```python
class SourceSelector:
    """
    Intelligently selects which databases to search based on query characteristics
    """
    
    def analyze_query(self, query: str) -> Dict:
        """
        Analyze query to determine optimal sources
        """
        indicators = {
            'drug_related': self.contains_drug_terms(query),
            'radiology': self.contains_imaging_terms(query),
            'guideline': self.contains_guideline_terms(query),
            'global_health': self.contains_regional_terms(query),
            'preprint': self.contains_recent_terms(query)
        }
        
        recommended_sources = []
        
        # Always include PubMed as baseline
        recommended_sources.append('pubmed')
        
        # Add specialized sources based on indicators
        if indicators['drug_related'] or indicators['guideline']:
            recommended_sources.append('openfda')
        
        if indicators['preprint'] or indicators['radiology']:
            recommended_sources.append('europe_pmc')  # Has preprints
        
        if indicators['global_health']:
            recommended_sources.append('global_index_medicus')
        
        # DOAJ for comprehensive open access
        recommended_sources.append('doaj')
        
        return {
            'recommended': list(set(recommended_sources)),
            'query_type': self.classify_query(indicators),
            'confidence': self.calculate_confidence(indicators)
        }
```

---

## 3. Implementation Roadmap

### Phase 1: Europe PMC Integration (Week 1-2)
- [ ] Implement Europe PMC API client
- [ ] Add preprint handling capabilities
- [ ] Integrate text-mining annotations
- [ ] Test with existing PubMed results for comparison

### Phase 2: DOAJ Integration (Week 2-3)
- [ ] Implement DOAJ search API
- [ ] Handle 1000-record limit with pagination
- [ ] Add open-access filtering logic
- [ ] Map DOAJ metadata to SWIFT format

### Phase 3: Unified Search (Week 3-4)
- [ ] Build orchestration layer
- [ ] Implement deduplication engine
- [ ] Create ranking algorithm
- [ ] Add source quality scoring

### Phase 4: Specialized Databases (Week 4-5)
- [ ] Global Index Medicus integration
- [ ] OpenFDA for drug/device information
- [ ] ClinicalTrials.gov for trial data
- [ ] Preprint servers (bioRxiv, medRxiv)

### Phase 5: Testing & Optimization (Week 5-6)
- [ ] Performance benchmarking
- [ ] Result quality validation
- [ ] API rate limit management
- [ ] Caching strategy implementation

---

## 4. API Rate Limits & Management

### Rate Limit Specifications
```yaml
API_LIMITS:
  PubMed:
    requests_per_second: 3
    max_results_per_request: 500
    requires_api_key: true
    
  Europe_PMC:
    requests_per_second: 10
    max_results_per_request: 1000
    requires_api_key: false
    
  DOAJ:
    requests_per_second: 5
    max_results_per_request: 100
    total_limit: 1000
    
  OpenFDA:
    requests_per_second: 40  # With API key
    max_results_per_request: 1000
    daily_limit: 120000
```

### Rate Limiter Implementation
```python
class RateLimiter:
    """
    Manages API rate limits across multiple sources
    """
    
    def __init__(self):
        self.limits = self.load_api_limits()
        self.request_history = defaultdict(deque)
        
    async def throttle(self, source: str):
        """
        Enforce rate limiting per API source
        """
        limit = self.limits.get(source, {'requests_per_second': 1})
        
        # Check request history
        now = time.time()
        history = self.request_history[source]
        
        # Remove old requests outside window
        window = 1.0 / limit['requests_per_second']
        while history and history[0] < now - window:
            history.popleft()
        
        # If at limit, wait
        if len(history) >= limit['requests_per_second']:
            sleep_time = window - (now - history[0])
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
        # Record this request
        self.request_history[source].append(time.time())
```

---

## 5. Data Normalization Layer

### Unified Paper Schema
```python
@dataclass
class UnifiedPaper:
    """
    Standardized paper format across all sources
    """
    # Core identifiers
    id: str  # Internal SWIFT ID
    doi: Optional[str]
    pmid: Optional[str]
    pmcid: Optional[str]
    
    # Bibliographic data
    title: str
    authors: List[Author]
    journal: str
    publication_date: datetime
    
    # Content
    abstract: str
    full_text_available: bool
    full_text_url: Optional[str]
    
    # Metadata
    sources: List[str]  # Which databases found this
    keywords: List[str]
    mesh_terms: List[str]
    
    # SWIFT-specific
    evidence_level: Optional[str]  # A/B/C/D
    clinical_relevance_score: float
    
    # Enrichments
    cited_by_count: int
    altmetric_score: Optional[float]
    is_open_access: bool
    license: Optional[str]
```

### Source-Specific Mappers
```python
class PaperMapper:
    """
    Maps source-specific formats to unified schema
    """
    
    def map_europepmc(self, pmc_paper: Dict) -> UnifiedPaper:
        """Map Europe PMC format to unified schema"""
        return UnifiedPaper(
            id=self.generate_swift_id(pmc_paper),
            doi=pmc_paper.get('doi'),
            pmid=pmc_paper.get('pmid'),
            pmcid=pmc_paper.get('pmcId'),
            title=pmc_paper.get('title', ''),
            authors=self.extract_authors_pmc(pmc_paper),
            journal=pmc_paper.get('journalTitle', ''),
            publication_date=self.parse_date(pmc_paper.get('firstPublicationDate')),
            abstract=pmc_paper.get('abstractText', ''),
            full_text_available=pmc_paper.get('isOpenAccess', False),
            full_text_url=self.construct_pmc_url(pmc_paper),
            sources=['europe_pmc'],
            keywords=pmc_paper.get('keywordList', {}).get('keyword', []),
            mesh_terms=self.extract_mesh_terms(pmc_paper),
            evidence_level=None,  # To be determined by evidence grader
            clinical_relevance_score=0.0,  # To be calculated
            cited_by_count=pmc_paper.get('citedByCount', 0),
            is_open_access=pmc_paper.get('isOpenAccess', False),
            license=pmc_paper.get('license')
        )
```

---

## 6. Search Quality Enhancement

### Multi-Source Ranking Algorithm
```python
class MultiSourceRanker:
    """
    Ranks results from multiple sources based on relevance and quality
    """
    
    def __init__(self):
        self.source_weights = {
            'pubmed': 1.0,      # Gold standard
            'europe_pmc': 0.95,  # Very comprehensive
            'doaj': 0.85,        # Open access focus
            'openfda': 0.9,      # Regulatory authority
            'global_index_medicus': 0.8  # Regional coverage
        }
        
    def calculate_paper_score(self, paper: UnifiedPaper, query: str) -> float:
        """
        Calculate composite relevance score
        """
        score = 0.0
        
        # 1. Source credibility score
        source_score = max([
            self.source_weights.get(source, 0.5) 
            for source in paper.sources
        ])
        score += source_score * 0.2
        
        # 2. Publication recency
        age_days = (datetime.now() - paper.publication_date).days
        recency_score = max(0, 1 - (age_days / 1825))  # 5 year decay
        score += recency_score * 0.15
        
        # 3. Citation impact
        citation_score = min(1, paper.cited_by_count / 100)
        score += citation_score * 0.15
        
        # 4. Text relevance
        relevance_score = self.calculate_text_relevance(paper, query)
        score += relevance_score * 0.3
        
        # 5. Evidence level bonus
        evidence_bonus = {
            'A': 0.2,
            'B': 0.15,
            'C': 0.1,
            'D': 0.05
        }.get(paper.evidence_level, 0)
        score += evidence_bonus
        
        # 6. Open access bonus
        if paper.is_open_access:
            score += 0.05
        
        return min(1.0, score)  # Cap at 1.0
```

---

## 7. Performance Optimization

### Caching Strategy
```python
class SearchCache:
    """
    Multi-level caching for search results
    """
    
    def __init__(self):
        self.memory_cache = TTLCache(maxsize=1000, ttl=3600)  # 1 hour
        self.redis_client = redis.Redis(
            host='localhost',
            decode_responses=True,
            db=1
        )
        
    async def get_cached_results(self, query_hash: str) -> Optional[Dict]:
        """
        Check cache hierarchy
        """
        # Level 1: Memory cache
        if query_hash in self.memory_cache:
            return self.memory_cache[query_hash]
        
        # Level 2: Redis cache
        redis_result = self.redis_client.get(f"search:{query_hash}")
        if redis_result:
            result = json.loads(redis_result)
            self.memory_cache[query_hash] = result  # Promote to memory
            return result
        
        return None
    
    async def cache_results(self, query_hash: str, results: Dict):
        """
        Cache at multiple levels
        """
        # Memory cache
        self.memory_cache[query_hash] = results
        
        # Redis cache with 24-hour expiry
        self.redis_client.setex(
            f"search:{query_hash}",
            86400,
            json.dumps(results)
        )
```

### Parallel Processing
```python
async def parallel_search_with_timeout(
    agents: Dict[str, BaseAgent],
    query: str,
    timeout: int = 30
) -> Dict[str, List]:
    """
    Execute searches in parallel with timeout protection
    """
    results = {}
    
    async def search_with_timeout(source: str, agent: BaseAgent):
        try:
            return source, await asyncio.wait_for(
                agent.search(query),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            logging.warning(f"Search timeout for {source}")
            return source, []
        except Exception as e:
            logging.error(f"Search error for {source}: {e}")
            return source, []
    
    # Create tasks for all agents
    tasks = [
        search_with_timeout(source, agent)
        for source, agent in agents.items()
    ]
    
    # Execute in parallel
    completed = await asyncio.gather(*tasks)
    
    # Collect results
    for source, papers in completed:
        results[source] = papers
    
    return results
```

---

## 8. Monitoring & Analytics

### Search Performance Dashboard
```python
class SearchAnalytics:
    """
    Track search performance across sources
    """
    
    def __init__(self):
        self.metrics = {
            'search_latency': defaultdict(list),
            'result_counts': defaultdict(list),
            'error_rates': defaultdict(int),
            'cache_hit_rate': 0.0,
            'source_contribution': defaultdict(int)
        }
        
    def log_search(self, source: str, latency: float, result_count: int):
        """
        Log search metrics
        """
        self.metrics['search_latency'][source].append(latency)
        self.metrics['result_counts'][source].append(result_count)
        
        # Calculate rolling averages
        if len(self.metrics['search_latency'][source]) > 100:
            self.metrics['search_latency'][source].pop(0)
            self.metrics['result_counts'][source].pop(0)
    
    def generate_report(self) -> Dict:
        """
        Generate performance report
        """
        report = {}
        
        for source in self.metrics['search_latency']:
            latencies = self.metrics['search_latency'][source]
            counts = self.metrics['result_counts'][source]
            
            report[source] = {
                'avg_latency': sum(latencies) / len(latencies),
                'p95_latency': sorted(latencies)[int(len(latencies) * 0.95)],
                'avg_results': sum(counts) / len(counts),
                'error_rate': self.metrics['error_rates'][source] / len(latencies),
                'searches': len(latencies)
            }
        
        return report
```

---

## 9. Configuration Management

### Environment Configuration
```yaml
# config/search_sources.yaml
search_sources:
  pubmed:
    enabled: true
    api_key: "${PUBMED_API_KEY}"
    base_url: "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    priority: 1
    
  europe_pmc:
    enabled: true
    api_key: null  # Not required
    base_url: "https://www.ebi.ac.uk/europepmc/webservices/rest"
    priority: 2
    
  doaj:
    enabled: true
    api_key: null
    base_url: "https://doaj.org/api/v3"
    priority: 3
    max_results: 1000  # API limitation
    
  openfda:
    enabled: true
    api_key: "${OPENFDA_API_KEY}"
    base_url: "https://api.fda.gov"
    priority: 4
    
  global_index_medicus:
    enabled: false  # Enable when API available
    base_url: "https://search.bvsalud.org/gim"
    priority: 5

default_sources:
  SWIFT-C: ["pubmed", "europe_pmc", "doaj"]
  SWIFT-R: ["pubmed", "europe_pmc"]
  SWIFT-G: ["pubmed", "openfda", "europe_pmc"]
```

---

## 10. Testing Strategy

### Integration Tests
```python
import pytest
import asyncio

class TestMultiSourceSearch:
    """
    Test suite for multi-source search integration
    """
    
    @pytest.mark.asyncio
    async def test_parallel_search(self):
        """Test parallel search execution"""
        agent = UnifiedMedicalSearchAgent()
        results = await agent.comprehensive_search(
            query="diabetes management",
            module_type="SWIFT-C",
            sources=["pubmed", "europe_pmc"]
        )
        
        assert results['total_results'] > 0
        assert len(results['sources_searched']) == 2
        assert 'papers' in results
        
    @pytest.mark.asyncio
    async def test_deduplication(self):
        """Test duplicate removal across sources"""
        # Create test data with known duplicates
        test_results = {
            'pubmed': [
                {'pmid': '12345', 'title': 'Test Paper 1'},
                {'pmid': '67890', 'title': 'Test Paper 2'}
            ],
            'europe_pmc': [
                {'pmid': '12345', 'title': 'Test Paper 1'},  # Duplicate
                {'pmid': '11111', 'title': 'Test Paper 3'}
            ]
        }
        
        agent = UnifiedMedicalSearchAgent()
        merged = agent.merge_and_deduplicate(test_results)
        
        assert len(merged) == 3  # Should have 3 unique papers
        
        # Check that sources are properly tracked
        paper_1 = next(p for p in merged if p.get('pmid') == '12345')
        assert set(paper_1['sources']) == {'pubmed', 'europe_pmc'}
    
    @pytest.mark.asyncio
    async def test_rate_limiting(self):
        """Test rate limiter functionality"""
        limiter = RateLimiter()
        
        # Simulate rapid requests
        start_time = time.time()
        for _ in range(5):
            await limiter.throttle('pubmed')  # 3 req/sec limit
        
        elapsed = time.time() - start_time
        assert elapsed >= 1.3  # Should take at least 1.3 seconds
```

---

## 11. Migration Plan

### Gradual Rollout Strategy
1. **Phase 1**: Shadow mode - Run new sources alongside PubMed
2. **Phase 2**: A/B testing - 10% of searches use multi-source
3. **Phase 3**: Progressive rollout - Increase to 50%, then 100%
4. **Phase 4**: Full production with all sources

### Backwards Compatibility
```python
class BackwardsCompatibleSearchAgent:
    """
    Maintains compatibility with existing PubMed-only code
    """
    
    def __init__(self, enable_multi_source: bool = False):
        self.multi_source_enabled = enable_multi_source
        self.pubmed_agent = PubMedAgent()
        self.unified_agent = UnifiedMedicalSearchAgent()
        
    async def search(self, query: str, **kwargs) -> List[Dict]:
        """
        Backwards compatible search method
        """
        if self.multi_source_enabled:
            # Use new multi-source search
            results = await self.unified_agent.comprehensive_search(
                query=query,
                **kwargs
            )
            return results['papers']
        else:
            # Fall back to PubMed only
            return await self.pubmed_agent.search(query)
```

---

## 12. Expected Outcomes

### Coverage Improvements
- **Current**: ~39 million citations (PubMed only)
- **With Complete NLM Ecosystem**:
  - PubMed: 39 million citations
  - Europe PMC: +41 million abstracts, +180k preprints
  - NCBI Bookshelf: +7,000 medical textbooks
  - ClinicalTrials.gov: +400,000 clinical trials
  - MedlinePlus: +1,000 health topics
  - RxNorm: Complete US drug database
  - DailyMed: All FDA drug labels
- **With Open Access Sources**:
  - DOAJ: +3,600 open access medical journals
  - OpenStax: +10 peer-reviewed textbooks
  - Open Textbook Library: +100 medical textbooks
  - MedRxiv/BioRxiv: +200,000 preprints
- **Total potential**: 80+ million searchable items PLUS thousands of full-text textbooks and clinical resources

### Quality Enhancements
- Access to preprints for cutting-edge research
- Complete drug interaction checking via RxNorm
- Clinical trial matching via ClinicalTrials.gov
- Patient education materials from MedlinePlus
- Full-text medical textbooks for reference
- Regional literature from developing countries
- Regulatory and safety data from FDA
- Open access priority for full-text availability
- Integration with existing EHR systems

### Functional Capabilities
- **Drug Safety**: Real-time interaction checking across multiple databases
- **Clinical Trials**: Automatic matching of patients to relevant trials
- **Education**: Direct access to textbook chapters for quick reference
- **Guidelines**: Combination of peer-reviewed literature with regulatory guidance
- **Global Health**: Access to region-specific health information
- **Consumer Health**: Patient-friendly explanations alongside clinical data

### Performance Targets
- Search latency: <5 seconds for multi-source search
- Deduplication accuracy: >95%
- Cache hit rate: >40% for common queries
- API reliability: >99.9% uptime
- Textbook search: <2 seconds for relevant chapters
- Drug interaction check: <1 second response time

---

## Conclusion

Expanding SWIFT's search capabilities beyond PubMed to include Europe PMC, DOAJ, and other open-source medical databases will significantly enhance the platform's value proposition. The proposed architecture ensures:

1. **Comprehensive Coverage**: Access to global medical literature
2. **Intelligent Orchestration**: Smart source selection based on query type
3. **Performance Optimization**: Caching and parallel processing
4. **Quality Assurance**: Deduplication and ranking algorithms
5. **Scalability**: Modular design for easy addition of new sources

The implementation can be done incrementally, starting with Europe PMC integration, which offers the highest value addition with minimal complexity.

---

## References

1. Europe PMC: https://europepmc.org
2. DOAJ API: https://doaj.org/api/v3
3. OpenFDA: https://open.fda.gov/apis/
4. Global Index Medicus: https://www.globalindexmedicus.net/
5. AI-Researcher Framework: https://github.com/HKUDS/AI-Researcher
6. SWIFT Platform Documentation: Internal project documents

---

*Document Version: 1.0*  
*Last Updated: January 2025*  
*Author: SWIFT Development Team*
