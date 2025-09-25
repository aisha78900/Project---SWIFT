# Complete Guide to SWIFT-Strapi Integration & One-Click Publishing

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Strapi Setup & Configuration](#strapi-setup--configuration)
3. [API Authentication](#api-authentication)
4. [Content Type Configuration](#content-type-configuration)
5. [Publishing Workflow](#publishing-workflow)
6. [Implementation Code](#implementation-code)
7. [Error Handling & Validation](#error-handling--validation)
8. [Testing & Monitoring](#testing--monitoring)

---

## Architecture Overview

```
SWIFT Platform                    Strapi CMS
┌─────────────────┐              ┌──────────────────┐
│                 │              │                  │
│  Article        │   REST API   │  Content         │
│  Generation ────┼──────────────►  Management      │
│                 │              │                  │
│  One-Click      │              │  Review &        │
│  Export Button  │              │  Publication     │
│                 │              │                  │
└─────────────────┘              └──────────────────┘
```

---

## Strapi Setup & Configuration

### 1. Install Strapi (Self-Hosted)

```bash
# Create Strapi project
npx create-strapi-app@latest swift-cms --quickstart

# Or using Docker
docker run -d \
  -p 1337:1337 \
  -v ./data:/srv/app \
  -e DATABASE_CLIENT=postgres \
  -e DATABASE_HOST=localhost \
  -e DATABASE_PORT=5432 \
  -e DATABASE_NAME=swift_strapi \
  -e DATABASE_USERNAME=strapi \
  -e DATABASE_PASSWORD=strapi_password \
  strapi/strapi
```

### 2. Configure CORS

```javascript
// config/middlewares.js
module.exports = [
  'strapi::errors',
  {
    name: 'strapi::cors',
    config: {
      enabled: true,
      headers: '*',
      origin: ['http://localhost:3000', 'https://swift.yourdomain.com']
    }
  },
  'strapi::security',
  'strapi::poweredBy',
  'strapi::logger',
  'strapi::query',
  'strapi::body',
  'strapi::session',
  'strapi::favicon',
  'strapi::public',
];
```

---

## API Authentication

### 1. Create API Token in Strapi

```javascript
// Navigate to: Settings → API Tokens → Create new API Token
{
  "name": "SWIFT Integration",
  "description": "Token for SWIFT platform integration",
  "type": "full-access", // or custom with specific permissions
  "lifespan": "unlimited"
}
// Copy the generated token: "YOUR_API_TOKEN_HERE"
```

### 2. Environment Configuration

```python
# .env file in SWIFT platform
STRAPI_URL=https://cms.yourdomain.com
STRAPI_API_TOKEN=YOUR_API_TOKEN_HERE
STRAPI_TIMEOUT=30
STRAPI_VERIFY_SSL=true
```

---

## Content Type Configuration

### 1. Create Content Type in Strapi Admin

```javascript
// Content-Type Builder → Create new collection type
{
  "displayName": "SWIFT Article",
  "singularName": "swift-article",
  "pluralName": "swift-articles",
  "attributes": {
    "title": {
      "type": "string",
      "required": true,
      "maxLength": 255
    },
    "module": {
      "type": "enumeration",
      "enum": ["SWIFT-C", "SWIFT-R", "SWIFT-G"],
      "required": true
    },
    "synopsis": {
      "type": "text",
      "maxLength": 500
    },
    "content": {
      "type": "richtext",
      "required": true
    },
    "keyPoints": {
      "type": "json",
      "required": true
    },
    "images": {
      "type": "media",
      "multiple": true,
      "allowedTypes": ["images"]
    },
    "citations": {
      "type": "json"
    },
    "evidenceLevel": {
      "type": "enumeration",
      "enum": ["A", "B", "C", "D"]
    },
    "status": {
      "type": "enumeration",
      "enum": ["draft", "pending_review", "approved", "published"],
      "default": "draft"
    },
    "metadata": {
      "type": "json"
    },
    "generatedAt": {
      "type": "datetime"
    },
    "reviewedBy": {
      "type": "string"
    },
    "publishedAt": {
      "type": "datetime"
    }
  }
}
```

### 2. Set Permissions

```javascript
// Settings → Roles → Public/Authenticated
{
  "swift-article": {
    "find": false,     // Disable public access
    "findOne": false,
    "create": false,
    "update": false,
    "delete": false
  }
}

// API Token Permissions
{
  "swift-article": {
    "find": true,
    "findOne": true,
    "create": true,
    "update": true,
    "delete": false  // Prevent accidental deletion
  }
}
```

---

## Publishing Workflow

### 1. Python Implementation (SWIFT Side)

```python
# swift_strapi_publisher.py
import os
import json
import base64
import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StrapiPublisher:
    """Handle SWIFT to Strapi content publishing"""
    
    def __init__(self):
        self.base_url = os.getenv('STRAPI_URL', 'http://localhost:1337')
        self.api_token = os.getenv('STRAPI_API_TOKEN')
        self.timeout = int(os.getenv('STRAPI_TIMEOUT', 30))
        self.verify_ssl = os.getenv('STRAPI_VERIFY_SSL', 'true').lower() == 'true'
        
        if not self.api_token:
            raise ValueError("STRAPI_API_TOKEN not configured")
        
        self.headers = {
            'Authorization': f'Bearer {self.api_token}',
            'Content-Type': 'application/json'
        }
        
    def prepare_content(self, article_data: Dict) -> Dict:
        """
        Prepare SWIFT article for Strapi format
        
        Args:
            article_data: Raw article data from SWIFT
            
        Returns:
            Formatted data for Strapi
        """
        # Convert markdown to HTML if needed
        content_html = self._markdown_to_html(article_data.get('content', ''))
        
        # Extract and format key points
        key_points = article_data.get('key_points', [])
        if isinstance(key_points, list):
            key_points = [{'point': p, 'evidenceLevel': p.get('level', 'C')} 
                         for p in key_points]
        
        # Format citations
        citations = article_data.get('citations', [])
        formatted_citations = []
        for i, cite in enumerate(citations, 1):
            formatted_citations.append({
                'id': f'ref_{i}',
                'text': cite.get('text', ''),
                'url': cite.get('url', ''),
                'evidenceLevel': cite.get('evidenceLevel', 'C'),
                'year': cite.get('year'),
                'authors': cite.get('authors', [])
            })
        
        return {
            'data': {
                'title': article_data.get('title', 'Untitled'),
                'module': article_data.get('module', 'SWIFT-C'),
                'synopsis': article_data.get('synopsis', ''),
                'content': content_html,
                'keyPoints': key_points,
                'citations': formatted_citations,
                'evidenceLevel': article_data.get('evidenceLevel', 'C'),
                'status': 'pending_review',  # Always start in review
                'metadata': {
                    'generatedAt': datetime.now().isoformat(),
                    'version': article_data.get('version', '1.0'),
                    'processingTime': article_data.get('processingTime'),
                    'sourceDocuments': article_data.get('sourceDocuments', [])
                }
            }
        }
    
    def upload_images(self, images: List[Dict]) -> List[int]:
        """
        Upload images to Strapi Media Library
        
        Args:
            images: List of image dictionaries with base64 data
            
        Returns:
            List of uploaded image IDs
        """
        uploaded_ids = []
        upload_url = f"{self.base_url}/api/upload"
        
        for img in images:
            try:
                # Decode base64 image
                img_data = base64.b64decode(img['base64'].split(',')[1])
                
                # Prepare multipart form data
                files = {
                    'files': (img['filename'], img_data, img['mimeType'])
                }
                
                # Additional form fields
                data = {
                    'name': img.get('name', 'image'),
                    'caption': img.get('caption', ''),
                    'alternativeText': img.get('alt', '')
                }
                
                # Upload with different headers (no Content-Type for multipart)
                upload_headers = {'Authorization': f'Bearer {self.api_token}'}
                
                response = requests.post(
                    upload_url,
                    headers=upload_headers,
                    files=files,
                    data=data,
                    timeout=self.timeout,
                    verify=self.verify_ssl
                )
                
                if response.status_code == 200:
                    result = response.json()
                    uploaded_ids.append(result[0]['id'])
                    logger.info(f"Image uploaded: {img['filename']} -> ID: {result[0]['id']}")
                else:
                    logger.error(f"Failed to upload image: {response.text}")
                    
            except Exception as e:
                logger.error(f"Error uploading image {img.get('filename')}: {str(e)}")
                
        return uploaded_ids
    
    def create_article(self, article_data: Dict) -> Tuple[bool, Dict]:
        """
        Create article in Strapi
        
        Args:
            article_data: Complete article data
            
        Returns:
            Tuple of (success, response_data)
        """
        try:
            # Prepare content
            formatted_data = self.prepare_content(article_data)
            
            # Handle images if present
            if 'images' in article_data and article_data['images']:
                image_ids = self.upload_images(article_data['images'])
                if image_ids:
                    formatted_data['data']['images'] = image_ids
            
            # Create article
            create_url = f"{self.base_url}/api/swift-articles"
            response = requests.post(
                create_url,
                headers=self.headers,
                json=formatted_data,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            if response.status_code in [200, 201]:
                result = response.json()
                logger.info(f"Article created successfully: ID {result['data']['id']}")
                return True, result['data']
            else:
                logger.error(f"Failed to create article: {response.text}")
                return False, {'error': response.text}
                
        except Exception as e:
            logger.error(f"Error creating article: {str(e)}")
            return False, {'error': str(e)}
    
    def update_article(self, article_id: int, article_data: Dict) -> Tuple[bool, Dict]:
        """
        Update existing article in Strapi
        
        Args:
            article_id: Strapi article ID
            article_data: Updated article data
            
        Returns:
            Tuple of (success, response_data)
        """
        try:
            formatted_data = self.prepare_content(article_data)
            
            update_url = f"{self.base_url}/api/swift-articles/{article_id}"
            response = requests.put(
                update_url,
                headers=self.headers,
                json=formatted_data,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Article updated successfully: ID {article_id}")
                return True, result['data']
            else:
                logger.error(f"Failed to update article: {response.text}")
                return False, {'error': response.text}
                
        except Exception as e:
            logger.error(f"Error updating article: {str(e)}")
            return False, {'error': str(e)}
    
    def get_article_status(self, article_id: int) -> Optional[str]:
        """
        Get article status from Strapi
        
        Args:
            article_id: Strapi article ID
            
        Returns:
            Article status or None
        """
        try:
            url = f"{self.base_url}/api/swift-articles/{article_id}"
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['data']['attributes']['status']
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting article status: {str(e)}")
            return None
    
    def _markdown_to_html(self, markdown_text: str) -> str:
        """Convert markdown to HTML"""
        try:
            import markdown
            md = markdown.Markdown(extensions=['extra', 'codehilite', 'tables'])
            return md.convert(markdown_text)
        except ImportError:
            # If markdown library not available, return as-is
            return markdown_text

# One-Click Publishing Function
def one_click_publish(article_data: Dict) -> Dict:
    """
    Main function for one-click publishing to Strapi
    
    Args:
        article_data: Complete article data from SWIFT
        
    Returns:
        Publishing result with status and details
    """
    publisher = StrapiPublisher()
    
    # Validate article data
    if not article_data.get('title'):
        return {
            'success': False,
            'error': 'Article title is required'
        }
    
    # Check if article already exists (by title)
    # This could be enhanced with a unique identifier system
    
    # Publish to Strapi
    success, result = publisher.create_article(article_data)
    
    if success:
        article_id = result.get('id')
        edit_url = f"{publisher.base_url}/admin/content-manager/collectionType/api::swift-article.swift-article/{article_id}"
        
        return {
            'success': True,
            'article_id': article_id,
            'edit_url': edit_url,
            'status': result.get('attributes', {}).get('status', 'draft'),
            'message': f"Article successfully sent to Strapi for review. ID: {article_id}"
        }
    else:
        return {
            'success': False,
            'error': result.get('error', 'Unknown error occurred'),
            'message': 'Failed to publish article to Strapi'
        }
```

### 2. Frontend Integration (Gradio/React)

```python
# gradio_interface.py
import gradio as gr
from swift_strapi_publisher import one_click_publish
import json

def export_to_strapi(article_json: str):
    """
    Export article to Strapi with one click
    
    Args:
        article_json: JSON string of article data
        
    Returns:
        Status message
    """
    try:
        # Parse article data
        article_data = json.loads(article_json)
        
        # Publish to Strapi
        result = one_click_publish(article_data)
        
        if result['success']:
            return f"""
            ✅ **Successfully Published to Strapi!**
            
            - Article ID: {result['article_id']}
            - Status: {result['status']}
            - [Edit in Strapi]({result['edit_url']})
            
            {result['message']}
            """
        else:
            return f"""
            ❌ **Publishing Failed**
            
            Error: {result['error']}
            
            {result['message']}
            """
    except Exception as e:
        return f"❌ Error: {str(e)}"

# Gradio Interface Component
with gr.Blocks() as demo:
    gr.Markdown("# SWIFT Article Publisher")
    
    with gr.Row():
        with gr.Column(scale=3):
            article_input = gr.JSON(
                label="Article Data",
                value={}  # Populated from SWIFT generation
            )
        
        with gr.Column(scale=1):
            publish_btn = gr.Button(
                "📤 Publish to Strapi",
                variant="primary",
                size="lg"
            )
            
            status_output = gr.Markdown(
                label="Publishing Status"
            )
    
    publish_btn.click(
        fn=export_to_strapi,
        inputs=[article_input],
        outputs=[status_output]
    )
```

### 3. React Component (Alternative)

```jsx
// StrapiPublisher.jsx
import React, { useState } from 'react';
import axios from 'axios';
import { Button, Alert, Spinner } from 'react-bootstrap';

const StrapiPublisher = ({ articleData }) => {
  const [publishing, setPublishing] = useState(false);
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);

  const publishToStrapi = async () => {
    setPublishing(true);
    setError(null);
    setStatus(null);

    try {
      const response = await axios.post(
        '/api/publish-to-strapi',
        { article: articleData },
        {
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('authToken')}`
          }
        }
      );

      if (response.data.success) {
        setStatus({
          type: 'success',
          message: response.data.message,
          articleId: response.data.article_id,
          editUrl: response.data.edit_url
        });
      } else {
        setError(response.data.error);
      }
    } catch (err) {
      setError(err.message || 'Failed to publish article');
    } finally {
      setPublishing(false);
    }
  };

  return (
    <div className="strapi-publisher">
      <Button
        variant="primary"
        size="lg"
        onClick={publishToStrapi}
        disabled={publishing || !articleData}
        className="w-100"
      >
        {publishing ? (
          <>
            <Spinner animation="border" size="sm" className="me-2" />
            Publishing...
          </>
        ) : (
          <>
            📤 Publish to Strapi
          </>
        )}
      </Button>

      {status && (
        <Alert variant={status.type} className="mt-3">
          <Alert.Heading>✅ Published Successfully!</Alert.Heading>
          <p>{status.message}</p>
          <hr />
          <div className="d-flex justify-content-between">
            <span>Article ID: {status.articleId}</span>
            <a href={status.editUrl} target="_blank" rel="noopener noreferrer">
              Edit in Strapi →
            </a>
          </div>
        </Alert>
      )}

      {error && (
        <Alert variant="danger" className="mt-3">
          <Alert.Heading>❌ Publishing Failed</Alert.Heading>
          <p>{error}</p>
        </Alert>
      )}
    </div>
  );
};

export default StrapiPublisher;
```

---

## Error Handling & Validation

### 1. Pre-Publishing Validation

```python
# validation.py
from typing import Dict, List, Tuple

class ArticleValidator:
    """Validate articles before publishing to Strapi"""
    
    @staticmethod
    def validate(article_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate article data
        
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Required fields
        if not article_data.get('title'):
            errors.append("Title is required")
        elif len(article_data['title']) > 255:
            errors.append("Title must be less than 255 characters")
            
        if not article_data.get('content'):
            errors.append("Content is required")
            
        if not article_data.get('module'):
            errors.append("Module type is required")
        elif article_data['module'] not in ['SWIFT-C', 'SWIFT-R', 'SWIFT-G']:
            errors.append("Invalid module type")
            
        # Validate key points
        key_points = article_data.get('key_points', [])
        if len(key_points) > 10:
            errors.append("Maximum 10 key points allowed")
            
        # Validate images
        images = article_data.get('images', [])
        for img in images:
            if not img.get('base64'):
                errors.append("Image missing base64 data")
            if img.get('size', 0) > 5 * 1024 * 1024:  # 5MB limit
                errors.append(f"Image {img.get('filename')} exceeds 5MB limit")
                
        # Validate citations
        citations = article_data.get('citations', [])
        for cite in citations:
            if not cite.get('text'):
                errors.append("Citation missing text")
                
        return len(errors) == 0, errors

# Use in publishing workflow
def publish_with_validation(article_data: Dict) -> Dict:
    """Validate before publishing"""
    validator = ArticleValidator()
    is_valid, errors = validator.validate(article_data)
    
    if not is_valid:
        return {
            'success': False,
            'errors': errors,
            'message': 'Validation failed'
        }
    
    # Proceed with publishing
    return one_click_publish(article_data)
```

### 2. Error Recovery

```python
# error_recovery.py
import time
from typing import Dict, Optional

class PublishingRetry:
    """Handle publishing retries with exponential backoff"""
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
    
    def publish_with_retry(self, article_data: Dict) -> Dict:
        """
        Publish with automatic retry on failure
        """
        publisher = StrapiPublisher()
        
        for attempt in range(self.max_retries):
            try:
                success, result = publisher.create_article(article_data)
                
                if success:
                    return {
                        'success': True,
                        'result': result,
                        'attempts': attempt + 1
                    }
                    
                # Check if error is retryable
                error_msg = result.get('error', '')
                if 'timeout' in error_msg.lower() or 'connection' in error_msg.lower():
                    # Retryable error, wait and try again
                    if attempt < self.max_retries - 1:
                        delay = self.base_delay * (2 ** attempt)
                        logger.info(f"Retrying after {delay} seconds...")
                        time.sleep(delay)
                        continue
                else:
                    # Non-retryable error, fail immediately
                    return {
                        'success': False,
                        'error': error_msg,
                        'attempts': attempt + 1
                    }
                    
            except Exception as e:
                logger.error(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < self.max_retries - 1:
                    delay = self.base_delay * (2 ** attempt)
                    time.sleep(delay)
                else:
                    return {
                        'success': False,
                        'error': str(e),
                        'attempts': attempt + 1
                    }
        
        return {
            'success': False,
            'error': 'Max retries exceeded',
            'attempts': self.max_retries
        }
```

---

## Testing & Monitoring

### 1. Unit Tests

```python
# test_strapi_publisher.py
import unittest
from unittest.mock import Mock, patch
from swift_strapi_publisher import StrapiPublisher

class TestStrapiPublisher(unittest.TestCase):
    
    def setUp(self):
        self.publisher = StrapiPublisher()
        self.sample_article = {
            'title': 'Test Article',
            'module': 'SWIFT-C',
            'content': '# Test Content',
            'key_points': [
                {'point': 'Point 1', 'level': 'A'},
                {'point': 'Point 2', 'level': 'B'}
            ],
            'citations': [
                {'text': 'Citation 1', 'url': 'http://example.com'}
            ]
        }
    
    @patch('requests.post')
    def test_create_article_success(self, mock_post):
        """Test successful article creation"""
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            'data': {
                'id': 123,
                'attributes': {'status': 'pending_review'}
            }
        }
        mock_post.return_value = mock_response
        
        success, result = self.publisher.create_article(self.sample_article)
        
        self.assertTrue(success)
        self.assertEqual(result['id'], 123)
    
    @patch('requests.post')
    def test_create_article_failure(self, mock_post):
        """Test article creation failure"""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = 'Bad Request'
        mock_post.return_value = mock_response
        
        success, result = self.publisher.create_article(self.sample_article)
        
        self.assertFalse(success)
        self.assertIn('error', result)
    
    def test_prepare_content(self):
        """Test content preparation"""
        prepared = self.publisher.prepare_content(self.sample_article)
        
        self.assertIn('data', prepared)
        self.assertEqual(prepared['data']['title'], 'Test Article')
        self.assertEqual(prepared['data']['module'], 'SWIFT-C')
        self.assertEqual(len(prepared['data']['keyPoints']), 2)

if __name__ == '__main__':
    unittest.main()
```

### 2. Integration Tests

```python
# test_integration.py
import os
import json
from swift_strapi_publisher import one_click_publish

def test_full_publishing_workflow():
    """Test complete publishing workflow"""
    
    # Load test article
    with open('test_article.json', 'r') as f:
        article_data = json.load(f)
    
    # Publish to test Strapi instance
    result = one_click_publish(article_data)
    
    assert result['success'], f"Publishing failed: {result.get('error')}"
    assert 'article_id' in result
    print(f"✅ Article published: ID {result['article_id']}")
    
    # Verify article exists in Strapi
    publisher = StrapiPublisher()
    status = publisher.get_article_status(result['article_id'])
    assert status == 'pending_review'
    print(f"✅ Article status verified: {status}")

if __name__ == '__main__':
    test_full_publishing_workflow()
```

### 3. Monitoring Setup

```python
# monitoring.py
import logging
from datetime import datetime
from typing import Dict

class PublishingMonitor:
    """Monitor publishing metrics and health"""
    
    def __init__(self):
        self.metrics = {
            'total_published': 0,
            'successful_publishes': 0,
            'failed_publishes': 0,
            'average_publish_time': 0,
            'last_publish_time': None,
            'errors': []
        }
    
    def record_publish(self, success: bool, duration: float, error: str = None):
        """Record publishing attempt"""
        self.metrics['total_published'] += 1
        
        if success:
            self.metrics['successful_publishes'] += 1
        else:
            self.metrics['failed_publishes'] += 1
            if error:
                self.metrics['errors'].append({
                    'timestamp': datetime.now().isoformat(),
                    'error': error
                })
        
        # Update average time
        current_avg = self.metrics['average_publish_time']
        total = self.metrics['total_published']
        self.metrics['average_publish_time'] = (
            (current_avg * (total - 1) + duration) / total
        )
        
        self.metrics['last_publish_time'] = datetime.now().isoformat()
    
    def get_health_status(self) -> Dict:
        """Get publishing health status"""
        if self.metrics['total_published'] == 0:
            return {'status': 'no_data', 'message': 'No publishing attempts yet'}
        
        success_rate = (
            self.metrics['successful_publishes'] / 
            self.metrics['total_published'] * 100
        )
        
        if success_rate >= 95:
            status = 'healthy'
        elif success_rate >= 80:
            status = 'degraded'
        else:
            status = 'unhealthy'
        
        return {
            'status': status,
            'success_rate': f"{success_rate:.1f}%",
            'total_published': self.metrics['total_published'],
            'average_time': f"{self.metrics['average_publish_time']:.2f}s",
            'last_publish': self.metrics['last_publish_time'],
            'recent_errors': self.metrics['errors'][-5:]  # Last 5 errors
        }
```

---

## Deployment Configuration

### 1. Docker Setup

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY swift_strapi_publisher.py .
COPY validation.py .
COPY error_recovery.py .
COPY monitoring.py .

# Environment variables
ENV STRAPI_URL=http://strapi:1337
ENV STRAPI_API_TOKEN=""
ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  swift-publisher:
    build: .
    ports:
      - "8000:8000"
    environment:
      - STRAPI_URL=http://strapi:1337
      - STRAPI_API_TOKEN=${STRAPI_API_TOKEN}
    networks:
      - swift-network
    depends_on:
      - strapi

  strapi:
    image: strapi/strapi
    environment:
      - DATABASE_CLIENT=postgres
      - DATABASE_HOST=postgres
      - DATABASE_PORT=5432
      - DATABASE_NAME=strapi
      - DATABASE_USERNAME=strapi
      - DATABASE_PASSWORD=${DB_PASSWORD}
    ports:
      - "1337:1337"
    networks:
      - swift-network
    depends_on:
      - postgres

  postgres:
    image: postgres:14
    environment:
      - POSTGRES_DB=strapi
      - POSTGRES_USER=strapi
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres-data:/var/lib/postgresql/data
    networks:
      - swift-network

networks:
  swift-network:
    driver: bridge

volumes:
  postgres-data:
```

---

## Security Best Practices

### 1. API Token Management

```python
# secure_config.py
import os
from cryptography.fernet import Fernet

class SecureConfig:
    """Secure configuration management"""
    
    def __init__(self):
        # Load encryption key from environment
        self.key = os.getenv('ENCRYPTION_KEY')
        if not self.key:
            self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)
    
    def encrypt_token(self, token: str) -> str:
        """Encrypt API token"""
        return self.cipher.encrypt(token.encode()).decode()
    
    def decrypt_token(self, encrypted_token: str) -> str:
        """Decrypt API token"""
        return self.cipher.decrypt(encrypted_token.encode()).decode()
    
    def get_strapi_token(self) -> str:
        """Get decrypted Strapi token"""
        encrypted = os.getenv('STRAPI_API_TOKEN_ENCRYPTED')
        if encrypted:
            return self.decrypt_token(encrypted)
        return os.getenv('STRAPI_API_TOKEN')
```

### 2. Rate Limiting

```python
# rate_limiter.py
from datetime import datetime, timedelta
from collections import deque

class RateLimiter:
    """Rate limit API calls to Strapi"""
    
    def __init__(self, max_calls: int = 100, window_seconds: int = 60):
        self.max_calls = max_calls
        self.window = timedelta(seconds=window_seconds)
        self.calls = deque()
    
    def allow_request(self) -> bool:
        """Check if request is allowed"""
        now = datetime.now()
        
        # Remove old calls outside window
        while self.calls and self.calls[0] < now - self.window:
            self.calls.popleft()
        
        # Check if under limit
        if len(self.calls) < self.max_calls:
            self.calls.append(now)
            return True
        
        return False
    
    def wait_time(self) -> float:
        """Get seconds to wait before next allowed request"""
        if len(self.calls) < self.max_calls:
            return 0
        
        oldest_call = self.calls[0]
        wait_until = oldest_call + self.window
        wait_seconds = (wait_until - datetime.now()).total_seconds()
        
        return max(0, wait_seconds)
```

---

## Troubleshooting Guide

### Common Issues & Solutions

```yaml
Issue: "401 Unauthorized"
Solution:
  - Verify API token is correct
  - Check token permissions in Strapi
  - Ensure token hasn't expired

Issue: "Connection refused"
Solution:
  - Verify Strapi URL is correct
  - Check if Strapi is running
  - Verify network connectivity
  - Check firewall rules

Issue: "Timeout error"
Solution:
  - Increase timeout value
  - Check Strapi server performance
  - Optimize image sizes before upload
  - Use retry mechanism

Issue: "Content type not found"
Solution:
  - Verify content type name matches exactly
  - Check if content type is published in Strapi
  - Verify API permissions for content type

Issue: "Image upload failed"
Solution:
  - Check file size limits (default 5MB)
  - Verify image format is supported
  - Check Strapi media library permissions
  - Ensure adequate disk space
```

---

## Summary

This guide provides a complete implementation for one-click publishing from SWIFT to Strapi:

✅ **Key Features:**
- Secure API authentication with tokens
- Automatic image upload to Media Library
- Content formatting and validation
- Error handling with retries
- Monitoring and health checks
- Docker deployment ready

✅ **Workflow:**
1. Generate article in SWIFT
2. Click "Publish to Strapi" button
3. Article uploaded with status "pending_review"
4. Review and approve in Strapi admin
5. Publish to website

✅ **Benefits:**
- Seamless integration
- Maintains editorial control
- Preserves formatting and citations
- Handles images automatically
- Provides audit trail

The system is production-ready and can handle the complete content pipeline from SWIFT generation to Strapi publication.
