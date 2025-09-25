# Enhanced SWIFT Platform Architecture
## Multi-Agent System for Medical Knowledge Distillation

**Version**: 3.0  
**Date**: September 10, 2025  
**Status**: Enhanced Architecture with Agent-Based Design

---

## 1. Executive Summary

The enhanced SWIFT platform transforms from a simple text processor into an intelligent, multi-agent system that orchestrates specialized agents for research, content creation, and visual enhancement. Inspired by the AI-Researcher framework, this architecture introduces autonomous agents that collaborate to produce comprehensive, evidence-based medical articles with rich multimedia content.

### Key Enhancements:
- **Research Agent**: Autonomous literature discovery and analysis
- **Content Writing Agent**: Specialized medical content generation
- **Image Selection Agent**: Intelligent visual content curation
- **Quality Assurance Agent**: Medical accuracy validation
- **Agent Orchestrator**: Coordination and workflow management

---

## 2. Agent-Based Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   SWIFT AGENT ORCHESTRATOR                   │
│                 (Central Coordination System)                │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   Research    │    │Content Writer │    │Image Selection│
│     Agent     │◄──►│     Agent     │◄──►│     Agent     │
└───────────────┘    └───────────────┘    └───────────────┘
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   PubMed      │    │   Gemini Pro  │    │  MediCat/ROCO │
│   Searcher    │    │   2.5 LLM     │    │   Databases   │
└───────────────┘    └───────────────┘    └───────────────┘
```

---

## 3. Core Agent Components

### 3.1 Research Agent System

```python
class ResearchAgent:
    """
    Autonomous agent for medical literature research and analysis
    Inspired by AI-Researcher's research_agent architecture
    """
    
    def __init__(self):
        self.pubmed_searcher = PubMedSearcher()
        self.paper_analyzer = PaperAnalyzer()
        self.concept_extractor = ConceptExtractor()
        self.evidence_grader = EvidenceGrader()
        
    async def conduct_research(self, topic, module_type):
        """
        Multi-stage research pipeline
        """
        # Stage 1: Literature Discovery
        search_strategy = self.generate_search_strategy(topic, module_type)
        papers = await self.discover_literature(search_strategy)
        
        # Stage 2: Relevance Filtering
        relevant_papers = self.filter_by_relevance(papers, topic)
        
        # Stage 3: Deep Analysis
        analyzed_content = await self.analyze_papers(relevant_papers)
        
        # Stage 4: Evidence Synthesis
        synthesized_knowledge = self.synthesize_evidence(analyzed_content)
        
        return ResearchResults(
            papers=relevant_papers,
            key_findings=synthesized_knowledge,
            evidence_levels=self.grade_evidence(synthesized_knowledge)
        )
```

#### 3.1.1 Literature Discovery Pipeline

```
User Query → Query Expansion → Multi-Database Search → Deduplication → Initial Pool
                    │
                    ▼
            MeSH Term Mapping
            UMLS Concept Expansion
            Synonym Generation
```

#### 3.1.2 Paper Analysis Components

- **Abstract Processor**: Rapid screening and relevance scoring
- **Full-Text Analyzer**: Deep content extraction and understanding
- **Citation Network Explorer**: Related work discovery
- **Meta-Analysis Detector**: Identification of high-value systematic reviews

### 3.2 Content Writing Agent

```python
class ContentWriterAgent:
    """
    Specialized agent for generating SWIFT-compliant medical content
    """
    
    def __init__(self, module_type):
        self.module_type = module_type  # SWIFT-R, SWIFT-C, or SWIFT-G
        self.template_manager = TemplateManager(module_type)
        self.llm_client = GeminiProClient()
        self.style_enforcer = StyleEnforcer()
        
    async def generate_article(self, research_results, outline):
        """
        Multi-phase content generation
        """
        # Phase 1: Structure Planning
        article_structure = self.plan_structure(research_results, outline)
        
        # Phase 2: Section Generation
        sections = []
        for section_spec in article_structure:
            content = await self.generate_section(
                section_spec,
                research_results,
                previous_sections=sections
            )
            sections.append(content)
            
        # Phase 3: Style Enforcement
        formatted_article = self.enforce_swift_style(sections)
        
        # Phase 4: Reference Integration
        final_article = self.integrate_references(formatted_article, research_results)
        
        return final_article
```

#### 3.2.1 Module-Specific Templates

**SWIFT-R (Radiology)**:
```
- Quick Imaging Synopsis
- Key Imaging Points
- Imaging Characteristics
- Measurement Protocol
- Differential Diagnosis
- Management Strategy
```

**SWIFT-C (Clinical)**:
```
- Quick Clinical Synopsis
- Key Clinical Points
- Etiology & Risk Factors
- Clinical Assessment
- Diagnostic Approach
- Management Strategy
```

**SWIFT-G (Guidelines)**:
```
- Quick Guideline Synopsis
- Key Implementation Points
- Protocol Activation Criteria
- Core Protocol Components
- Quality Metrics & Compliance
```

### 3.3 Image Selection Agent

```python
class ImageSelectionAgent:
    """
    Intelligent agent for medical image curation and selection
    """
    
    def __init__(self):
        self.medicat_index = MediCatIndex()
        self.roco_index = ROCOIndex()
        self.concept_matcher = ConceptMatcher()
        self.relevance_scorer = RelevanceScorer()
        
    async def select_images(self, article_content, section_metadata):
        """
        Context-aware image selection pipeline
        """
        # Step 1: Concept Extraction
        medical_concepts = self.extract_concepts(article_content)
        
        # Step 2: Multi-Source Search
        candidate_images = await self.search_images(
            concepts=medical_concepts,
            modality=section_metadata.preferred_modality,
            clinical_context=section_metadata.context
        )
        
        # Step 3: Relevance Scoring
        scored_images = self.score_relevance(
            images=candidate_images,
            context=article_content,
            criteria=self.get_selection_criteria(section_metadata)
        )
        
        # Step 4: Diversity Optimization
        final_selection = self.optimize_selection(
            scored_images,
            max_images=section_metadata.image_count,
            diversity_factors=['modality', 'view', 'pathology']
        )
        
        return final_selection
```

### 3.4 Quality Assurance Agent

```python
class QualityAssuranceAgent:
    """
    Medical accuracy and compliance validation agent
    """
    
    def __init__(self):
        self.medical_validator = MedicalValidator()
        self.guideline_checker = GuidelineChecker()
        self.reference_verifier = ReferenceVerifier()
        
    async def validate_article(self, article, research_results):
        """
        Multi-layer validation pipeline
        """
        validation_report = ValidationReport()
        
        # Layer 1: Medical Accuracy
        medical_check = await self.medical_validator.check(
            article.content,
            research_results.evidence
        )
        validation_report.add(medical_check)
        
        # Layer 2: Guideline Compliance
        guideline_check = self.guideline_checker.verify(
            article.recommendations,
            current_guidelines=self.fetch_current_guidelines()
        )
        validation_report.add(guideline_check)
        
        # Layer 3: Reference Integrity
        reference_check = await self.reference_verifier.validate(
            article.references,
            original_sources=research_results.papers
        )
        validation_report.add(reference_check)
        
        return validation_report
```

---

## 4. Agent Orchestrator Design

```python
class SWIFTOrchestrator:
    """
    Central orchestration system managing all agents
    Inspired by AI-Researcher's main_ai_researcher.py
    """
    
    def __init__(self):
        self.research_agent = ResearchAgent()
        self.content_agents = {
            'SWIFT-R': ContentWriterAgent('radiology'),
            'SWIFT-C': ContentWriterAgent('clinical'),
            'SWIFT-G': ContentWriterAgent('guidelines')
        }
        self.image_agent = ImageSelectionAgent()
        self.qa_agent = QualityAssuranceAgent()
        self.state_manager = StateManager()
        
    async def generate_swift_article(self, request: ArticleRequest):
        """
        Complete article generation pipeline with agent coordination
        """
        # Initialize workflow state
        workflow_state = self.state_manager.initialize(request)
        
        try:
            # Stage 1: Research Phase
            workflow_state.update_status("Conducting research...")
            research_results = await self.research_agent.conduct_research(
                topic=request.topic,
                module_type=request.module_type
            )
            workflow_state.add_results('research', research_results)
            
            # Stage 2: Content Generation Phase
            workflow_state.update_status("Generating content...")
            content_agent = self.content_agents[request.module_type]
            article_draft = await content_agent.generate_article(
                research_results=research_results,
                outline=request.custom_outline or self.generate_default_outline(request)
            )
            workflow_state.add_results('draft', article_draft)
            
            # Stage 3: Image Integration Phase
            if request.include_images:
                workflow_state.update_status("Selecting relevant images...")
                images = await self.image_agent.select_images(
                    article_content=article_draft,
                    section_metadata=self.extract_section_metadata(article_draft)
                )
                article_with_images = self.integrate_images(article_draft, images)
                workflow_state.add_results('images', images)
            else:
                article_with_images = article_draft
                
            # Stage 4: Quality Assurance Phase
            workflow_state.update_status("Validating content...")
            validation_report = await self.qa_agent.validate_article(
                article=article_with_images,
                research_results=research_results
            )
            
            if not validation_report.is_valid():
                # Iterative refinement
                article_with_images = await self.refine_article(
                    article_with_images,
                    validation_report.issues
                )
                
            # Stage 5: Finalization
            final_article = self.finalize_article(
                article=article_with_images,
                metadata=workflow_state.get_metadata()
            )
            
            return GenerationResult(
                success=True,
                article=final_article,
                workflow_state=workflow_state,
                validation_report=validation_report
            )
            
        except Exception as e:
            workflow_state.log_error(e)
            return GenerationResult(
                success=False,
                error=str(e),
                workflow_state=workflow_state
            )
```

### 4.1 Workflow State Management

```python
class StateManager:
    """
    Manages workflow state and inter-agent communication
    """
    
    def __init__(self):
        self.states = {}
        self.message_queue = asyncio.Queue()
        self.event_bus = EventBus()
        
    def initialize(self, request):
        state = WorkflowState(
            id=generate_workflow_id(),
            request=request,
            created_at=datetime.now(),
            status="initialized"
        )
        self.states[state.id] = state
        return state
        
    async def broadcast_event(self, event_type, data):
        """
        Enable inter-agent communication
        """
        await self.event_bus.publish(event_type, data)
```

---

## 5. Enhanced Data Flow Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                    (Gradio Web Platform)                        │
└────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌────────────────────────────────────────────────────────────────┐
│                      SWIFT Orchestrator                         │
│                   (Agent Coordination Layer)                    │
└────────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Research   │      │Content Writer│      │Image Selection│
│    Agent     │◄────►│    Agent     │◄────►│    Agent     │
└──────────────┘      └──────────────┘      └──────────────┘
        │                      │                      │
        ▼                      ▼                      ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   PubMed &   │      │  Gemini Pro  │      │MediCat & ROCO│
│  Literature  │      │   2.5 API    │      │  Databases   │
└──────────────┘      └──────────────┘      └──────────────┘
                                │
                                ▼
┌────────────────────────────────────────────────────────────────┐
│                    Quality Assurance Agent                      │
│              (Validation & Compliance Checking)                 │
└────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌────────────────────────────────────────────────────────────────┐
│                      Final SWIFT Article                        │
│            (Validated, Formatted, Image-Enhanced)               │
└────────────────────────────────────────────────────────────────┘
```

---

## 6. Research Agent Deep Dive

### 6.1 Literature Search Strategy

```python
class PubMedSearcher:
    """
    Advanced PubMed search with intelligent query construction
    """
    
    def __init__(self):
        self.entrez_client = EntrezClient()
        self.mesh_mapper = MeSHMapper()
        self.query_optimizer = QueryOptimizer()
        
    async def search(self, topic, filters):
        """
        Multi-strategy search approach
        """
        # Strategy 1: Direct keyword search
        keyword_results = await self.keyword_search(topic, filters)
        
        # Strategy 2: MeSH-based search
        mesh_terms = self.mesh_mapper.map_to_mesh(topic)
        mesh_results = await self.mesh_search(mesh_terms, filters)
        
        # Strategy 3: Citation network expansion
        seed_papers = keyword_results[:5]  # Top 5 as seeds
        citation_results = await self.citation_expansion(seed_papers)
        
        # Strategy 4: Similar article search
        similar_results = await self.similar_article_search(seed_papers)
        
        # Combine and deduplicate
        all_results = self.combine_results([
            keyword_results,
            mesh_results,
            citation_results,
            similar_results
        ])
        
        return self.rank_by_relevance(all_results, topic)
```

### 6.2 Paper Analysis Pipeline

```python
class PaperAnalyzer:
    """
    Deep analysis of medical literature
    """
    
    def __init__(self):
        self.text_extractor = TextExtractor()
        self.section_parser = SectionParser()
        self.evidence_extractor = EvidenceExtractor()
        
    async def analyze(self, paper):
        """
        Comprehensive paper analysis
        """
        # Extract full text
        full_text = await self.text_extractor.extract(paper.url)
        
        # Parse sections
        sections = self.section_parser.parse(full_text)
        
        # Extract key information
        analysis_result = {
            'methodology': self.extract_methodology(sections.methods),
            'findings': self.extract_findings(sections.results),
            'conclusions': self.extract_conclusions(sections.discussion),
            'evidence_level': self.determine_evidence_level(paper, sections),
            'clinical_relevance': self.assess_clinical_relevance(sections),
            'limitations': self.extract_limitations(sections.limitations)
        }
        
        return PaperAnalysis(paper=paper, analysis=analysis_result)
```

### 6.3 Evidence Synthesis

```python
class EvidenceSynthesizer:
    """
    Synthesizes evidence from multiple sources
    """
    
    def synthesize(self, analyzed_papers):
        """
        Multi-paper evidence synthesis
        """
        # Group by evidence level
        evidence_groups = self.group_by_evidence_level(analyzed_papers)
        
        # Extract consensus findings
        consensus = self.find_consensus_points(evidence_groups)
        
        # Identify contradictions
        contradictions = self.identify_contradictions(analyzed_papers)
        
        # Weight by study quality
        weighted_findings = self.weight_findings(
            analyzed_papers,
            weights={
                'meta_analysis': 1.0,
                'systematic_review': 0.9,
                'rct': 0.8,
                'cohort_study': 0.6,
                'case_study': 0.4
            }
        )
        
        return SynthesizedEvidence(
            consensus=consensus,
            contradictions=contradictions,
            weighted_findings=weighted_findings,
            evidence_summary=self.generate_summary(weighted_findings)
        )
```

---

## 7. Content Generation Enhancement

### 7.1 Advanced Prompt Engineering

```python
class PromptManager:
    """
    Sophisticated prompt construction for Gemini Pro 2.5
    """
    
    def construct_generation_prompt(self, section_type, research_data, constraints):
        """
        Build context-aware prompts
        """
        base_prompt = self.get_base_prompt(section_type)
        
        enhanced_prompt = f"""
        {base_prompt}
        
        CONTEXT:
        - Module Type: {constraints.module_type}
        - Target Audience: {constraints.audience}
        - Evidence Level Required: {constraints.evidence_level}
        
        SOURCE MATERIAL:
        {self.format_research_data(research_data)}
        
        STYLE REQUIREMENTS:
        - Maximum {constraints.bullet_points} bullet points
        - Each point ≤ {constraints.max_words} words
        - Include evidence level [A/B/C] for each point
        - Use active voice
        - Focus on actionable insights
        
        SPECIFIC INSTRUCTIONS:
        {self.get_section_specific_instructions(section_type)}
        
        Generate the content following the SWIFT format precisely.
        """
        
        return enhanced_prompt
```

### 7.2 Iterative Content Refinement

```python
class ContentRefiner:
    """
    Iterative refinement of generated content
    """
    
    async def refine(self, initial_content, quality_metrics):
        """
        Multi-pass refinement process
        """
        refined_content = initial_content
        
        for iteration in range(self.max_iterations):
            # Evaluate current quality
            metrics = await self.evaluate_quality(refined_content)
            
            if metrics.meets_threshold(quality_metrics):
                break
                
            # Generate refinement prompt
            refinement_prompt = self.generate_refinement_prompt(
                content=refined_content,
                issues=metrics.identify_issues(),
                target_metrics=quality_metrics
            )
            
            # Apply refinement
            refined_content = await self.llm_client.refine(
                refinement_prompt,
                refined_content
            )
            
        return refined_content
```

---

## 8. Image Integration Enhancement

### 8.1 Contextual Image Matching

```python
class ContextualImageMatcher:
    """
    Advanced image-text alignment
    """
    
    def match_images_to_content(self, text_content, image_pool):
        """
        Sophisticated image-text matching
        """
        # Extract semantic features from text
        text_embeddings = self.text_encoder.encode(text_content)
        
        # Extract visual-semantic features from images
        image_features = []
        for image in image_pool:
            features = {
                'visual_embedding': self.visual_encoder.encode(image.data),
                'caption_embedding': self.text_encoder.encode(image.caption),
                'umls_concepts': image.umls_concepts,
                'modality': image.modality
            }
            image_features.append(features)
            
        # Multi-modal similarity scoring
        scores = []
        for img_feat in image_features:
            score = self.calculate_multimodal_similarity(
                text_embeddings,
                img_feat,
                weights={
                    'visual': 0.3,
                    'caption': 0.4,
                    'concept': 0.3
                }
            )
            scores.append(score)
            
        # Return top matches
        return self.select_top_matches(image_pool, scores)
```

### 8.2 Image Placement Optimization

```python
class ImagePlacementOptimizer:
    """
    Optimal positioning of images within articles
    """
    
    def optimize_placement(self, article_sections, selected_images):
        """
        Determine optimal image positions
        """
        placements = []
        
        for section in article_sections:
            # Analyze section content
            section_analysis = self.analyze_section(section)
            
            # Find best matching images
            relevant_images = self.find_relevant_images(
                section_analysis,
                selected_images
            )
            
            # Determine optimal positions
            for image in relevant_images:
                position = self.calculate_optimal_position(
                    section_content=section.content,
                    image_relevance=image.relevance_scores,
                    reading_flow=section_analysis.reading_flow
                )
                
                placements.append(ImagePlacement(
                    image=image,
                    section=section.id,
                    position=position,
                    caption=self.generate_contextual_caption(image, section)
                ))
                
        return placements
```

---

## 9. Quality Assurance Framework

### 9.1 Medical Accuracy Validation

```python
class MedicalAccuracyValidator:
    """
    Comprehensive medical content validation
    """
    
    async def validate(self, content, evidence_base):
        """
        Multi-layer medical validation
        """
        validation_results = []
        
        # Check drug dosages
        drug_validation = await self.validate_drug_information(
            content,
            reference_database=self.drug_database
        )
        validation_results.append(drug_validation)
        
        # Verify diagnostic criteria
        diagnostic_validation = self.validate_diagnostic_criteria(
            content,
            current_guidelines=self.guideline_database
        )
        validation_results.append(diagnostic_validation)
        
        # Check contraindications
        contraindication_check = self.check_contraindications(
            content,
            known_contraindications=self.contraindication_database
        )
        validation_results.append(contraindication_check)
        
        # Verify evidence alignment
        evidence_alignment = self.verify_evidence_alignment(
            content,
            source_evidence=evidence_base
        )
        validation_results.append(evidence_alignment)
        
        return MedicalValidationReport(results=validation_results)
```

### 9.2 Compliance Checking

```python
class ComplianceChecker:
    """
    Regulatory and guideline compliance verification
    """
    
    def check_compliance(self, article, module_type):
        """
        Module-specific compliance checking
        """
        compliance_rules = self.get_compliance_rules(module_type)
        
        violations = []
        for rule in compliance_rules:
            if not rule.check(article):
                violations.append(ComplianceViolation(
                    rule=rule,
                    section=rule.identify_violation_location(article),
                    severity=rule.severity,
                    remediation=rule.suggest_remediation()
                ))
                
        return ComplianceReport(
            compliant=len(violations) == 0,
            violations=violations
        )
```

---

## 10. Implementation Roadmap

### Phase 1: Foundation (Weeks 1-2)
- Set up agent framework infrastructure
- Implement basic orchestrator
- Create agent communication protocols
- Establish state management system

### Phase 2: Research Agent (Weeks 3-4)
- Implement PubMed search integration
- Build paper analysis pipeline
- Create evidence synthesis module
- Test research quality

### Phase 3: Content Generation (Weeks 5-6)
- Adapt content writer agents for each module
- Implement prompt engineering system
- Create refinement pipeline
- Validate output quality

### Phase 4: Image Integration (Weeks 7-8)
- Process MediCat and ROCO datasets
- Build image selection algorithms
- Implement placement optimization
- Test visual enhancement

### Phase 5: Quality Assurance (Weeks 9-10)
- Implement medical validation
- Create compliance checking
- Build feedback loops
- Establish monitoring

### Phase 6: Integration & Testing (Weeks 11-12)
- Full system integration
- End-to-end testing
- Performance optimization
- User acceptance testing

---

## 11. Technical Stack

### Core Technologies
- **Language**: Python 3.9+
- **Agent Framework**: Custom (inspired by AI-Researcher)
- **Async Processing**: asyncio, aiohttp
- **LLM**: Gemini Pro 2.5
- **Database**: PostgreSQL with pgVector
- **Search**: Elasticsearch for document indexing
- **Message Queue**: Redis for inter-agent communication
- **Frontend**: Gradio with custom enhancements

### AI/ML Libraries
- **NLP**: spaCy, scikit-learn
- **Embeddings**: sentence-transformers
- **Vision**: torchvision, CLIP
- **Medical NLP**: scispaCy, BioBERT

### Medical Resources
- **PubMed API**: Entrez Programming Utilities
- **UMLS**: Unified Medical Language System
- **MeSH**: Medical Subject Headings
- **ICD-10**: International Classification of Diseases

---

## 12. Monitoring and Observability

```python
class SWIFTMonitor:
    """
    System-wide monitoring and observability
    """
    
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.logger = StructuredLogger()
        self.tracer = DistributedTracer()
        
    def track_agent_performance(self, agent_id, metrics):
        """
        Track individual agent performance
        """
        self.metrics_collector.record({
            'agent_id': agent_id,
            'response_time': metrics.response_time,
            'success_rate': metrics.success_rate,
            'resource_usage': metrics.resource_usage
        })
        
    def track_article_generation(self, workflow_id, stages):
        """
        Track complete article generation pipeline
        """
        for stage in stages:
            self.tracer.add_span(
                workflow_id=workflow_id,
                stage_name=stage.name,
                duration=stage.duration,
                metadata=stage.metadata
            )
```

---

## 13. References and Inspiration

### AI-Researcher Components Utilized:
- Agent orchestration pattern from `main_ai_researcher.py`
- Research workflow from `research_agent/`
- Paper generation concepts from `paper_agent/`
- Web interface structure from `web_ai_researcher.py`
- State management patterns from `global_state.py`

### Medical Domain Resources:
- MediCat Dataset: https://github.com/allenai/medicat
- ROCO Dataset: https://github.com/razorx89/roco-dataset
- PubMed Central: https://www.ncbi.nlm.nih.gov/pmc/
- UMLS: https://www.nlm.nih.gov/research/umls/

### Key Design Patterns:
- **Agent Pattern**: Autonomous, specialized components
- **Orchestrator Pattern**: Central coordination
- **Pipeline Pattern**: Sequential processing stages
- **Observer Pattern**: Event-driven communication
- **Repository Pattern**: Data access abstraction

---

## Appendix A: Agent Communication Protocol

```python
@dataclass
class AgentMessage:
    """
    Standard message format for inter-agent communication
    """
    sender_id: str
    recipient_id: str
    message_type: MessageType
    payload: Dict[str, Any]
    timestamp: datetime
    correlation_id: str
    priority: Priority = Priority.NORMAL
    
class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"
    ERROR = "error"
    STATUS = "status"
```

---

## Appendix B: Sample Agent Interaction Flow

```
User Request: "Generate SWIFT-C article on Enhanced Physiological Tremor"

1. Orchestrator → Research Agent
   Message: RESEARCH_REQUEST
   Payload: {topic: "Enhanced Physiological Tremor", module: "SWIFT-C"}

2. Research Agent → PubMed API
   Searches: ["physiological tremor", "enhanced tremor", "postural tremor"]
   
3. Research Agent → Orchestrator
   Message: RESEARCH_COMPLETE
   Payload: {papers: [...], synthesis: {...}, evidence_levels: {...}}

4. Orchestrator → Content Writer Agent
   Message: GENERATE_CONTENT
   Payload: {research_results: {...}, template: "SWIFT-C"}

5. Content Writer → Gemini Pro 2.5
   Prompts: [Multiple section-specific prompts]

6. Content Writer → Orchestrator
   Message: CONTENT_GENERATED
   Payload: {article_draft: {...}}

7. Orchestrator → Image Selection Agent
   Message: SELECT_IMAGES
   Payload: {article_content: {...}, requirements: {...}}

8. Image Selection Agent → MediCat/ROCO
   Queries: [Concept-based searches]

9. Image Selection Agent → Orchestrator
   Message: IMAGES_SELECTED
   Payload: {images: [...], placements: [...]}

10. Orchestrator → QA Agent
    Message: VALIDATE_ARTICLE
    Payload: {complete_article: {...}}

11. QA Agent → Orchestrator
    Message: VALIDATION_COMPLETE
    Payload: {report: {...}, approved: true}

12. Orchestrator → User Interface
    Final Article Delivered
```

---

*This enhanced architecture document provides a comprehensive blueprint for transforming SWIFT into an intelligent, multi-agent system capable of autonomous medical knowledge research, synthesis, and presentation.*
