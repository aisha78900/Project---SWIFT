# SWIFT Research Agent Strategy Document
## Architecture Design & Implementation Plan

---

## Executive Summary

The SWIFT Research Agent serves as the foundational intelligence layer for the SWIFT platform, responsible for comprehensive medical literature discovery, analysis, and evidence synthesis. This document outlines the strategic approach for building a hierarchical, modular research system that prioritizes essential medical databases while maintaining extensibility for future enhancements.

---

## 1. Architecture Hierarchy

### Level 1: Unified Search Orchestrator (Top Level)
**Purpose**: Master coordinator that manages all search operations, deduplication, and result synthesis

**Core Responsibilities**:
- Intelligent source selection based on query analysis
- Parallel search coordination across multiple agents
- Cross-database deduplication and result merging
- Relevance ranking and filtering
- Cache management for performance optimization
- Module-specific (SWIFT-C/R/G) search strategies

### Level 2: Main Research Agent
**Purpose**: Primary research conductor that implements SWIFT-specific research logic

**Core Responsibilities**:
- Research pipeline orchestration
- Query expansion and refinement
- Evidence level determination
- Clinical relevance assessment
- Key findings extraction
- Theme identification and summarization
- Quality assurance of research results

### Level 3: Essential Database Agents (Required)

#### 3.1 PubMed Agent (MANDATORY)
**Purpose**: Primary medical literature source with 39M+ citations

**Key Features**:
- NCBI E-utilities integration
- MeSH term expansion
- Advanced query construction
- Citation network exploration
- Full-text retrieval via PMC

#### 3.2 NCBI Bookshelf Agent (MANDATORY)
**Purpose**: Medical textbooks and reference materials (7,000+ books)

**Key Features**:
- Textbook chapter search
- Reference material extraction
- Clinical guideline retrieval
- Drug monograph access
- Disease reference lookup

### Level 4: Optional Enhancement Agents

#### 4.1 Europe PMC Agent (RECOMMENDED)
- 41M+ abstracts including preprints
- Global literature coverage
- Open access priority

#### 4.2 ClinicalTrials.gov Agent (OPTIONAL)
- Active trial discovery
- Recruitment status tracking
- Results database access

#### 4.3 Other Agents (FUTURE)
- DOAJ (open access journals)
- OpenFDA (drug/device data)
- MedlinePlus (consumer health)
- RxNorm (drug terminology)

---

## 2. Implementation Strategy

### Phase 1: Core Foundation (Week 1)
**Goal**: Establish essential architecture with PubMed integration

```python
# Core Structure
UnifiedSearchOrchestrator (manages everything)
    └── SWIFTResearchAgent (research logic)
        ├── PubMedAgent (primary source)
        └── ResultProcessor (analysis)
```

**Deliverables**:
- [ ] Unified Search Orchestrator class
- [ ] Main Research Agent with pipeline
- [ ] PubMed Agent with E-utilities
- [ ] Basic deduplication engine
- [ ] Simple relevance ranker

### Phase 2: Essential Enhancement (Week 2)
**Goal**: Add NCBI Bookshelf and advanced features

```python
# Enhanced Structure
UnifiedSearchOrchestrator
    └── SWIFTResearchAgent
        ├── PubMedAgent
        ├── NCBIBookshelfAgent (textbooks)
        ├── EvidenceAnalyzer
        └── ClinicalRelevanceScorer
```

**Deliverables**:
- [ ] NCBI Bookshelf Agent
- [ ] Evidence level classifier
- [ ] Clinical relevance scoring
- [ ] Module-specific filters
- [ ] Advanced caching system

### Phase 3: Intelligent Features (Week 3)
**Goal**: Add intelligence and optimization

**Deliverables**:
- [ ] Query intelligence system
- [ ] MeSH term mapping
- [ ] Citation network analysis
- [ ] Theme extraction
- [ ] Performance monitoring

### Phase 4: Optional Extensions (Week 4+)
**Goal**: Add supplementary sources as needed

**Deliverables**:
- [ ] Europe PMC integration
- [ ] ClinicalTrials.gov agent
- [ ] Additional source adapters
- [ ] Advanced ML features

---

## 3. Technical Design Patterns

### 3.1 Hierarchical Command Pattern
```python
# Top-level orchestrator delegates to specialized agents
orchestrator.search()
    → research_agent.conduct_research()
        → pubmed_agent.search()
        → bookshelf_agent.search()
    → orchestrator.merge_results()
    → orchestrator.rank_and_filter()
```

### 3.2 Strategy Pattern for Modules
```python
# Different search strategies for different SWIFT modules
strategies = {
    'SWIFT-C': ClinicalSearchStrategy(),
    'SWIFT-R': RadiologySearchStrategy(),
    'SWIFT-G': GuidelineSearchStrategy()
}
```

### 3.3 Factory Pattern for Agents
```python
# Dynamic agent creation based on configuration
agent_factory.create_agent('pubmed')  # Always created
agent_factory.create_agent('bookshelf')  # Always created
agent_factory.create_agent('europe_pmc')  # Optional
```

### 3.4 Chain of Responsibility for Processing
```python
# Sequential processing pipeline
pipeline = [
    QueryExpander(),
    SearchExecutor(),
    Deduplicator(),
    RelevanceRanker(),
    EvidenceExtractor(),
    ResultFormatter()
]
```

---

## 4. Data Flow Architecture

```mermaid
graph TD
    A[User Query] --> B[Unified Search Orchestrator]
    B --> C{Query Analysis}
    C --> D[Source Selection]
    D --> E[SWIFT Research Agent]
    
    E --> F[PubMed Agent]
    E --> G[NCBI Bookshelf Agent]
    E --> H[Optional Agents]
    
    F --> I[Search Results]
    G --> I
    H --> I
    
    I --> J[Deduplication]
    J --> K[Relevance Ranking]
    K --> L[Evidence Extraction]
    L --> M[Module Filtering]
    M --> N[Final Results]
    
    style B fill:#e3f2fd
    style E fill:#f3e5f5
    style F fill:#ffebee
    style G fill:#ffebee
```

---

## 5. Core Components Specification

### 5.1 Unified Search Orchestrator
```python
class UnifiedSearchOrchestrator:
    """
    Top-level coordinator for all search operations
    
    Responsibilities:
    - Manages all search agents
    - Coordinates parallel searches
    - Handles deduplication
    - Performs ranking
    - Manages caching
    """
    
    def __init__(self):
        self.research_agent = SWIFTResearchAgent()
        self.cache = SearchCache()
        self.monitor = PerformanceMonitor()
    
    async def search(self, query: str, module: str) -> ResearchResults:
        # 1. Check cache
        # 2. Analyze query
        # 3. Delegate to research agent
        # 4. Process results
        # 5. Cache and return
```

### 5.2 SWIFT Research Agent
```python
class SWIFTResearchAgent:
    """
    Main research conductor implementing SWIFT logic
    
    Responsibilities:
    - Executes research pipeline
    - Manages database agents
    - Extracts evidence
    - Determines clinical relevance
    """
    
    def __init__(self):
        self.pubmed = PubMedAgent()  # Required
        self.bookshelf = NCBIBookshelfAgent()  # Required
        self.optional_agents = {}  # Loaded as needed
    
    async def conduct_research(self, query: str, config: Dict) -> Dict:
        # 1. Expand query
        # 2. Search essential sources
        # 3. Search optional sources if configured
        # 4. Analyze papers
        # 5. Extract evidence
        # 6. Return structured results
```

### 5.3 PubMed Agent
```python
class PubMedAgent:
    """
    Primary medical literature database interface
    
    Features:
    - E-utilities API integration
    - MeSH term expansion
    - Citation network traversal
    - PMC full-text retrieval
    """
    
    async def search(self, query: str) -> List[Paper]:
        # 1. Build query with MeSH
        # 2. Execute search
        # 3. Fetch details
        # 4. Parse results
        # 5. Return papers
```

### 5.4 NCBI Bookshelf Agent
```python
class NCBIBookshelfAgent:
    """
    Medical textbook and reference database
    
    Features:
    - Textbook search
    - Chapter extraction
    - Clinical guidelines
    - Drug references
    """
    
    async def search(self, query: str) -> List[Reference]:
        # 1. Search bookshelf
        # 2. Extract chapters
        # 3. Parse content
        # 4. Return references
```

---

## 6. Query Intelligence System

### 6.1 Query Analysis
```python
class QueryAnalyzer:
    """Analyzes queries to optimize search strategy"""
    
    def analyze(self, query: str) -> QueryProfile:
        return QueryProfile(
            medical_concepts=self.extract_medical_concepts(query),
            query_type=self.classify_query_type(query),
            required_sources=self.determine_required_sources(query),
            filters=self.extract_filters(query)
        )
```

### 6.2 Query Types and Source Mapping
| Query Type | PubMed | Bookshelf | Europe PMC | ClinicalTrials |
|------------|--------|-----------|------------|----------------|
| Clinical Management | ✓✓✓ | ✓✓ | ✓ | - |
| Drug Information | ✓✓ | ✓✓✓ | ✓ | - |
| Disease Overview | ✓✓ | ✓✓✓ | ✓ | - |
| Latest Research | ✓✓✓ | - | ✓✓ | ✓ |
| Guidelines | ✓✓ | ✓✓✓ | ✓ | - |
| Imaging/Radiology | ✓✓✓ | ✓ | ✓ | - |

---

## 7. Module-Specific Strategies

### 7.1 SWIFT-C (Clinical)
**Priority Sources**: PubMed → Bookshelf → ClinicalTrials

**Search Focus**:
- Treatment efficacy studies
- Clinical trials and RCTs
- Diagnostic accuracy studies
- Therapeutic guidelines

**Filters**:
- Evidence level ≥ 2b
- Last 5 years priority
- Human studies only

### 7.2 SWIFT-R (Radiology)
**Priority Sources**: PubMed → Bookshelf

**Search Focus**:
- Imaging technique studies
- Radiological findings
- Diagnostic imaging guidelines
- Image interpretation guides

**Filters**:
- Radiology journals priority
- Image-heavy content
- Case studies included

### 7.3 SWIFT-G (Guidelines)
**Priority Sources**: Bookshelf → PubMed → Europe PMC

**Search Focus**:
- Clinical practice guidelines
- Systematic reviews
- Consensus statements
- Professional society recommendations

**Filters**:
- Guideline publication type
- Evidence level 1a priority
- Professional organizations

---

## 8. Performance Optimization

### 8.1 Caching Strategy
```python
# Three-tier caching
cache_levels = {
    'L1': MemoryCache(ttl=3600),      # 1 hour in-memory
    'L2': RedisCache(ttl=86400),      # 24 hours Redis
    'L3': DatabaseCache(ttl=604800)   # 7 days PostgreSQL
}
```

### 8.2 Rate Limiting
```python
rate_limits = {
    'pubmed': RateLimit(10, 'per_second'),  # With API key
    'pubmed_no_key': RateLimit(3, 'per_second'),
    'bookshelf': RateLimit(5, 'per_second'),
    'europe_pmc': RateLimit(10, 'per_second')
}
```

### 8.3 Parallel Processing
```python
# Parallel search with timeout
async def parallel_search(agents, query):
    tasks = [agent.search(query) for agent in agents]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return [r for r in results if not isinstance(r, Exception)]
```

---

## 9. Quality Assurance

### 9.1 Result Validation
- Minimum abstract length: 100 characters
- Required fields: title, authors, year
- Valid date range: 1950-present
- Language verification
- Duplicate detection threshold: 85% similarity

### 9.2 Evidence Quality Metrics
```python
quality_scores = {
    'systematic_review': 10,
    'rct': 8,
    'cohort_study': 6,
    'case_control': 4,
    'case_series': 2,
    'expert_opinion': 1
}
```

### 9.3 Relevance Scoring Formula
```
relevance_score = (
    title_match_weight * 3.0 +
    abstract_match_weight * 1.5 +
    mesh_match_weight * 2.0 +
    recency_factor * 1.2 +
    citation_impact * 0.5 +
    evidence_quality_score * 2.0
) * module_specific_boost
```

---

## 10. Error Handling & Resilience

### 10.1 Graceful Degradation
```python
# If optional sources fail, continue with essentials
try:
    optional_results = await optional_agent.search(query)
except Exception as e:
    logger.warning(f"Optional source failed: {e}")
    optional_results = []
```

### 10.2 Retry Strategy
```python
retry_config = {
    'max_attempts': 3,
    'backoff_factor': 2,
    'max_delay': 30,
    'retry_on': [ConnectionError, TimeoutError]
}
```

### 10.3 Fallback Mechanisms
1. **Primary Fallback**: If PubMed fails → Use cached results
2. **Secondary Fallback**: If Bookshelf fails → Increase PubMed depth
3. **Tertiary Fallback**: If all fail → Return best cached results with warning

---

## 11. Testing Strategy

### 11.1 Unit Tests
- Individual agent functionality
- Query parsing and expansion
- Deduplication accuracy
- Ranking algorithm correctness
- Cache operations

### 11.2 Integration Tests
- Multi-agent coordination
- End-to-end search pipeline
- Module-specific workflows
- Error recovery scenarios
- Performance benchmarks

### 11.3 Test Coverage Targets
- Core Components: >90%
- Essential Agents: >85%
- Optional Agents: >75%
- Integration Paths: >80%

---

## 12. Implementation Timeline

### Week 1: Foundation
- Day 1-2: Unified Orchestrator structure
- Day 3-4: Main Research Agent
- Day 5: PubMed Agent core
- Day 6-7: Basic testing

### Week 2: Essential Features
- Day 1-2: NCBI Bookshelf Agent
- Day 3: Deduplication engine
- Day 4: Relevance ranking
- Day 5-6: Module strategies
- Day 7: Integration testing

### Week 3: Intelligence Layer
- Day 1-2: Query analyzer
- Day 3: MeSH mapping
- Day 4: Evidence extraction
- Day 5: Clinical relevance
- Day 6-7: Performance optimization

### Week 4: Polish & Extend
- Day 1-2: Caching system
- Day 3: Monitoring/analytics
- Day 4-5: Optional agents
- Day 6-7: Documentation & deployment

---

## 13. Success Metrics

### Performance Metrics
- Search latency: <5 seconds for essential sources
- Deduplication accuracy: >95%
- Relevant results in top 10: >80%
- Cache hit ratio: >40%
- API reliability: >99.9%

### Quality Metrics
- Evidence level identification: >90% accuracy
- Clinical relevance scoring: >85% agreement with experts
- Key findings extraction: >75% precision
- Module-appropriate filtering: >90% accuracy

### Scale Metrics
- Papers processed per search: 100-500
- Concurrent searches supported: 50+
- Daily search capacity: 10,000+
- Cache storage efficiency: <100MB per 1000 searches

---

## 14. Future Enhancements

### Phase 1 (Months 1-3)
- Add Europe PMC for preprints
- Implement ClinicalTrials.gov
- Enhance MeSH term mapping
- Add citation network analysis

### Phase 2 (Months 4-6)
- Machine learning relevance ranking
- Semantic search capabilities
- Full-text analysis when available
- Automated evidence synthesis

### Phase 3 (Months 7-12)
- Natural language query understanding
- Multi-language support
- Real-time alerts for new literature
- Integration with EHR systems

---

## 15. Risk Mitigation

### Technical Risks
| Risk | Impact | Mitigation |
|------|--------|------------|
| API rate limits | High | Implement caching, rate limiting, API keys |
| Source unavailability | High | Fallback sources, cached results |
| Poor relevance | Medium | ML ranking, user feedback loop |
| Slow performance | Medium | Parallel processing, optimization |
| Data inconsistency | Low | Validation, deduplication |

### Operational Risks
| Risk | Impact | Mitigation |
|------|--------|------------|
| API key expiration | High | Monitoring, auto-renewal |
| Cache overflow | Medium | TTL management, size limits |
| High usage costs | Medium | Usage monitoring, quotas |
| Dependency updates | Low | Version pinning, testing |

---

## Conclusion

This strategy provides a robust, scalable foundation for the SWIFT Research Agent with clear priorities:

1. **Essential First**: PubMed and NCBI Bookshelf as mandatory sources
2. **Hierarchical Architecture**: Clear separation of responsibilities
3. **Module-Specific**: Tailored strategies for SWIFT-C/R/G
4. **Performance Focused**: Caching, parallel processing, optimization
5. **Quality Assured**: Evidence-based ranking and validation
6. **Future-Ready**: Extensible design for additional sources

The implementation follows a phased approach ensuring core functionality is delivered first, with optional enhancements added based on need and resources.

---

*Document Version: 1.0*  
*Last Updated: January 2025*  
*Status: Strategic Planning Phase*  
*Next Step: Begin Phase 1 Implementation*
