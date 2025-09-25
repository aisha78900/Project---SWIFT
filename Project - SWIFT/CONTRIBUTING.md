# Contributing to SWIFT Platform

**Version**: 1.0  
**Date**: September 2025  
**Status**: Active

## Table of Contents
1. [Welcome Contributors](#welcome-contributors)
2. [Repository Structure](#repository-structure)
3. [Development Setup](#development-setup)
4. [Coding Standards](#coding-standards)
5. [Git Workflow](#git-workflow)
6. [Testing Guidelines](#testing-guidelines)
7. [Documentation Standards](#documentation-standards)
8. [Review Process](#review-process)

---

## Welcome Contributors

Thank you for your interest in contributing to the SWIFT platform! This document provides guidelines and standards for contributing code, documentation, and other improvements to the project.

### Code of Conduct
- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Maintain patient safety as top priority

### Getting Help
- **Slack**: #swift-dev channel
- **Issues**: GitHub Issues for bugs/features
- **Wiki**: Internal documentation
- **Office Hours**: Tuesdays 2-3 PM

---

## Repository Structure

### Directory Layout
```
swift-platform/
│
├── .github/                    # GitHub specific files
│   ├── workflows/              # GitHub Actions workflows
│   ├── ISSUE_TEMPLATE/         # Issue templates
│   └── PULL_REQUEST_TEMPLATE.md
│
├── agents/                     # Agent implementations
│   ├── __init__.py
│   ├── base/                   # Base agent classes
│   │   ├── agent.py
│   │   └── interfaces.py
│   ├── orchestrator/           # Agent orchestrator
│   │   ├── orchestrator.py
│   │   └── workflow.py
│   ├── research/               # Research agent
│   │   ├── research_agent.py
│   │   ├── pubmed_client.py
│   │   └── paper_analyzer.py
│   ├── content/                # Content writer agent
│   │   ├── writer_agent.py
│   │   ├── templates/
│   │   └── style_enforcer.py
│   ├── image/                  # Image selection agent
│   │   ├── image_agent.py
│   │   ├── medicat_index.py
│   │   └── roco_index.py
│   └── qa/                     # Quality assurance agent
│       ├── qa_agent.py
│       └── validators/
│
├── api/                        # REST API
│   ├── __init__.py
│   ├── main.py                 # FastAPI app
│   ├── routers/                # API routers
│   │   ├── articles.py
│   │   ├── auth.py
│   │   └── health.py
│   ├── models/                 # Pydantic models
│   │   ├── requests.py
│   │   └── responses.py
│   ├── dependencies/           # Dependency injection
│   └── middleware/             # Custom middleware
│
├── core/                       # Core business logic
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── constants.py           # Global constants
│   ├── exceptions.py          # Custom exceptions
│   └── utils/                 # Utility functions
│
├── database/                   # Database layer
│   ├── __init__.py
│   ├── models.py              # SQLAlchemy models
│   ├── schemas.py             # Database schemas
│   ├── session.py             # Database session
│   └── migrations/            # Alembic migrations
│
├── integrations/              # External integrations
│   ├── __init__.py
│   ├── pubmed/                # PubMed integration
│   ├── gemini/                # Gemini API
│   └── umls/                  # UMLS integration
│
├── modules/                    # SWIFT modules
│   ├── __init__.py
│   ├── swift_c/               # Clinical module
│   ├── swift_g/               # Guidelines module
│   └── swift_r/               # Radiology module
│
├── services/                   # Service layer
│   ├── __init__.py
│   ├── article_service.py
│   ├── research_service.py
│   └── image_service.py
│
├── tasks/                      # Celery tasks
│   ├── __init__.py
│   ├── celery_app.py
│   └── article_tasks.py
│
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── conftest.py            # Pytest configuration
│   ├── unit/                  # Unit tests
│   ├── integration/           # Integration tests
│   ├── e2e/                   # End-to-end tests
│   └── fixtures/              # Test fixtures
│
├── web/                        # Frontend application
│   ├── public/                # Static assets
│   ├── src/                   # React source
│   │   ├── components/        # React components
│   │   ├── pages/            # Page components
│   │   ├── hooks/            # Custom hooks
│   │   ├── services/         # API services
│   │   ├── store/            # Redux store
│   │   └── utils/            # Utilities
│   ├── package.json
│   └── vite.config.ts
│
├── scripts/                    # Utility scripts
│   ├── setup.sh               # Setup script
│   ├── migrate.py             # Migration script
│   └── seed_data.py           # Data seeding
│
├── docker/                     # Docker files
│   ├── Dockerfile.api
│   ├── Dockerfile.web
│   └── docker-compose.yml
│
├── docs/                       # Documentation
│   ├── api/                   # API documentation
│   ├── architecture/          # Architecture docs
│   └── guides/                # User guides
│
├── .env.example               # Environment variables example
├── .gitignore                 # Git ignore file
├── .pre-commit-config.yaml    # Pre-commit hooks
├── pyproject.toml             # Python project config
├── requirements.txt           # Python dependencies
├── requirements-dev.txt       # Dev dependencies
└── README.md                  # Project README
```

### File Naming Conventions

#### Python Files
- **Snake case**: `research_agent.py`, `pubmed_client.py`
- **Test files**: `test_<module_name>.py`
- **Private modules**: `_internal.py` (use sparingly)

#### TypeScript/JavaScript Files
- **PascalCase for components**: `ArticleList.tsx`
- **camelCase for utilities**: `formatDate.ts`
- **Index files**: `index.ts` for barrel exports

#### Configuration Files
- **Lowercase with hyphens**: `docker-compose.yml`
- **Dot prefix for tools**: `.eslintrc.json`

---

## Development Setup

### Prerequisites
```bash
# Required versions
Python 3.11+
Node.js 18+
Docker 24+
PostgreSQL 15+
Redis 7+
```

### Initial Setup
```bash
# 1. Clone repository
git clone https://github.com/swift-platform/swift.git
cd swift

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 4. Install pre-commit hooks
pre-commit install

# 5. Setup frontend
cd web
npm install

# 6. Copy environment variables
cp .env.example .env
# Edit .env with your configuration

# 7. Run database migrations
alembic upgrade head

# 8. Start development servers
docker-compose up -d  # Start services
python api/main.py    # Start API
npm run dev          # Start frontend
```

---

## Coding Standards

### Python Style Guide

#### PEP 8 Compliance
```python
# Good
def calculate_evidence_level(
    study_type: str,
    sample_size: int,
    p_value: float
) -> str:
    """
    Calculate evidence level based on study parameters.
    
    Args:
        study_type: Type of study (RCT, observational, etc.)
        sample_size: Number of participants
        p_value: Statistical significance
        
    Returns:
        Evidence level (A, B, or C)
    """
    if study_type == "RCT" and sample_size > 1000:
        return "A"
    elif p_value < 0.05:
        return "B"
    return "C"

# Bad
def calc_ev_lvl(st,ss,p):
    if st=="RCT"and ss>1000:return"A"
    elif p<0.05:return"B"
    return"C"
```

#### Type Hints
```python
# Always use type hints
from typing import List, Dict, Optional, Union
from datetime import datetime

def process_articles(
    articles: List[Dict[str, Any]],
    module_type: str,
    include_images: bool = True,
    max_results: Optional[int] = None
) -> List[Article]:
    """Process articles with type safety."""
    pass
```

#### Class Structure
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

@dataclass
class ResearchQuery:
    """Data class for research queries."""
    topic: str
    module_type: str
    max_papers: int = 10
    include_meta: bool = True

class BaseAgent(ABC):
    """Abstract base class for all agents."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = self._setup_logger()
    
    @abstractmethod
    async def execute(self, query: ResearchQuery) -> Any:
        """Execute agent task."""
        pass
    
    def _setup_logger(self) -> logging.Logger:
        """Private method for logger setup."""
        return logging.getLogger(self.__class__.__name__)
```

#### Error Handling
```python
# Custom exceptions
class SWIFTException(Exception):
    """Base exception for SWIFT platform."""
    pass

class ResearchException(SWIFTException):
    """Exception in research process."""
    pass

# Proper error handling
async def fetch_papers(query: str) -> List[Paper]:
    try:
        response = await pubmed_client.search(query)
        return response.papers
    except ConnectionError as e:
        logger.error(f"PubMed connection failed: {e}")
        raise ResearchException("Unable to fetch papers") from e
    except Exception as e:
        logger.exception("Unexpected error in fetch_papers")
        raise
```

### TypeScript/React Style Guide

#### Component Structure
```typescript
// Good: Functional component with TypeScript
import React, { useState, useCallback } from 'react';
import { Article } from '@/types';

interface ArticleListProps {
  articles: Article[];
  onSelect: (article: Article) => void;
  loading?: boolean;
}

export const ArticleList: React.FC<ArticleListProps> = ({
  articles,
  onSelect,
  loading = false
}) => {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  
  const handleSelect = useCallback((article: Article) => {
    setSelectedId(article.id);
    onSelect(article);
  }, [onSelect]);
  
  if (loading) {
    return <LoadingSpinner />;
  }
  
  return (
    <div className="article-list">
      {articles.map(article => (
        <ArticleCard
          key={article.id}
          article={article}
          selected={article.id === selectedId}
          onClick={() => handleSelect(article)}
        />
      ))}
    </div>
  );
};
```

#### Custom Hooks
```typescript
// hooks/useArticles.ts
import { useState, useEffect } from 'react';
import { articleService } from '@/services';

export const useArticles = (moduleType: string) => {
  const [articles, setArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  
  useEffect(() => {
    const fetchArticles = async () => {
      try {
        setLoading(true);
        const data = await articleService.getByModule(moduleType);
        setArticles(data);
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchArticles();
  }, [moduleType]);
  
  return { articles, loading, error };
};
```

### SQL Style Guide

```sql
-- Good: Clear, formatted SQL
SELECT 
    a.article_id,
    a.title,
    a.module_type,
    COUNT(ai.image_id) AS image_count,
    AVG(ai.relevance_score) AS avg_relevance
FROM 
    articles a
    LEFT JOIN article_images ai ON a.article_id = ai.article_id
WHERE 
    a.created_at >= NOW() - INTERVAL '7 days'
    AND a.module_type = 'SWIFT-C'
GROUP BY 
    a.article_id, a.title, a.module_type
HAVING 
    COUNT(ai.image_id) > 0
ORDER BY 
    a.created_at DESC
LIMIT 10;
```

---

## Git Workflow

### Branch Strategy

```
main (production)
  └── develop (staging)
       ├── feature/SWIFT-123-add-image-search
       ├── bugfix/SWIFT-456-fix-api-timeout
       ├── hotfix/SWIFT-789-critical-security
       └── release/v1.2.0
```

### Branch Naming
- **Feature**: `feature/SWIFT-<ticket>-<description>`
- **Bugfix**: `bugfix/SWIFT-<ticket>-<description>`
- **Hotfix**: `hotfix/SWIFT-<ticket>-<description>`
- **Release**: `release/v<major>.<minor>.<patch>`

### Commit Messages

#### Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

#### Types
- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation
- **style**: Formatting
- **refactor**: Code restructuring
- **test**: Adding tests
- **chore**: Maintenance

#### Examples
```bash
# Good
git commit -m "feat(research): add MeSH term extraction

- Implement MeSH term mapping using UMLS API
- Add caching for frequently used terms
- Update tests for new functionality

Closes #123"

# Bad
git commit -m "fixed stuff"
```

### Pull Request Process

#### PR Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings

## Screenshots (if applicable)
```

#### Review Requirements
- Minimum 2 approvals required
- All CI checks must pass
- No merge conflicts
- Coverage must not decrease

---

## Testing Guidelines

### Test Structure
```python
# tests/unit/agents/test_research_agent.py
import pytest
from unittest.mock import Mock, patch
from agents.research import ResearchAgent

class TestResearchAgent:
    """Test suite for ResearchAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create test agent instance."""
        return ResearchAgent(config={'api_key': 'test'})
    
    @pytest.fixture
    def mock_pubmed(self):
        """Mock PubMed client."""
        with patch('agents.research.pubmed_client') as mock:
            yield mock
    
    async def test_conduct_research_success(self, agent, mock_pubmed):
        """Test successful research execution."""
        # Arrange
        mock_pubmed.search.return_value = [
            {'title': 'Test Paper', 'pmid': '12345'}
        ]
        
        # Act
        result = await agent.conduct_research('diabetes', 'SWIFT-C')
        
        # Assert
        assert len(result.papers) == 1
        assert result.papers[0].pmid == '12345'
        mock_pubmed.search.assert_called_once_with('diabetes')
    
    async def test_conduct_research_no_results(self, agent, mock_pubmed):
        """Test research with no results."""
        mock_pubmed.search.return_value = []
        
        result = await agent.conduct_research('rare_condition', 'SWIFT-C')
        
        assert len(result.papers) == 0
        assert result.status == 'no_results'
```

### Coverage Requirements
- **Unit Tests**: >80% coverage
- **Integration Tests**: Critical paths covered
- **E2E Tests**: Main user journeys

### Test Commands
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=agents --cov-report=html

# Run specific test file
pytest tests/unit/agents/test_research_agent.py

# Run with markers
pytest -m "not slow"
```

---

## Documentation Standards

### Code Documentation

#### Docstrings (Google Style)
```python
def generate_article(
    research_results: ResearchResults,
    template: Template,
    options: GenerationOptions = None
) -> Article:
    """
    Generate a SWIFT article from research results.
    
    This function takes research results and applies the specified
    template to generate a formatted article according to SWIFT
    standards.
    
    Args:
        research_results: Processed research data including papers,
            evidence levels, and key findings.
        template: SWIFT module template (C, G, or R).
        options: Optional generation parameters including word limits,
            section inclusion, and formatting preferences.
    
    Returns:
        Generated article with all sections populated according to
        the template specifications.
    
    Raises:
        TemplateError: If template is invalid or missing required sections.
        GenerationError: If article generation fails.
    
    Example:
        >>> results = await research_agent.conduct_research("sepsis")
        >>> template = Template.load("SWIFT-C")
        >>> article = generate_article(results, template)
        >>> print(article.title)
        'Sepsis Management'
    
    Note:
        This function uses the Gemini API for content generation and
        may be rate-limited. Consider implementing caching for
        frequently requested topics.
    """
    pass
```

### API Documentation
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

class ArticleRequest(BaseModel):
    """Request model for article generation."""
    
    topic: str = Field(
        ...,
        description="Medical topic for article generation",
        example="diabetes mellitus type 2"
    )
    module_type: str = Field(
        ...,
        description="SWIFT module type",
        example="SWIFT-C",
        regex="^SWIFT-[CGR]$"
    )
    include_images: bool = Field(
        True,
        description="Whether to include images in the article"
    )

@app.post(
    "/articles/generate",
    response_model=ArticleResponse,
    summary="Generate SWIFT article",
    description="Generate a new SWIFT article for the specified topic and module",
    responses={
        200: {"description": "Article generated successfully"},
        400: {"description": "Invalid request parameters"},
        429: {"description": "Rate limit exceeded"},
        500: {"description": "Internal server error"}
    }
)
async def generate_article(request: ArticleRequest):
    """Generate a SWIFT article."""
    pass
```

### README Structure
```markdown
# Component Name

## Overview
Brief description of the component's purpose.

## Installation
```bash
pip install -r requirements.txt
```

## Configuration
Required environment variables and configuration options.

## Usage
```python
from component import MainClass
instance = MainClass()
result = instance.method()
```

## API Reference
Link to detailed API documentation.

## Testing
```bash
pytest tests/
```

## Contributing
See [CONTRIBUTING.md](../CONTRIBUTING.md)
```

---

## Review Process

### Code Review Checklist
- [ ] **Functionality**: Code works as intended
- [ ] **Tests**: Adequate test coverage
- [ ] **Style**: Follows coding standards
- [ ] **Documentation**: Code is well-documented
- [ ] **Performance**: No obvious performance issues
- [ ] **Security**: No security vulnerabilities
- [ ] **Medical Accuracy**: Clinical content validated

### Review Comments
```python
# Use constructive feedback
# Good: "Consider using a list comprehension here for better performance"
# Bad: "This code is terrible"

# Provide examples
# Good: "You could simplify this with: `result = [x*2 for x in items if x > 0]`"
# Bad: "Simplify this"

# Ask questions
# Good: "What's the reason for this timeout value? Should it be configurable?"
# Bad: "Why?"
```

### Merge Criteria
1. All CI checks pass
2. Required reviews approved
3. No unresolved comments
4. Documentation updated
5. Tests added/updated
6. No merge conflicts

---

## Security Guidelines

### Sensitive Data
- Never commit secrets or API keys
- Use environment variables for configuration
- Sanitize all user inputs
- Implement proper authentication/authorization

### Medical Data
- No patient data in code or logs
- Anonymize all examples
- Follow HIPAA guidelines
- Implement audit logging

### Dependencies
- Regular dependency updates
- Security scanning with `safety`
- License compliance checks
- Minimal dependency principle

---

## Performance Guidelines

### Database Queries
- Use query optimization
- Implement proper indexing
- Batch operations when possible
- Use connection pooling

### Caching Strategy
- Cache expensive operations
- Implement cache invalidation
- Use appropriate TTLs
- Monitor cache hit rates

### Async Operations
- Use async/await for I/O operations
- Implement proper error handling
- Avoid blocking operations
- Use connection pools

---

## Accessibility Guidelines

### Frontend Requirements
- WCAG 2.1 Level AA compliance
- Keyboard navigation support
- Screen reader compatibility
- Proper ARIA labels
- Color contrast ratios

### Documentation
- Clear, simple language
- Alternative text for images
- Structured headings
- Code examples for all features

---

## Questions and Support

### Getting Help
- **Documentation**: Check docs/ folder
- **Issues**: Search existing GitHub issues
- **Slack**: Ask in #swift-dev
- **Email**: swift-dev@example.com

### Reporting Issues
1. Search existing issues
2. Use issue templates
3. Provide reproduction steps
4. Include error messages
5. Specify environment details

---

*Thank you for contributing to SWIFT! Your efforts help improve medical knowledge accessibility worldwide.*
