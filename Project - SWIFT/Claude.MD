# Claude.MD - SWIFT Platform Development with Claude

## 🚀 Building a Medical Knowledge Distillation System with AI Assistance

**Project**: SWIFT (Synthesized Wisdom in Field Technologies)  
**Purpose**: Transform verbose medical literature into actionable bullet-pointed insights  
**Approach**: Multi-agent AI system with image integration  
**Time to Build**: 2-4 weeks with Claude's assistance

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [What is SWIFT?](#what-is-swift)
3. [How Claude Helps You Build](#how-claude-helps-you-build)
4. [Project Architecture](#project-architecture)
5. [Development Phases](#development-phases)
6. [Using Claude Code in VSCode](#using-claude-code-in-vscode)
7. [Agent & Sub-Agent Design](#agent--sub-agent-design)
8. [Module Specifications](#module-specifications)
9. [Dataset Integration](#dataset-integration)
10. [Implementation Checklist](#implementation-checklist)
11. [Claude Prompts Library](#claude-prompts-library)
12. [Testing & Validation](#testing--validation)
13. [Deployment Guide](#deployment-guide)
14. [Resources & References](#resources--references)

---

## 🎯 Quick Start

### Step 1: Setup Your Environment
```bash
# Clone the reference repository
git clone https://github.com/HKUDS/AI-Researcher.git reference

# Create your project
mkdir swift-platform && cd swift-platform
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Claude Code extension in VSCode
# Extensions → Search "Claude Code" → Install
```

### Step 2: Ask Claude to Initialize
```
Claude, create a SWIFT medical platform project structure with:
- Multi-agent architecture (orchestrator, research, writer, image agents)
- Sub-agents for specialized tasks
- Three modules: SWIFT-C (clinical), SWIFT-R (radiology), SWIFT-G (guidelines)
- Gradio web interface
- Integration points for MediCat and ROCO datasets
Reference the AI-Researcher structure but adapt for medical use.
```

### Step 3: Start Building
Claude will generate your initial project structure. Then follow the phases below.

---

## 🏥 What is SWIFT?

SWIFT solves a critical healthcare problem: **Information Overload**

### The Problem
- 📚 **7,000+** new medical papers published daily
- ⏱️ **7 minutes** average patient encounter time
- 📖 **30 minutes** to read one research paper
- 🔄 Guidelines change faster than doctors can read them

### The Solution
SWIFT transforms this:
```
30-page research paper with complex methodology, 
extensive literature review, detailed statistics...
```

Into this:
```markdown
## Key Clinical Points
• Aspirin 81mg daily reduces cardiovascular events by 25% [Level A]
• Start in patients >50 years with 10-year risk >10% [Level A]
• Contraindicated with active bleeding [Level A]
• Monitor for GI side effects [Level B]
• Consider PPI co-therapy if high GI risk [Level B]
```

### Three Specialized Modules

#### 🩺 SWIFT-C (Clinical Practice)
- Bedside decision support
- Treatment protocols
- Diagnostic approaches
- Patient management

#### 🔬 SWIFT-R (Radiology)
- Imaging findings
- Measurement protocols
- Differential diagnoses
- Reporting templates

#### 📋 SWIFT-G (Guidelines)
- Protocol implementation
- Compliance frameworks
- Quality metrics
- Staff training

---

## 🤖 How Claude Helps You Build

### Claude as Your Development Partner

Claude assists in three ways:

1. **Code Generation**: Creates complete agents and sub-agents
2. **Architecture Design**: Helps structure the multi-agent system
3. **Problem Solving**: Debugs issues and optimizes performance

### Claude Code Integration

In VSCode with Claude Code extension:

```python
# Claude Code understands context and generates appropriate code
"Claude, create a PubMed research agent that:
- Searches multiple databases
- Filters by evidence level
- Extracts key findings
- Returns structured data"

# Claude generates complete implementation with error handling
```

### Interactive Development

```mermaid
graph LR
    A[You: Describe Need] --> B[Claude: Generate Code]
    B --> C[You: Test & Refine]
    C --> D[Claude: Optimize]
    D --> E[Working Feature]
```

---

## 🏗️ Project Architecture

### High-Level System Design

```
┌─────────────────────────────────────────────────────────┐
│                   SWIFT Platform                         │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   SWIFT-C    │  │   SWIFT-R    │  │   SWIFT-G    │ │
│  │  (Clinical)  │  │ (Radiology)  │  │ (Guidelines) │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
│         └──────────────────┼──────────────────┘        │
│                            ▼                            │
│                  ┌──────────────────┐                   │
│                  │   Orchestrator   │                   │
│                  │      Agent       │                   │
│                  └──────┬───────────┘                   │
│                         │                               │
│      ┌──────────────────┼──────────────────┐          │
│      ▼                  ▼                  ▼          │
│ ┌──────────┐     ┌──────────┐      ┌──────────┐      │
│ │ Research │     │  Writer  │      │  Image   │      │
│ │  Agent   │     │  Agent   │      │  Agent   │      │
│ └────┬─────┘     └────┬─────┘      └────┬─────┘      │
│      │                │                  │             │
│      ▼                ▼                  ▼             │
│  Sub-Agents      Sub-Agents         Sub-Agents        │
│  ┌────────┐      ┌────────┐        ┌────────┐        │
│  │PubMed  │      │Bullet  │        │MediCat │        │
│  │Searcher│      │Format  │        │Index   │        │
│  └────────┘      └────────┘        └────────┘        │
│  ┌────────┐      ┌────────┐        ┌────────┐        │
│  │Text    │      │Evidence│        │ROCO    │        │
│  │Extract │      │Grader  │        │Search  │        │
│  └────────┘      └────────┘        └────────┘        │
│                                                        │
└─────────────────────────────────────────────────────────┘
```

### Directory Structure

```
swift-platform/
├── agents/                 # Main AI agents
│   ├── orchestrator.py    # Central coordinator
│   ├── research_agent.py  # Literature research
│   ├── writer_agent.py    # Content generation
│   └── image_agent.py     # Image selection
│
├── sub_agents/            # Specialized helpers
│   ├── pubmed_searcher.py
│   ├── text_extractor.py
│   ├── bullet_formatter.py
│   ├── evidence_grader.py
│   ├── medical_validator.py
│   └── image_matcher.py
│
├── modules/               # SWIFT modules
│   ├── swift_c/
│   ├── swift_r/
│   └── swift_g/
│
├── datasets/              # Image datasets
│   ├── medicat/
│   └── roco/
│
├── web/                   # User interface
│   └── app.py
│
└── config/               # Configuration
    └── settings.json
```

---

## 📅 Development Phases

### Phase 1: Foundation (Days 1-3)
```python
# Ask Claude:
"Create the SWIFT project foundation with:
1. Basic agent structure
2. Configuration management
3. Logging system
4. Error handling framework"
```

**Deliverables:**
- ✅ Project structure
- ✅ Base agent classes
- ✅ Configuration system
- ✅ Development environment

### Phase 2: Research Agent (Days 4-7)
```python
# Ask Claude:
"Implement the medical research agent with:
1. PubMed integration
2. Paper analysis capabilities
3. Evidence grading system
4. Multi-source search strategies"
```

**Deliverables:**
- ✅ PubMed searcher sub-agent
- ✅ Text extraction sub-agent
- ✅ Evidence grader sub-agent
- ✅ Research orchestration

### Phase 3: Content Generation (Days 8-11)
```python
# Ask Claude:
"Build the content writer agent that:
1. Generates SWIFT-formatted bullet points
2. Maintains module-specific templates
3. Integrates Gemini Pro for AI generation
4. Enforces word limits and evidence levels"
```

**Deliverables:**
- ✅ Bullet formatter sub-agent
- ✅ Template system
- ✅ LLM integration
- ✅ Style enforcement

### Phase 4: Image Integration (Days 12-14)
```python
# Ask Claude:
"Create the image selection agent for:
1. MediCat dataset integration
2. ROCO dataset searching
3. Context-aware image matching
4. UMLS concept mapping"
```

**Deliverables:**
- ✅ Image indexing system
- ✅ Semantic search
- ✅ Image-text matching
- ✅ Placement optimization

### Phase 5: Web Interface (Days 15-17)
```python
# Ask Claude:
"Build a Gradio web interface with:
1. Module selection
2. Topic input
3. Real-time generation
4. Article display and download"
```

**Deliverables:**
- ✅ Gradio interface
- ✅ API endpoints
- ✅ Download functionality
- ✅ Progress indicators

### Phase 6: Testing & Refinement (Days 18-21)
```python
# Ask Claude:
"Create comprehensive tests for:
1. Agent communication
2. Medical accuracy
3. Performance benchmarks
4. End-to-end workflows"
```

---

## 💻 Using Claude Code in VSCode

### Setting Up Claude Code

1. **Install Extension**
   ```
   VSCode → Extensions → Search "Claude Code" → Install
   ```

2. **Configure Project**
   ```json
   // .claude-code/config.json
   {
     "project_name": "SWIFT Medical Platform",
     "agents": {
       "enabled": true,
       "max_agents": 5
     },
     "sub_agents": {
       "enabled": true,
       "max_depth": 3
     }
   }
   ```

3. **Initialize with Claude**
   ```
   Ctrl+Shift+P → "Claude Code: Initialize Project"
   ```

### Agent Development Pattern

```python
# Tell Claude Code to create an agent:
"Create a medical research agent with these capabilities:
- Async operation
- Error handling
- Logging
- Sub-agent coordination
- Result caching"

# Claude generates:
class MedicalResearchAgent:
    def __init__(self):
        self.setup_sub_agents()
        self.cache = {}
        self.logger = self.setup_logging()
    
    async def research(self, topic: str) -> ResearchResult:
        # Implementation with all requested features
        ...
```

### Sub-Agent Creation

```python
# Request specific sub-agent:
"Create a PubMed searcher sub-agent that:
- Handles rate limiting
- Searches by keywords and MeSH terms
- Returns structured paper data
- Implements retry logic"

# Claude creates complete sub-agent with all features
```

---

## 🔧 Agent & Sub-Agent Design

### Main Agents

#### 1. Orchestrator Agent
**Purpose**: Coordinates all other agents  
**Responsibilities**:
- Request routing
- Workflow management
- State tracking
- Error recovery

```python
class SwiftOrchestrator:
    """Central coordination agent"""
    
    async def process_request(self, request: SwiftRequest):
        # 1. Research phase
        research_results = await self.research_agent.find_papers(request.topic)
        
        # 2. Content generation
        article = await self.writer_agent.create_article(
            research_results, 
            request.module_type
        )
        
        # 3. Image enhancement
        if request.include_images:
            article = await self.image_agent.enhance(article)
        
        return article
```

#### 2. Research Agent
**Purpose**: Finds and analyzes medical literature  
**Sub-agents**:
- PubMedSearcher
- TextExtractor
- EvidenceGrader
- ConceptExtractor

#### 3. Writer Agent
**Purpose**: Generates SWIFT-formatted content  
**Sub-agents**:
- BulletFormatter
- TemplateManager
- StyleEnforcer
- ReferenceManager

#### 4. Image Agent
**Purpose**: Selects and integrates medical images  
**Sub-agents**:
- MediCatSearcher
- ROCOSearcher
- ImageMatcher
- CaptionGenerator

### Sub-Agent Communication

```python
# Message passing between sub-agents
class SubAgentMessage:
    def __init__(self, sender: str, recipient: str, data: Any):
        self.sender = sender
        self.recipient = recipient
        self.data = data
        self.timestamp = datetime.now()

# Event-driven coordination
class EventBus:
    async def publish(self, event: str, data: Any):
        for subscriber in self.subscribers[event]:
            await subscriber.handle(data)
```

---

## 📚 Module Specifications

### SWIFT-C (Clinical Practice)

**Sections**:
1. Quick Clinical Synopsis (50 words)
2. Key Clinical Points (5 bullets max)
3. Etiology & Risk Factors
4. Clinical Assessment
5. Diagnostic Approach
6. Management Strategy
7. Clinical Pearls
8. Patient Education

**Example Output**:
```markdown
## Key Clinical Points
• Enhanced tremor: 10-12 Hz, bilateral, symmetric [Level B]
• Triggered by stress, fatigue, caffeine, medications [Level B]
• Reversible with trigger removal in most cases [Level A]
• Propranolol 40-160mg effective for symptoms [Level A]
• Exclude hyperthyroidism and medication causes [Level A]
```

### SWIFT-R (Radiology)

**Sections**:
1. Quick Imaging Synopsis
2. Key Imaging Points
3. Imaging Characteristics
4. Measurement Protocol
5. Differential Diagnosis
6. Management Strategy
7. Reporting Essentials

**Example Output**:
```markdown
## Key Imaging Points
• Nodule <6mm: No follow-up if low risk [Level A]
• Solid 6-8mm: CT at 6-12 months [Level A]
• Part-solid >6mm: CT at 3-6 months [Level B]
• Spiculation increases malignancy risk 2-3x [Level B]
• Upper lobe location: 60% malignancy rate [Level B]
```

### SWIFT-G (Guidelines)

**Sections**:
1. Quick Guideline Synopsis
2. Key Implementation Points
3. Protocol Activation
4. Core Components
5. Quality Metrics
6. Compliance Framework
7. Staff Communication

**Example Output**:
```markdown
## Key Implementation Points
• Activate sepsis protocol if qSOFA ≥2 [Level A]
• Complete 1-hour bundle for resuscitation [Level A]
• Antibiotics within 60 minutes [Level A]
• 30 mL/kg crystalloid for hypotension [Level B]
• Source control within 6-12 hours [Level A]
```

---

## 🖼️ Dataset Integration

### MediCat Dataset
- **Size**: 217,000 medical images
- **Content**: Images, captions, references
- **Use**: General medical imagery

### ROCO Dataset
- **Size**: 116,000 radiology images
- **Content**: Multiple modalities, UMLS concepts
- **Use**: Radiology-specific images

### Integration Strategy

```python
# Ask Claude to implement:
"Create an image integration system that:
1. Indexes both MediCat and ROCO datasets
2. Performs semantic search using embeddings
3. Matches images to article sections
4. Generates appropriate captions"

# Claude will create the complete integration
```

---

## ✅ Implementation Checklist

### Week 1: Foundation
- [ ] Environment setup
- [ ] Project structure
- [ ] Base agent classes
- [ ] Configuration system
- [ ] Logging framework

### Week 2: Core Agents
- [ ] Research agent
- [ ] Writer agent
- [ ] Image agent
- [ ] Sub-agent creation
- [ ] Agent communication

### Week 3: Modules & Integration
- [ ] SWIFT-C implementation
- [ ] SWIFT-R implementation
- [ ] SWIFT-G implementation
- [ ] Dataset integration
- [ ] Image processing

### Week 4: Interface & Testing
- [ ] Gradio interface
- [ ] API endpoints
- [ ] Unit tests
- [ ] Integration tests
- [ ] Documentation

---

## 💬 Claude Prompts Library

### Project Setup
```
"Create a multi-agent medical knowledge platform with:
- Orchestrator pattern for coordination
- Specialized agents for research, writing, and images
- Sub-agents for specific tasks
- Based on AI-Researcher architecture"
```

### Agent Creation
```
"Build a [agent_name] agent that:
- Uses async/await for operations
- Implements error handling and retries
- Logs all operations
- Coordinates with sub-agents
- Caches results for efficiency"
```

### Sub-Agent Implementation
```
"Create a [sub_agent_name] sub-agent for:
- [Specific functionality]
- Rate limiting if needed
- Structured data output
- Error recovery
- Progress reporting"
```

### Testing
```
"Generate comprehensive tests for [component]:
- Unit tests with mocking
- Integration tests
- Edge cases
- Performance benchmarks
- Medical accuracy validation"
```

### Optimization
```
"Optimize [component] for:
- Speed (parallel processing)
- Memory usage
- API rate limits
- Caching strategy
- Error resilience"
```

---

## 🧪 Testing & Validation

### Test Categories

1. **Unit Tests**
   ```python
   # Test individual agents
   async def test_research_agent():
       agent = ResearchAgent()
       results = await agent.find_papers("pneumonia")
       assert len(results) > 0
       assert all(r.evidence_level in ['A','B','C'] for r in results)
   ```

2. **Integration Tests**
   ```python
   # Test agent coordination
   async def test_full_pipeline():
       request = SwiftRequest("diabetes", "SWIFT-C")
       article = await orchestrator.process(request)
       assert "Key Clinical Points" in article
   ```

3. **Medical Validation**
   ```python
   # Verify medical accuracy
   def test_medical_accuracy():
       article = generate_article("hypertension")
       validator = MedicalValidator()
       assert validator.check_drug_doses(article)
       assert validator.check_guidelines(article)
   ```

---

## 🚀 Deployment Guide

### Local Development
```bash
# Run locally
python main.py
# Access at http://localhost:7860
```

### Docker Deployment
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

### Cloud Deployment
```yaml
# docker-compose.yml
version: '3.8'
services:
  swift:
    build: .
    ports:
      - "80:7860"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - PUBMED_KEY=${PUBMED_KEY}
```

---

## 📚 Resources & References

### Core References
- **AI-Researcher**: https://github.com/HKUDS/AI-Researcher
- **MediCat**: https://github.com/allenai/medicat
- **ROCO**: https://github.com/razorx89/roco-dataset
- **Claude Code**: https://docs.anthropic.com/claude-code
- **Sub-Agents**: https://docs.anthropic.com/claude-code/sub-agents

### Medical Resources
- **PubMed API**: https://www.ncbi.nlm.nih.gov/home/develop/api/
- **UMLS**: https://www.nlm.nih.gov/research/umls/
- **MeSH**: https://www.nlm.nih.gov/mesh/

### Development Tools
- **Gradio**: https://www.gradio.app/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Gemini API**: https://ai.google.dev/

---

## 🎯 Final Tips

### Best Practices with Claude

1. **Be Specific**: Give Claude detailed requirements
2. **Iterate**: Start simple, then add complexity
3. **Test Often**: Validate each component before moving on
4. **Use Examples**: Show Claude what you want
5. **Ask for Help**: Claude can debug and optimize

### Common Pitfalls to Avoid

1. **Over-engineering**: Start simple, enhance later
2. **Ignoring rate limits**: Always implement throttling
3. **Poor error handling**: Expect and handle failures
4. **No caching**: Cache expensive operations
5. **Missing tests**: Test as you build

### Success Metrics

- ✅ Generates accurate medical content
- ✅ Processes papers in <60 seconds
- ✅ Includes relevant images
- ✅ Maintains evidence levels
- ✅ User-friendly interface

---

## 🤝 Getting Help

### From Claude
- "Why isn't this working?"
- "How can I optimize this?"
- "Create a solution for [problem]"
- "Explain this error"
- "Suggest improvements"

### From Community
- GitHub Issues
- Stack Overflow (#swift-medical)
- Discord Community
- Medical AI Forums

---

*Build with confidence. Claude is your AI pair programmer for creating SWIFT.*

**Version**: 1.0  
**Last Updated**: January 2025  
**Maintained by**: SWIFT Development Team with Claude
