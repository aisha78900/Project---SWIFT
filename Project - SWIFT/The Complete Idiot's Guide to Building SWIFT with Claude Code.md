# 🚀 The Complete Idiot's Guide to Building SWIFT with Claude Code

## A Step-by-Step Guide to Creating a Medical Knowledge Platform Using AI Agents

**Version**: 1.0  
**Last Updated**: January 2025  
**Difficulty**: Beginner-Friendly  
**Time Required**: 2-4 weeks

---

## 📚 Table of Contents

1. [What You're Building](#what-youre-building)
2. [Before You Start](#before-you-start)
3. [Setting Up Claude Code](#setting-up-claude-code)
4. [Phase 1: Project Foundation](#phase-1-project-foundation)
5. [Phase 2: Creating Your First Agent](#phase-2-creating-your-first-agent)
6. [Phase 3: Building Sub-Agents](#phase-3-building-sub-agents)
7. [Phase 4: Connecting Everything](#phase-4-connecting-everything)
8. [Phase 5: Adding the Magic](#phase-5-adding-the-magic)
9. [Common Problems & Solutions](#common-problems--solutions)
10. [The Complete Code Structure](#the-complete-code-structure)

---

## 🎯 What You're Building

**SWIFT** transforms medical papers into bullet points doctors can actually use. Think of it as:
- 📚 **Input**: 30-page medical research paper
- ✨ **Magic**: Your AI agents process it
- 📝 **Output**: 5 bullet points a doctor can read in 30 seconds

### The Three Modules You'll Build:
1. **SWIFT-C**: Clinical practice (bedside medicine)
2. **SWIFT-R**: Radiology (X-rays, CT scans)
3. **SWIFT-G**: Guidelines (protocols and procedures)

---

## 🔧 Before You Start

### What You Need (The Shopping List)

```bash
# 1. Software Requirements
- VSCode installed
- Claude Code extension for VSCode
- Python 3.9 or higher
- Git installed
- 16GB RAM minimum

# 2. Accounts You'll Need
- GitHub account
- Google account (for Gemini API)
- PubMed account (free)
- OpenAI/Anthropic API keys (optional)

# 3. Datasets to Download
- MediCat dataset (medical images)
- ROCO dataset (radiology images)
```

### Setting Up Your Workspace

```bash
# Create a folder for your project
mkdir swift-platform
cd swift-platform

# Initialize git
git init

# Create Python virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install basic packages
pip install gradio fastapi uvicorn pandas numpy
```

---

## 🤖 Setting Up Claude Code

### Step 1: Install Claude Code Extension

1. Open VSCode
2. Go to Extensions (Ctrl+Shift+X)
3. Search for "Claude Code"
4. Click Install
5. Restart VSCode

### Step 2: Configure Claude Code

Create `.claude-code/config.json` in your project root:

```json
{
  "project_name": "SWIFT Medical Platform",
  "agents": {
    "enabled": true,
    "max_agents": 5,
    "default_model": "claude-3-opus"
  },
  "sub_agents": {
    "enabled": true,
    "max_depth": 3
  },
  "memory": {
    "enabled": true,
    "type": "persistent"
  }
}
```

### Step 3: Your First Claude Code Command

Open the command palette (Ctrl+Shift+P) and type:
```
Claude Code: Initialize Project
```

This creates the basic structure automatically!

---

## 🏗️ Phase 1: Project Foundation

### The Master Plan (Project Structure)

Here's what Claude Code will help you build:

```
swift-platform/
│
├── 🧠 agents/                    # Your AI workers
│   ├── orchestrator.py           # The boss agent
│   ├── research_agent.py         # Finds medical papers
│   ├── writer_agent.py           # Writes bullet points
│   └── image_agent.py            # Selects images
│
├── 🔧 sub_agents/                # Specialized helpers
│   ├── pubmed_searcher.py        # Searches PubMed
│   ├── text_extractor.py         # Extracts key info
│   ├── bullet_formatter.py       # Makes bullet points
│   └── evidence_grader.py        # Grades evidence A/B/C
│
├── 📚 modules/                   # The three SWIFT types
│   ├── swift_c/                  # Clinical
│   ├── swift_r/                  # Radiology
│   └── swift_g/                  # Guidelines
│
├── 🖼️ datasets/                  # Medical images
│   ├── medicat/
│   └── roco/
│
└── 🌐 web/                       # User interface
    └── app.py                    # Gradio web app
```

### Creating the Foundation with Claude Code

```python
# Tell Claude Code to create your project structure
# Type this in the Claude Code chat:

"Create the SWIFT medical platform project structure with:
1. An orchestrator agent that manages everything
2. Three sub-agents for research, writing, and images
3. Modules for SWIFT-C, SWIFT-R, and SWIFT-G
4. A simple Gradio web interface
Reference the AI-Researcher structure from GitHub"
```

Claude Code will generate:

```python
# agents/orchestrator.py - The Boss Agent
import asyncio
from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class SwiftRequest:
    """What the user wants"""
    topic: str                    # e.g., "pneumonia"
    module_type: str              # "SWIFT-C", "SWIFT-R", or "SWIFT-G"
    include_images: bool = True   # Add medical images?

class SwiftOrchestrator:
    """The boss that manages all other agents"""
    
    def __init__(self):
        print("🚀 SWIFT Orchestrator starting up...")
        self.setup_agents()
    
    def setup_agents(self):
        """Hire your worker agents"""
        from agents.research_agent import ResearchAgent
        from agents.writer_agent import WriterAgent
        from agents.image_agent import ImageAgent
        
        self.researcher = ResearchAgent()
        self.writer = WriterAgent()
        self.imager = ImageAgent()
        
    async def create_article(self, request: SwiftRequest):
        """The main workflow"""
        print(f"📝 Creating {request.module_type} article about {request.topic}")
        
        # Step 1: Research
        papers = await self.researcher.find_papers(request.topic)
        
        # Step 2: Write
        article = await self.writer.create_bullets(papers, request.module_type)
        
        # Step 3: Add images
        if request.include_images:
            article = await self.imager.add_images(article, request.topic)
        
        return article
```

---

## 👷 Phase 2: Creating Your First Agent

### The Research Agent (Your Literature Hunter)

Tell Claude Code:
```
"Create a research agent that:
1. Searches PubMed for medical papers
2. Uses sub-agents for different search strategies
3. Filters papers by relevance
4. Extracts key findings"
```

Claude Code generates:

```python
# agents/research_agent.py
import asyncio
from typing import List, Dict
from sub_agents.pubmed_searcher import PubMedSearcher
from sub_agents.text_extractor import TextExtractor

class ResearchAgent:
    """I find and analyze medical papers"""
    
    def __init__(self):
        # My helper sub-agents
        self.searcher = PubMedSearcher()
        self.extractor = TextExtractor()
        
    async def find_papers(self, topic: str) -> List[Dict]:
        """Main research workflow"""
        
        # Step 1: Search multiple ways (using sub-agents)
        search_results = await asyncio.gather(
            self.searcher.keyword_search(topic),
            self.searcher.mesh_search(topic),
            self.searcher.similar_papers_search(topic)
        )
        
        # Step 2: Combine and deduplicate
        all_papers = self.combine_results(search_results)
        
        # Step 3: Extract key info from each paper
        analyzed_papers = []
        for paper in all_papers[:10]:  # Top 10 papers
            analysis = await self.extractor.extract_key_points(paper)
            analyzed_papers.append(analysis)
            
        return analyzed_papers
    
    def combine_results(self, search_results: List[List]) -> List[Dict]:
        """Merge results from different searches"""
        seen = set()
        unique_papers = []
        
        for result_list in search_results:
            for paper in result_list:
                if paper['id'] not in seen:
                    seen.add(paper['id'])
                    unique_papers.append(paper)
                    
        return unique_papers
```

---

## 🔨 Phase 3: Building Sub-Agents

### Sub-Agent 1: PubMed Searcher

Tell Claude Code:
```
"Create a PubMed searcher sub-agent that:
1. Searches by keywords
2. Searches by MeSH terms
3. Finds similar papers
4. Returns structured results"
```

```python
# sub_agents/pubmed_searcher.py
from typing import List, Dict
import asyncio
from Bio import Entrez  # BioPython for PubMed

class PubMedSearcher:
    """I search PubMed in different ways"""
    
    def __init__(self):
        Entrez.email = "your-email@example.com"  # Required by PubMed
        
    async def keyword_search(self, topic: str) -> List[Dict]:
        """Simple keyword search"""
        print(f"🔍 Searching PubMed for: {topic}")
        
        # Build search query
        query = f"{topic} AND (clinical OR treatment OR diagnosis)"
        
        # Search PubMed
        handle = Entrez.esearch(db="pubmed", term=query, retmax=20)
        record = Entrez.read(handle)
        handle.close()
        
        # Get paper details
        papers = []
        if record["IdList"]:
            papers = await self.fetch_paper_details(record["IdList"])
            
        return papers
    
    async def mesh_search(self, topic: str) -> List[Dict]:
        """Search using medical terminology (MeSH)"""
        # Convert topic to MeSH terms
        mesh_terms = self.get_mesh_terms(topic)
        
        # Search with MeSH
        query = " OR ".join([f"{term}[MeSH]" for term in mesh_terms])
        # ... similar to keyword_search
        
    async def fetch_paper_details(self, paper_ids: List[str]) -> List[Dict]:
        """Get the actual paper information"""
        papers = []
        
        for paper_id in paper_ids:
            # Fetch abstract and details
            handle = Entrez.efetch(
                db="pubmed", 
                id=paper_id, 
                rettype="abstract", 
                retmode="xml"
            )
            # Parse and structure the data
            paper_data = self.parse_paper(handle)
            papers.append(paper_data)
            
        return papers
```

### Sub-Agent 2: Bullet Point Formatter

```python
# sub_agents/bullet_formatter.py
class BulletFormatter:
    """I turn text into perfect bullet points"""
    
    def format_for_swift(self, text: str, module_type: str) -> str:
        """Create SWIFT-compliant bullets"""
        
        rules = {
            "SWIFT-C": {
                "max_bullets": 5,
                "max_words": 20,
                "include_evidence": True,
                "format": "• {point} [Level {evidence}]"
            },
            "SWIFT-R": {
                "max_bullets": 5,
                "max_words": 25,
                "include_measurements": True,
                "format": "• {finding}: {description} [{measurement}]"
            },
            "SWIFT-G": {
                "max_bullets": 5,
                "max_words": 20,
                "include_timing": True,
                "format": "• {action} within {time} [Level {evidence}]"
            }
        }
        
        # Apply formatting rules
        module_rules = rules[module_type]
        bullets = self.extract_bullets(text, module_rules)
        
        return "\n".join(bullets[:module_rules["max_bullets"]])
```

---

## 🔌 Phase 4: Connecting Everything

### The Writer Agent (Brings It All Together)

```python
# agents/writer_agent.py
from sub_agents.bullet_formatter import BulletFormatter
from sub_agents.evidence_grader import EvidenceGrader
import google.generativeai as genai  # For Gemini Pro

class WriterAgent:
    """I write the actual SWIFT articles"""
    
    def __init__(self):
        self.formatter = BulletFormatter()
        self.grader = EvidenceGrader()
        
        # Setup Gemini for AI writing
        genai.configure(api_key="your-gemini-api-key")
        self.model = genai.GenerativeModel('gemini-pro')
        
    async def create_bullets(self, papers: List[Dict], module_type: str) -> Dict:
        """Turn research into bullet points"""
        
        # Step 1: Grade evidence level of each paper
        graded_papers = []
        for paper in papers:
            grade = self.grader.grade_evidence(paper)
            paper['evidence_level'] = grade
            graded_papers.append(paper)
            
        # Step 2: Generate content for each section
        sections = self.get_module_sections(module_type)
        article = {}
        
        for section in sections:
            # Create prompt for Gemini
            prompt = self.create_section_prompt(
                section, 
                graded_papers, 
                module_type
            )
            
            # Generate content
            response = self.model.generate_content(prompt)
            
            # Format as bullets
            bullets = self.formatter.format_for_swift(
                response.text, 
                module_type
            )
            
            article[section] = bullets
            
        return article
    
    def create_section_prompt(self, section: str, papers: List, module: str) -> str:
        """Create the perfect prompt for each section"""
        
        if module == "SWIFT-C" and section == "Key Clinical Points":
            return f"""
            Based on these research papers:
            {self.summarize_papers(papers)}
            
            Create exactly 5 clinical bullet points that:
            1. Are actionable for bedside care
            2. Include evidence level [A/B/C]
            3. Are under 20 words each
            4. Focus on diagnosis and treatment
            
            Format: • Point [Level X]
            """
```

### The Image Agent (Visual Enhancement)

```python
# agents/image_agent.py
from typing import Dict, List
import json

class ImageAgent:
    """I find and add relevant medical images"""
    
    def __init__(self):
        self.load_image_databases()
        
    def load_image_databases(self):
        """Load MediCat and ROCO image indexes"""
        with open('datasets/medicat/index.json') as f:
            self.medicat = json.load(f)
        with open('datasets/roco/index.json') as f:
            self.roco = json.load(f)
            
    async def add_images(self, article: Dict, topic: str) -> Dict:
        """Add relevant images to the article"""
        
        # Find relevant images
        images = self.search_images(topic)
        
        # Add to appropriate sections
        if "Imaging Characteristics" in article:
            article["images"] = self.format_images(images[:3])
            
        return article
    
    def search_images(self, topic: str) -> List[Dict]:
        """Search both datasets for relevant images"""
        results = []
        
        # Search MediCat (general medical)
        for image in self.medicat['images']:
            if topic.lower() in image['caption'].lower():
                results.append({
                    'source': 'medicat',
                    'path': image['path'],
                    'caption': image['caption']
                })
                
        # Search ROCO (radiology)
        for image in self.roco['images']:
            if topic.lower() in image['keywords']:
                results.append({
                    'source': 'roco',
                    'path': image['path'],
                    'modality': image['modality']
                })
                
        return results
```

---

## ✨ Phase 5: Adding the Magic

### Creating the Web Interface

Tell Claude Code:
```
"Create a Gradio web interface that:
1. Has a simple input form
2. Shows a loading animation
3. Displays the formatted article
4. Includes download button"
```

```python
# web/app.py
import gradio as gr
import asyncio
from agents.orchestrator import SwiftOrchestrator, SwiftRequest

class SwiftWebApp:
    """The user interface"""
    
    def __init__(self):
        self.orchestrator = SwiftOrchestrator()
        
    def create_interface(self):
        """Build the Gradio interface"""
        
        with gr.Blocks(title="SWIFT Medical Platform") as app:
            gr.Markdown("""
            # 🏥 SWIFT Medical Knowledge Platform
            ### Transform Medical Literature into Actionable Insights
            """)
            
            with gr.Row():
                with gr.Column(scale=1):
                    # Input section
                    topic = gr.Textbox(
                        label="Medical Topic",
                        placeholder="e.g., Pneumonia, Diabetes, Heart Failure"
                    )
                    
                    module = gr.Dropdown(
                        label="Select Module",
                        choices=[
                            "SWIFT-C (Clinical Practice)",
                            "SWIFT-R (Radiology)", 
                            "SWIFT-G (Guidelines)"
                        ],
                        value="SWIFT-C (Clinical Practice)"
                    )
                    
                    images = gr.Checkbox(
                        label="Include Medical Images",
                        value=True
                    )
                    
                    generate_btn = gr.Button(
                        "🚀 Generate SWIFT Article",
                        variant="primary"
                    )
                    
                with gr.Column(scale=2):
                    # Output section
                    output = gr.Markdown(
                        label="Generated Article",
                        value="*Your article will appear here...*"
                    )
                    
                    download_btn = gr.Button("📥 Download Article")
            
            # Connect the button to the function
            generate_btn.click(
                fn=self.generate_article,
                inputs=[topic, module, images],
                outputs=output
            )
            
        return app
    
    async def generate_article(self, topic, module, include_images):
        """Generate the article when button clicked"""
        
        # Parse module selection
        module_map = {
            "SWIFT-C (Clinical Practice)": "SWIFT-C",
            "SWIFT-R (Radiology)": "SWIFT-R",
            "SWIFT-G (Guidelines)": "SWIFT-G"
        }
        
        # Create request
        request = SwiftRequest(
            topic=topic,
            module_type=module_map[module],
            include_images=include_images
        )
        
        # Generate article
        article = await self.orchestrator.create_article(request)
        
        # Format for display
        return self.format_article(article)
    
    def format_article(self, article: Dict) -> str:
        """Format article for display"""
        formatted = f"# {article.get('title', 'SWIFT Article')}\n\n"
        
        for section, content in article.items():
            if section != 'title':
                formatted += f"## {section}\n\n{content}\n\n"
                
        return formatted

# Launch the app
if __name__ == "__main__":
    app = SwiftWebApp()
    interface = app.create_interface()
    interface.launch(share=True)
```

---

## 🐛 Common Problems & Solutions

### Problem 1: "PubMed is blocking me!"

```python
# Solution: Add rate limiting
import time

class RateLimitedSearcher:
    def __init__(self):
        self.last_request = 0
        self.min_delay = 0.34  # 3 requests per second max
        
    async def search(self, query):
        # Wait if needed
        elapsed = time.time() - self.last_request
        if elapsed < self.min_delay:
            await asyncio.sleep(self.min_delay - elapsed)
        
        # Now search
        result = await self.actual_search(query)
        self.last_request = time.time()
        return result
```

### Problem 2: "My agents aren't talking to each other!"

```python
# Solution: Add a message bus
class MessageBus:
    def __init__(self):
        self.subscribers = {}
        
    def subscribe(self, event_type, callback):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
        
    async def publish(self, event_type, data):
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                await callback(data)

# Use it in your orchestrator
class SwiftOrchestrator:
    def __init__(self):
        self.bus = MessageBus()
        self.setup_communications()
        
    def setup_communications(self):
        # Connect agents through the bus
        self.bus.subscribe("research_complete", self.writer.start_writing)
        self.bus.subscribe("writing_complete", self.imager.add_images)
```

### Problem 3: "It's taking forever!"

```python
# Solution: Parallel processing
async def parallel_research(topics):
    """Research multiple topics at once"""
    tasks = []
    for topic in topics:
        task = asyncio.create_task(research_agent.find_papers(topic))
        tasks.append(task)
    
    results = await asyncio.gather(*tasks)
    return results
```

---

## 📁 The Complete Code Structure

Here's everything Claude Code will help you build:

```
swift-platform/
│
├── 📦 requirements.txt
│   gradio==4.0.0
│   fastapi==0.104.0
│   google-generativeai==0.3.0
│   biopython==1.82
│   pandas==2.1.0
│   numpy==1.24.0
│   asyncio
│   aiohttp
│
├── 🚀 main.py (Entry point)
│   """
│   The starting point - just run this!
│   python main.py
│   """
│
├── 🧠 agents/
│   ├── __init__.py
│   ├── orchestrator.py      # The boss
│   ├── research_agent.py    # Finds papers
│   ├── writer_agent.py      # Writes articles
│   └── image_agent.py       # Adds images
│
├── 🔧 sub_agents/
│   ├── __init__.py
│   ├── pubmed_searcher.py   # Searches PubMed
│   ├── text_extractor.py    # Extracts key points
│   ├── bullet_formatter.py  # Makes bullets
│   ├── evidence_grader.py   # Grades A/B/C
│   └── validator.py         # Checks accuracy
│
├── 📚 modules/
│   ├── swift_c/
│   │   ├── template.json    # Clinical template
│   │   └── processor.py     # Clinical logic
│   ├── swift_r/
│   │   ├── template.json    # Radiology template
│   │   └── processor.py     # Radiology logic
│   └── swift_g/
│       ├── template.json    # Guidelines template
│       └── processor.py     # Guidelines logic
│
├── 🖼️ datasets/
│   ├── setup.py            # Downloads datasets
│   ├── medicat/
│   │   ├── images/         # Medical images
│   │   └── index.json      # Image metadata
│   └── roco/
│       ├── images/         # Radiology images
│       └── index.json      # Image metadata
│
├── 🌐 web/
│   ├── app.py              # Gradio interface
│   ├── static/             # CSS, JS files
│   └── templates/          # HTML templates
│
├── 🧪 tests/
│   ├── test_agents.py      # Test your agents
│   ├── test_sub_agents.py  # Test sub-agents
│   └── test_integration.py # Test everything together
│
└── 📝 config/
    ├── api_keys.json       # Your API keys
    └── settings.json       # App settings
```

---

## 🎮 Quick Start Commands

### 1. Clone the Reference Repository
```bash
git clone https://github.com/HKUDS/AI-Researcher.git reference
```

### 2. Set Up Your Project
```bash
# In VSCode with Claude Code
"Claude, create a new SWIFT project based on AI-Researcher structure"
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download Datasets
```bash
python datasets/setup.py
```

### 5. Configure API Keys
```json
// config/api_keys.json
{
  "gemini": "your-key-here",
  "pubmed": "your-email@example.com"
}
```

### 6. Run the Platform
```bash
python main.py
# Opens at http://localhost:7860
```

---

## 🎯 Testing Your Creation

### Test 1: Basic Agent Communication
```python
# tests/test_basic.py
async def test_orchestrator():
    request = SwiftRequest(
        topic="pneumonia",
        module_type="SWIFT-C",
        include_images=False
    )
    
    orchestrator = SwiftOrchestrator()
    result = await orchestrator.create_article(request)
    
    assert "Key Clinical Points" in result
    assert len(result["Key Clinical Points"].split("\n")) <= 5
```

### Test 2: Sub-Agent Functionality
```python
async def test_pubmed_search():
    searcher = PubMedSearcher()
    results = await searcher.keyword_search("diabetes")
    
    assert len(results) > 0
    assert "title" in results[0]
```

---

## 🚦 Progress Checklist

Use this to track your progress:

### Week 1: Foundation
- [ ] Set up VSCode and Claude Code
- [ ] Create project structure
- [ ] Install dependencies
- [ ] Download datasets
- [ ] Create orchestrator agent

### Week 2: Core Agents
- [ ] Build research agent
- [ ] Build writer agent
- [ ] Build image agent
- [ ] Create sub-agents
- [ ] Test agent communication

### Week 3: Modules & Interface
- [ ] Implement SWIFT-C module
- [ ] Implement SWIFT-R module
- [ ] Implement SWIFT-G module
- [ ] Create Gradio interface
- [ ] Add download functionality

### Week 4: Polish & Deploy
- [ ] Add error handling
- [ ] Implement rate limiting
- [ ] Write tests
- [ ] Create documentation
- [ ] Deploy to cloud (optional)

---

## 💡 Pro Tips from Claude Code

### Tip 1: Let Claude Code Write Tests
```
"Claude, write comprehensive tests for the research agent including edge cases"
```

### Tip 2: Use Sub-Agents for Complex Tasks
```python
# Instead of one big function, break it down:
class ComplexTask:
    def __init__(self):
        self.step1_agent = Step1Agent()
        self.step2_agent = Step2Agent()
        self.step3_agent = Step3Agent()
    
    async def execute(self):
        result1 = await self.step1_agent.run()
        result2 = await self.step2_agent.run(result1)
        result3 = await self.step3_agent.run(result2)
        return result3
```

### Tip 3: Debug with Logging
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DebuggedAgent:
    async def process(self, data):
        logger.info(f"🎯 Starting process with: {data}")
        result = await self.actual_process(data)
        logger.info(f"✅ Completed with: {result}")
        return result
```

---

## 🆘 Getting Help

### When Stuck, Ask Claude Code:

1. **"Why isn't this working?"**
   - Claude Code will analyze your code and suggest fixes

2. **"How do I implement [specific feature]?"**
   - Get step-by-step implementation guidance

3. **"Create a sub-agent for [specific task]"**
   - Claude Code will generate the complete sub-agent

4. **"Optimize this for speed"**
   - Get performance improvements

5. **"Add error handling to this agent"**
   - Claude Code will add comprehensive error handling

---

## 🎉 Congratulations!

You've now built a complete medical knowledge platform using Claude Code and agents! Your SWIFT platform can:

✅ Search medical literature automatically  
✅ Extract key findings from papers  
✅ Generate bullet-pointed summaries  
✅ Add relevant medical images  
✅ Serve everything through a web interface  

### Next Steps:
1. **Add more modules** - Create specialized versions for different medical fields
2. **Improve the AI** - Fine-tune prompts for better output
3. **Scale up** - Deploy to cloud for others to use
4. **Contribute back** - Share your improvements with the community

---

## 📚 Resources & References

### Essential Links:
- **AI-Researcher**: https://github.com/HKUDS/AI-Researcher
- **MediCat Dataset**: https://github.com/allenai/medicat
- **ROCO Dataset**: https://github.com/razorx89/roco-dataset
- **Claude Code Docs**: https://docs.anthropic.com/en/docs/claude-code
- **Sub-Agents Guide**: https://docs.anthropic.com/en/docs/claude-code/sub-agents

### Community:
- **Discord**: Join the SWIFT developers community
- **GitHub Issues**: Report bugs and request features
- **Stack Overflow**: Tag your questions with `swift-medical`

---

*Remember: The best code is code that works. Start simple, test often, and iterate. You've got this! 🚀*

---

**Created with ❤️ for medical professionals and developers**  
**Version 1.0 | January 2025**
