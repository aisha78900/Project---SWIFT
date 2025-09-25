# SWIFT Platform Architecture Document

**Version**: 1.0  
**Date**: September 2025  
**Status**: Draft

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [Architecture Overview](#architecture-overview)
3. [Component Architecture](#component-architecture)
4. [Deployment Architecture](#deployment-architecture)
5. [Data Architecture](#data-architecture)
6. [Integration Architecture](#integration-architecture)
7. [Security Architecture](#security-architecture)
8. [Architecture Decisions](#architecture-decisions)

---

## Executive Summary

This document describes the technical architecture of the SWIFT platform, a multi-agent AI system for medical knowledge distillation. The architecture leverages microservices, containerization, and cloud-native technologies to deliver scalable, reliable, and maintainable medical content generation.

### Key Architectural Principles
- **Modularity**: Loosely coupled microservices
- **Scalability**: Horizontal scaling capabilities
- **Resilience**: Fault-tolerant design
- **Security**: Defense-in-depth approach
- **Maintainability**: Clear separation of concerns

---

## Architecture Overview

### High-Level System Architecture

```plantuml
@startuml
!define RECTANGLE class

skinparam componentStyle rectangle

package "Client Layer" {
  [Web Browser] as browser
  [Mobile App] as mobile
  [API Client] as api_client
}

package "API Gateway" {
  [Kong/Nginx] as gateway
  [Rate Limiter] as rate_limit
  [Auth Service] as auth
}

package "Application Layer" {
  [Agent Orchestrator] as orchestrator
  [Research Agent] as research
  [Content Writer Agent] as writer
  [Image Selection Agent] as image
  [QA Agent] as qa
}

package "Service Layer" {
  [PubMed Service] as pubmed
  [Gemini Service] as gemini
  [UMLS Service] as umls
  [Image Processing] as img_proc
}

package "Data Layer" {
  database "PostgreSQL" as postgres
  database "Redis Cache" as redis
  database "Vector DB" as vector
  storage "Object Storage" as s3
}

package "External Services" {
  [PubMed API] as pubmed_api
  [Gemini Pro API] as gemini_api
  [UMLS API] as umls_api
}

browser --> gateway
mobile --> gateway
api_client --> gateway

gateway --> orchestrator
orchestrator --> research
orchestrator --> writer
orchestrator --> image
orchestrator --> qa

research --> pubmed
writer --> gemini
image --> img_proc
qa --> umls

pubmed --> pubmed_api
gemini --> gemini_api
umls --> umls_api

research --> postgres
writer --> postgres
image --> vector
img_proc --> s3

orchestrator --> redis
@enduml
```

---

## Component Architecture

### Core Components

#### 1. Agent Orchestrator
```plantuml
@startuml
class AgentOrchestrator {
  - request_queue: Queue
  - agent_pool: Dict[str, Agent]
  - workflow_engine: WorkflowEngine
  + process_request(request: SWIFTRequest)
  + coordinate_agents(workflow: Workflow)
  + monitor_progress(job_id: str)
  + handle_failures(error: Exception)
}

class WorkflowEngine {
  - workflows: Dict[str, WorkflowDefinition]
  - state_manager: StateManager
  + execute_workflow(workflow_id: str)
  + track_state(job_id: str)
  + rollback(job_id: str)
}

class StateManager {
  - redis_client: Redis
  + save_state(job_id: str, state: Dict)
  + get_state(job_id: str)
  + cleanup(job_id: str)
}

AgentOrchestrator --> WorkflowEngine
WorkflowEngine --> StateManager
@enduml
```

#### 2. Research Agent
```plantuml
@startuml
class ResearchAgent {
  - pubmed_client: PubMedClient
  - paper_analyzer: PaperAnalyzer
  - evidence_grader: EvidenceGrader
  + conduct_research(topic: str, module: str)
  + analyze_papers(papers: List[Paper])
  + synthesize_evidence(findings: List[Finding])
  + grade_evidence(evidence: Evidence)
}

class PubMedClient {
  - api_key: str
  - rate_limiter: RateLimiter
  + search(query: str, filters: Dict)
  + fetch_abstract(pmid: str)
  + fetch_full_text(pmid: str)
  + batch_fetch(pmids: List[str])
}

class PaperAnalyzer {
  - nlp_pipeline: Pipeline
  - concept_extractor: ConceptExtractor
  + extract_methodology(text: str)
  + extract_results(text: str)
  + extract_conclusions(text: str)
  + map_concepts(text: str)
}

ResearchAgent --> PubMedClient
ResearchAgent --> PaperAnalyzer
@enduml
```

#### 3. Content Writer Agent
```plantuml
@startuml
class ContentWriterAgent {
  - template_manager: TemplateManager
  - llm_client: GeminiClient
  - style_enforcer: StyleEnforcer
  + generate_article(research: ResearchResults)
  + apply_template(content: str, template: Template)
  + enforce_style(article: Article)
  + validate_output(article: Article)
}

class TemplateManager {
  - templates: Dict[str, Template]
  + load_template(module: str)
  + customize_template(template: Template, params: Dict)
  + validate_structure(content: str, template: Template)
}

class StyleEnforcer {
  - rules: List[StyleRule]
  - word_counter: WordCounter
  + enforce_bullet_points(text: str)
  + check_word_limits(text: str)
  + format_evidence_levels(text: str)
}

ContentWriterAgent --> TemplateManager
ContentWriterAgent --> StyleEnforcer
@enduml
```

#### 4. Image Selection Agent
```plantuml
@startuml
class ImageSelectionAgent {
  - medicat_index: MediCatIndex
  - roco_index: ROCOIndex
  - concept_matcher: ConceptMatcher
  + select_images(article: Article)
  + search_medicat(concepts: List[str])
  + search_roco(concepts: List[str])
  + rank_relevance(images: List[Image])
}

class MediCatIndex {
  - vector_db: VectorDatabase
  - metadata_store: MetadataStore
  + index_images(images: List[Image])
  + search(query: str, k: int)
  + get_metadata(image_id: str)
}

class ConceptMatcher {
  - umls_client: UMLSClient
  - similarity_model: SentenceTransformer
  + extract_concepts(text: str)
  + map_to_umls(concepts: List[str])
  + calculate_similarity(concept1: str, concept2: str)
}

ImageSelectionAgent --> MediCatIndex
ImageSelectionAgent --> ConceptMatcher
@enduml
```

---

## Deployment Architecture

### Container Architecture

```plantuml
@startuml
node "Kubernetes Cluster" {
  
  node "Ingress" {
    [Nginx Ingress Controller]
  }
  
  node "Application Namespace" {
    node "Orchestrator Pod" {
      [Orchestrator Container]
      [Sidecar: Logging]
    }
    
    node "Agent Pods" {
      [Research Agent] 
      [Content Writer Agent]
      [Image Agent]
      [QA Agent]
    }
    
    node "Service Pods" {
      [PubMed Service]
      [Gemini Service]
      [Image Service]
    }
  }
  
  node "Data Namespace" {
    node "Database Pods" {
      [PostgreSQL Primary]
      [PostgreSQL Replica]
    }
    
    node "Cache Pods" {
      [Redis Master]
      [Redis Slave]
    }
    
    node "Vector DB Pods" {
      [ChromaDB]
    }
  }
  
  node "Monitoring Namespace" {
    [Prometheus]
    [Grafana]
    [ELK Stack]
  }
}

node "Object Storage" {
  [S3/GCS Bucket]
}

node "External Services" {
  [PubMed API]
  [Gemini API]
  [UMLS API]
}
@enduml
```

### CI/CD Pipeline

```plantuml
@startuml
|Developer|
start
:Push Code to Git;

|CI/CD Pipeline|
:Trigger GitHub Actions;
:Run Linting & Formatting;
:Run Unit Tests;
:Run Integration Tests;
:Build Docker Images;
:Push to Registry;

if (Branch == main?) then (yes)
  :Deploy to Staging;
  :Run E2E Tests;
  :Run Performance Tests;
  
  if (Tests Pass?) then (yes)
    |Approver|
    :Manual Approval;
    
    |CI/CD Pipeline|
    :Deploy to Production;
    :Run Smoke Tests;
    :Monitor Metrics;
  else (no)
    :Rollback;
    :Alert Team;
  endif
else (no)
  :Deploy to Dev;
endif

|Developer|
stop
@enduml
```

---

## Data Architecture

### Database Schema

```plantuml
@startuml
entity "users" {
  * user_id : UUID
  --
  email : VARCHAR
  name : VARCHAR
  role : ENUM
  created_at : TIMESTAMP
  updated_at : TIMESTAMP
}

entity "articles" {
  * article_id : UUID
  --
  title : VARCHAR
  module_type : ENUM
  content : JSONB
  metadata : JSONB
  created_by : UUID
  created_at : TIMESTAMP
  updated_at : TIMESTAMP
}

entity "research_jobs" {
  * job_id : UUID
  --
  topic : VARCHAR
  module_type : ENUM
  status : ENUM
  research_data : JSONB
  created_by : UUID
  created_at : TIMESTAMP
  completed_at : TIMESTAMP
}

entity "images" {
  * image_id : UUID
  --
  source : ENUM
  url : VARCHAR
  metadata : JSONB
  concepts : JSONB
  embeddings : VECTOR
}

entity "article_images" {
  * article_id : UUID
  * image_id : UUID
  --
  relevance_score : FLOAT
  position : INTEGER
}

users ||--o{ articles : creates
users ||--o{ research_jobs : initiates
articles ||--o{ article_images : contains
images ||--o{ article_images : used_in
research_jobs ||--|| articles : produces
@enduml
```

### Data Flow

```plantuml
@startuml
actor User
participant "Web UI" as UI
participant "API Gateway" as Gateway
participant "Orchestrator" as Orch
participant "Research Agent" as Research
participant "Content Writer" as Writer
participant "Image Agent" as Image
database "PostgreSQL" as DB
database "Vector DB" as VectorDB
database "Redis" as Cache

User -> UI: Request article
UI -> Gateway: POST /articles/generate
Gateway -> Orch: Forward request

Orch -> DB: Create job record
Orch -> Research: Start research

Research -> Research: Search PubMed
Research -> DB: Store research data
Research -> Orch: Research complete

Orch -> Writer: Generate content
Writer -> Writer: Apply template
Writer -> DB: Store draft
Writer -> Orch: Content complete

Orch -> Image: Select images
Image -> VectorDB: Search images
Image -> DB: Store selections
Image -> Orch: Images complete

Orch -> Cache: Cache article
Orch -> DB: Update job status
Orch -> Gateway: Return article
Gateway -> UI: Display article
UI -> User: Show result
@enduml
```

---

## Integration Architecture

### External Service Integration

```plantuml
@startuml
package "SWIFT Platform" {
  [Integration Layer] as integration
  
  package "Adapters" {
    [PubMed Adapter] as pubmed_adapter
    [Gemini Adapter] as gemini_adapter
    [UMLS Adapter] as umls_adapter
  }
  
  package "Circuit Breakers" {
    [PubMed CB] as pubmed_cb
    [Gemini CB] as gemini_cb
    [UMLS CB] as umls_cb
  }
}

cloud "External APIs" {
  [PubMed API] as pubmed_api
  [Gemini Pro API] as gemini_api
  [UMLS API] as umls_api
}

integration --> pubmed_adapter
integration --> gemini_adapter
integration --> umls_adapter

pubmed_adapter --> pubmed_cb
gemini_adapter --> gemini_cb
umls_adapter --> umls_cb

pubmed_cb ..> pubmed_api : HTTP/REST
gemini_cb ..> gemini_api : HTTP/REST
umls_cb ..> umls_api : HTTP/REST
@enduml
```

### Message Queue Architecture

```plantuml
@startuml
queue "Job Queue" as job_queue
queue "Research Queue" as research_queue
queue "Content Queue" as content_queue
queue "Image Queue" as image_queue
queue "Result Queue" as result_queue

[Orchestrator] --> job_queue : publish
job_queue --> [Orchestrator] : consume

[Orchestrator] --> research_queue : publish
research_queue --> [Research Agent] : consume
[Research Agent] --> result_queue : publish

[Orchestrator] --> content_queue : publish
content_queue --> [Content Writer] : consume
[Content Writer] --> result_queue : publish

[Orchestrator] --> image_queue : publish
image_queue --> [Image Agent] : consume
[Image Agent] --> result_queue : publish

result_queue --> [Orchestrator] : consume
@enduml
```

---

## Security Architecture

### Security Layers

```plantuml
@startuml
package "Security Layers" {
  
  package "Network Security" {
    [WAF] as waf
    [DDoS Protection] as ddos
    [TLS/SSL] as tls
  }
  
  package "Application Security" {
    [Authentication] as auth
    [Authorization] as authz
    [Input Validation] as validation
    [Rate Limiting] as rate
  }
  
  package "Data Security" {
    [Encryption at Rest] as encrypt_rest
    [Encryption in Transit] as encrypt_transit
    [Data Masking] as masking
    [Audit Logging] as audit
  }
  
  package "Infrastructure Security" {
    [Network Policies] as netpol
    [Pod Security] as podsec
    [Secret Management] as secrets
    [RBAC] as rbac
  }
}

note right of waf : CloudFlare/AWS WAF
note right of auth : OAuth 2.0 / JWT
note right of encrypt_rest : AES-256
note right of secrets : HashiCorp Vault
@enduml
```

### Authentication & Authorization Flow

```plantuml
@startuml
actor User
participant "Client" as Client
participant "API Gateway" as Gateway
participant "Auth Service" as Auth
participant "Token Store" as TokenStore
participant "Application" as App

User -> Client: Login request
Client -> Gateway: POST /auth/login
Gateway -> Auth: Validate credentials

Auth -> Auth: Verify user
Auth -> TokenStore: Generate tokens
Auth -> Gateway: Return tokens
Gateway -> Client: JWT + Refresh token

Client -> Gateway: API request + JWT
Gateway -> Auth: Validate JWT
Auth -> Gateway: Token valid
Gateway -> App: Forward request
App -> Gateway: Response
Gateway -> Client: Response
Client -> User: Display result
@enduml
```

---

## Architecture Decisions

### ADR-001: Microservices Architecture
**Status**: Accepted  
**Context**: Need for scalable, maintainable system  
**Decision**: Adopt microservices architecture  
**Consequences**: 
- ✅ Independent scaling
- ✅ Technology flexibility
- ❌ Increased complexity
- ❌ Network overhead

### ADR-002: Kubernetes for Orchestration
**Status**: Accepted  
**Context**: Need for container orchestration  
**Decision**: Use Kubernetes  
**Consequences**:
- ✅ Auto-scaling
- ✅ Self-healing
- ✅ Industry standard
- ❌ Learning curve

### ADR-003: PostgreSQL for Primary Database
**Status**: Accepted  
**Context**: Need for reliable, ACID-compliant database  
**Decision**: Use PostgreSQL  
**Consequences**:
- ✅ JSONB support
- ✅ Full-text search
- ✅ Proven reliability
- ❌ Vertical scaling limitations

### ADR-004: Redis for Caching
**Status**: Accepted  
**Context**: Need for high-performance caching  
**Decision**: Use Redis  
**Consequences**:
- ✅ Sub-millisecond latency
- ✅ Pub/sub support
- ✅ Data structures
- ❌ Memory constraints

### ADR-005: Vector Database for Image Search
**Status**: Accepted  
**Context**: Need for similarity search  
**Decision**: Use ChromaDB/Pinecone  
**Consequences**:
- ✅ Semantic search
- ✅ Fast retrieval
- ✅ Scalable
- ❌ Additional infrastructure

### ADR-006: Event-Driven Architecture
**Status**: Accepted  
**Context**: Need for asynchronous processing  
**Decision**: Use message queues (RabbitMQ/Kafka)  
**Consequences**:
- ✅ Decoupling
- ✅ Scalability
- ✅ Resilience
- ❌ Eventual consistency

---

## Performance Considerations

### Caching Strategy
- **L1 Cache**: Application-level (in-memory)
- **L2 Cache**: Redis (distributed)
- **L3 Cache**: CDN (static assets)

### Scaling Strategy
- **Horizontal Scaling**: Agent pods (2-10 replicas)
- **Vertical Scaling**: Database (up to 64GB RAM)
- **Auto-scaling**: Based on CPU/memory metrics

### Optimization Points
1. Database query optimization
2. Image pre-processing and caching
3. LLM response caching
4. Connection pooling
5. Batch processing for PubMed

---

## Monitoring & Observability

### Metrics Collection
```yaml
metrics:
  - request_rate
  - error_rate
  - latency_p50, p95, p99
  - cpu_usage
  - memory_usage
  - disk_io
  - network_io
  - cache_hit_ratio
  - database_connections
  - queue_depth
```

### Logging Strategy
```yaml
logging:
  levels:
    - ERROR: System errors, failures
    - WARN: Performance issues, deprecations
    - INFO: Business events, transactions
    - DEBUG: Detailed execution flow
  
  retention:
    - Hot: 7 days (Elasticsearch)
    - Warm: 30 days (S3)
    - Cold: 1 year (Glacier)
```

### Alerting Rules
```yaml
alerts:
  - name: HighErrorRate
    condition: error_rate > 1%
    severity: critical
    
  - name: HighLatency
    condition: p95_latency > 5s
    severity: warning
    
  - name: LowCacheHitRatio
    condition: cache_hit_ratio < 80%
    severity: info
```

---

## Disaster Recovery

### Backup Strategy
- **Database**: Daily snapshots, point-in-time recovery
- **Object Storage**: Cross-region replication
- **Configuration**: Git-based versioning

### RTO/RPO Targets
- **RTO (Recovery Time Objective)**: 4 hours
- **RPO (Recovery Point Objective)**: 1 hour

### Failover Procedures
1. Automatic failover for stateless services
2. Manual failover for database (promote replica)
3. DNS-based traffic switching
4. Health check validation

---

*This architecture document will be updated as design decisions evolve and new requirements emerge.*
