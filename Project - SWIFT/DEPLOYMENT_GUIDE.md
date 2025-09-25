# SWIFT Platform Deployment Guide

## 🚀 Complete Deployment Instructions for Medical Knowledge Distillation System

**Version**: 1.0  
**Last Updated**: January 2025  
**Platform**: SWIFT (Synthesized Wisdom in Field Technologies)

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Part A: Local Deployment & Testing](#part-a-local-deployment--testing)
4. [Part B: Google Cloud Deployment](#part-b-google-cloud-deployment)
5. [Monitoring & Maintenance](#monitoring--maintenance)
6. [Troubleshooting](#troubleshooting)
7. [Security Considerations](#security-considerations)
8. [Cost Optimization](#cost-optimization)

---

## 🎯 Overview

This guide provides step-by-step instructions for deploying the SWIFT medical knowledge platform:
- **Part A**: Local development and testing environment
- **Part B**: Production deployment on Google Cloud Platform (GCP)

### System Architecture Components
- Multi-agent AI system (Orchestrator, Research, Writer, Image agents)
- Three modules: SWIFT-C (Clinical), SWIFT-R (Radiology), SWIFT-G (Guidelines)
- Image datasets: MediCat (217K images) and ROCO (116K images)
- Web interface: Gradio-based UI
- Backend: FastAPI with async processing

---

## 🔧 Prerequisites

### Required Software
```bash
# System Requirements
- Python 3.9 or higher
- Docker & Docker Compose
- Git
- Node.js 16+ (for frontend assets)
- PostgreSQL 13+ (for pgVector)

# Cloud Requirements (for Part B)
- Google Cloud SDK (gcloud CLI)
- kubectl (Kubernetes CLI)
- Terraform (optional, for IaC)
```

### Required Accounts & API Keys
```bash
# Development APIs
- Gemini Pro 2.5 API key
- PubMed/NCBI API key
- Google Cloud account with billing enabled

# Optional APIs
- OpenAI API key (for fallback)
- Anthropic Claude API key (for validation)
```

### Hardware Requirements
```yaml
Local Development:
  CPU: 4+ cores
  RAM: 16GB minimum (32GB recommended)
  Storage: 100GB+ SSD
  GPU: Optional (CUDA-capable for faster processing)

Production (GCP):
  Compute: n2-standard-8 or higher
  Memory: 32GB+
  Storage: 500GB SSD persistent disk
  GPU: Optional T4/V100 for acceleration
```

---

## 🏠 Part A: Local Deployment & Testing

### Step 1: Clone and Setup Repository

```bash
# 1.1 Clone the repository
git clone https://github.com/your-org/swift-platform.git
cd swift-platform

# 1.2 Create Python virtual environment
python3.9 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 1.3 Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies
```

### Step 2: Configure Environment Variables

Create `.env` file in project root:

```bash
# .env
# API Keys
GEMINI_API_KEY=your_gemini_pro_2.5_key
PUBMED_API_KEY=your_pubmed_api_key
PUBMED_EMAIL=your_email@example.com

# Database Configuration
DATABASE_URL=postgresql://swift_user:password@localhost:5432/swift_db
REDIS_URL=redis://localhost:6379

# Application Settings
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
SECRET_KEY=your_secret_key_here_change_in_production

# Image Dataset Paths
MEDICAT_PATH=./datasets/medicat
ROCO_PATH=./datasets/roco

# Model Configuration
MAX_TOKENS=4096
TEMPERATURE=0.7
MODEL_NAME=gemini-pro-2.5
```

### Step 3: Setup Databases

#### 3.1 PostgreSQL with pgVector

```bash
# Using Docker
docker run --name swift-postgres \
  -e POSTGRES_USER=swift_user \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=swift_db \
  -p 5432:5432 \
  -d ankane/pgvector

# Create pgVector extension
docker exec -it swift-postgres psql -U swift_user -d swift_db -c "CREATE EXTENSION vector;"

# Run database migrations
python manage.py migrate
```

#### 3.2 Redis for Caching

```bash
# Start Redis
docker run --name swift-redis \
  -p 6379:6379 \
  -d redis:7-alpine

# Test connection
redis-cli ping
```

### Step 4: Download and Process Datasets

```bash
# 4.1 Create dataset directories
mkdir -p datasets/{medicat,roco}

# 4.2 Download MediCat dataset
python scripts/download_medicat.py \
  --output-dir ./datasets/medicat \
  --process-images

# 4.3 Download ROCO dataset
python scripts/download_roco.py \
  --output-dir ./datasets/roco \
  --include-metadata

# 4.4 Build search indexes
python scripts/build_indexes.py \
  --medicat ./datasets/medicat \
  --roco ./datasets/roco \
  --output ./datasets/indexes

# 4.5 Verify datasets
python scripts/verify_datasets.py
```

### Step 5: Initialize Application Components

```bash
# 5.1 Initialize agents
python -m agents.init_agents

# 5.2 Load module templates
python -m modules.load_templates

# 5.3 Test agent communication
python -m tests.test_agent_communication
```

### Step 6: Run Local Development Server

#### Option A: Direct Python Execution

```bash
# Start the application
python main.py

# Or with Uvicorn for better performance
uvicorn web.app:app --reload --host 0.0.0.0 --port 7860

# Access at: http://localhost:7860
```

#### Option B: Docker Compose (Recommended)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: ankane/pgvector
    environment:
      POSTGRES_USER: swift_user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: swift_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U swift_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  swift-app:
    build: .
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - PUBMED_API_KEY=${PUBMED_API_KEY}
      - DATABASE_URL=postgresql://swift_user:password@postgres:5432/swift_db
      - REDIS_URL=redis://redis:6379
      - ENVIRONMENT=development
    volumes:
      - ./datasets:/app/datasets
      - ./outputs:/app/outputs
    ports:
      - "7860:7860"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    command: python main.py

volumes:
  postgres_data:
```

Run with Docker Compose:

```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f swift-app

# Stop services
docker-compose down
```

### Step 7: Run Local Tests

```bash
# 7.1 Unit tests
pytest tests/unit/ -v --cov=agents --cov=modules

# 7.2 Integration tests
pytest tests/integration/ -v

# 7.3 End-to-end tests
pytest tests/e2e/ -v --slow

# 7.4 Medical accuracy validation
python tests/medical_validation.py \
  --sample-size 100 \
  --modules "SWIFT-C,SWIFT-R,SWIFT-G"

# 7.5 Performance benchmarks
python tests/benchmarks.py \
  --iterations 10 \
  --report-output ./test-reports/
```

### Step 8: Local Testing Checklist

```markdown
## Pre-Deployment Testing Checklist

### Functional Tests
- [ ] Generate SWIFT-C article successfully
- [ ] Generate SWIFT-R article successfully
- [ ] Generate SWIFT-G article successfully
- [ ] Image integration working (MediCat)
- [ ] Image integration working (ROCO)
- [ ] PubMed search returning results
- [ ] Evidence grading accurate (A/B/C)
- [ ] Bullet point formatting correct
- [ ] Word limits enforced

### Performance Tests
- [ ] Article generation < 60 seconds
- [ ] Concurrent request handling (5+ users)
- [ ] Memory usage stable over time
- [ ] Database queries optimized
- [ ] Image loading efficient

### Integration Tests
- [ ] Agent communication working
- [ ] Sub-agent coordination verified
- [ ] Database connections stable
- [ ] Redis caching functional
- [ ] API rate limiting working

### UI/UX Tests
- [ ] Gradio interface responsive
- [ ] Module selection working
- [ ] Download functionality operational
- [ ] Error messages clear
- [ ] Loading indicators visible
```

---

## ☁️ Part B: Google Cloud Deployment

### Step 1: GCP Project Setup

```bash
# 1.1 Install Google Cloud SDK
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
gcloud init

# 1.2 Create new project
gcloud projects create swift-medical-platform \
  --name="SWIFT Medical Platform"

# 1.3 Set project as default
gcloud config set project swift-medical-platform

# 1.4 Enable required APIs
gcloud services enable \
  compute.googleapis.com \
  container.googleapis.com \
  cloudbuild.googleapis.com \
  cloudrun.googleapis.com \
  storage.googleapis.com \
  sqladmin.googleapis.com \
  redis.googleapis.com \
  monitoring.googleapis.com \
  logging.googleapis.com \
  artifactregistry.googleapis.com
```

### Step 2: Setup Cloud Resources

#### 2.1 Create Cloud Storage Buckets

```bash
# Create buckets for datasets and outputs
gsutil mb -l us-central1 gs://swift-datasets
gsutil mb -l us-central1 gs://swift-outputs

# Upload datasets to Cloud Storage
gsutil -m cp -r ./datasets/medicat gs://swift-datasets/
gsutil -m cp -r ./datasets/roco gs://swift-datasets/

# Set bucket permissions
gsutil iam ch allUsers:objectViewer gs://swift-outputs
```

#### 2.2 Setup Cloud SQL (PostgreSQL with pgVector)

```bash
# Create Cloud SQL instance
gcloud sql instances create swift-postgres \
  --database-version=POSTGRES_14 \
  --tier=db-n1-standard-4 \
  --region=us-central1 \
  --network=default \
  --database-flags=cloudsql.enable_pgvector=on

# Create database and user
gcloud sql databases create swift_db \
  --instance=swift-postgres

gcloud sql users create swift_user \
  --instance=swift-postgres \
  --password=secure_password_here

# Get connection name for later use
gcloud sql instances describe swift-postgres --format="value(connectionName)"
```

#### 2.3 Setup Memorystore (Redis)

```bash
# Create Redis instance
gcloud redis instances create swift-redis \
  --size=5 \
  --region=us-central1 \
  --redis-version=redis_6_x \
  --tier=standard

# Get Redis host IP
gcloud redis instances describe swift-redis \
  --region=us-central1 \
  --format="value(host)"
```

### Step 3: Container Registry Setup

```bash
# 3.1 Create Artifact Registry repository
gcloud artifacts repositories create swift-platform \
  --repository-format=docker \
  --location=us-central1 \
  --description="SWIFT Platform Docker images"

# 3.2 Configure Docker authentication
gcloud auth configure-docker us-central1-docker.pkg.dev
```

### Step 4: Build and Push Docker Images

Create production `Dockerfile`:

```dockerfile
# Dockerfile.prod
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 swift && chown -R swift:swift /app
USER swift

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:7860/health || exit 1

# Expose port
EXPOSE 7860

# Run application
CMD ["python", "main.py"]
```

Build and push:

```bash
# Build production image
docker build -f Dockerfile.prod -t swift-platform:latest .

# Tag for Artifact Registry
docker tag swift-platform:latest \
  us-central1-docker.pkg.dev/swift-medical-platform/swift-platform/swift:latest

# Push to registry
docker push \
  us-central1-docker.pkg.dev/swift-medical-platform/swift-platform/swift:latest
```

### Step 5: Deploy to Google Kubernetes Engine (GKE)

#### 5.1 Create GKE Cluster

```bash
# Create cluster
gcloud container clusters create swift-cluster \
  --zone=us-central1-a \
  --num-nodes=3 \
  --node-locations=us-central1-a,us-central1-b \
  --machine-type=n2-standard-4 \
  --enable-autoscaling \
  --min-nodes=2 \
  --max-nodes=10 \
  --enable-autorepair \
  --enable-autoupgrade \
  --maintenance-window-start=2024-01-01T00:00:00Z \
  --maintenance-window-duration=4h \
  --maintenance-window-recurrence="FREQ=WEEKLY;BYDAY=SU"

# Get credentials
gcloud container clusters get-credentials swift-cluster \
  --zone=us-central1-a
```

#### 5.2 Create Kubernetes Manifests

Create `k8s/` directory with the following files:

**k8s/namespace.yaml**:
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: swift-platform
```

**k8s/configmap.yaml**:
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: swift-config
  namespace: swift-platform
data:
  ENVIRONMENT: "production"
  LOG_LEVEL: "INFO"
  MODEL_NAME: "gemini-pro-2.5"
  MAX_TOKENS: "4096"
  TEMPERATURE: "0.7"
```

**k8s/secret.yaml**:
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: swift-secrets
  namespace: swift-platform
type: Opaque
stringData:
  GEMINI_API_KEY: "your_gemini_api_key"
  PUBMED_API_KEY: "your_pubmed_api_key"
  DATABASE_URL: "postgresql://swift_user:password@cloud-sql-proxy:5432/swift_db"
  REDIS_URL: "redis://redis-host:6379"
  SECRET_KEY: "your_production_secret_key"
```

**k8s/deployment.yaml**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: swift-platform
  namespace: swift-platform
spec:
  replicas: 3
  selector:
    matchLabels:
      app: swift-platform
  template:
    metadata:
      labels:
        app: swift-platform
    spec:
      containers:
      - name: swift-app
        image: us-central1-docker.pkg.dev/swift-medical-platform/swift-platform/swift:latest
        ports:
        - containerPort: 7860
        resources:
          requests:
            memory: "4Gi"
            cpu: "2"
          limits:
            memory: "8Gi"
            cpu: "4"
        envFrom:
        - configMapRef:
            name: swift-config
        - secretRef:
            name: swift-secrets
        livenessProbe:
          httpGet:
            path: /health
            port: 7860
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 7860
          initialDelaySeconds: 10
          periodSeconds: 5
        volumeMounts:
        - name: datasets
          mountPath: /app/datasets
          readOnly: true
      
      # Cloud SQL Proxy sidecar
      - name: cloud-sql-proxy
        image: gcr.io/cloudsql-docker/gce-proxy:latest
        command:
        - "/cloud_sql_proxy"
        - "-instances=swift-medical-platform:us-central1:swift-postgres=tcp:5432"
        securityContext:
          runAsNonRoot: true
        resources:
          requests:
            memory: "256Mi"
            cpu: "0.1"
      
      volumes:
      - name: datasets
        persistentVolumeClaim:
          claimName: datasets-pvc
```

**k8s/service.yaml**:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: swift-service
  namespace: swift-platform
spec:
  type: LoadBalancer
  selector:
    app: swift-platform
  ports:
  - port: 80
    targetPort: 7860
    protocol: TCP
```

**k8s/hpa.yaml** (Horizontal Pod Autoscaler):
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: swift-hpa
  namespace: swift-platform
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: swift-platform
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

**k8s/pvc.yaml** (Persistent Volume Claim):
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: datasets-pvc
  namespace: swift-platform
spec:
  accessModes:
  - ReadOnlyMany
  resources:
    requests:
      storage: 500Gi
  storageClassName: standard-rwo
```

#### 5.3 Deploy to Kubernetes

```bash
# Apply all manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml

# Check deployment status
kubectl get pods -n swift-platform
kubectl get svc -n swift-platform

# Get external IP
kubectl get service swift-service -n swift-platform \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
```

### Step 6: Setup Cloud CDN and Load Balancing

```bash
# 6.1 Reserve static IP
gcloud compute addresses create swift-platform-ip \
  --global

# 6.2 Create backend service
gcloud compute backend-services create swift-backend \
  --protocol=HTTP \
  --port-name=http \
  --health-checks=swift-health-check \
  --global

# 6.3 Create URL map
gcloud compute url-maps create swift-url-map \
  --default-service=swift-backend

# 6.4 Create HTTPS proxy
gcloud compute target-https-proxies create swift-https-proxy \
  --url-map=swift-url-map \
  --ssl-certificates=swift-ssl-cert

# 6.5 Create forwarding rule
gcloud compute forwarding-rules create swift-forwarding-rule \
  --address=swift-platform-ip \
  --global \
  --target-https-proxy=swift-https-proxy \
  --ports=443
```

### Step 7: Configure Cloud Monitoring

```bash
# 7.1 Create monitoring workspace
gcloud monitoring workspaces create \
  --display-name="SWIFT Platform Monitoring"

# 7.2 Create uptime checks
gcloud monitoring uptime-checks create swift-health \
  --display-name="SWIFT Health Check" \
  --resource-type=uptime-url \
  --monitored-resource="{'type':'uptime_url','labels':{'host':'your-domain.com'}}" \
  --check-interval=60s \
  --timeout=10s

# 7.3 Create alerting policy
gcloud alpha monitoring policies create \
  --notification-channels=YOUR_CHANNEL_ID \
  --display-name="SWIFT High Error Rate" \
  --condition-name="Error rate > 1%" \
  --condition-expression='
    resource.type="k8s_container"
    AND metric.type="logging.googleapis.com/user/error_rate"
    AND metric.value > 0.01'
```

### Step 8: Setup CI/CD Pipeline

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to GCP

on:
  push:
    branches: [main]
  workflow_dispatch:

env:
  PROJECT_ID: swift-medical-platform
  REGION: us-central1
  REPOSITORY: swift-platform
  IMAGE: swift

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest tests/unit/ -v --cov
    
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Authenticate to Google Cloud
      uses: google-github-actions/auth@v1
      with:
        credentials_json: ${{ secrets.GCP_SA_KEY }}
    
    - name: Set up Cloud SDK
      uses: google-github-actions/setup-gcloud@v1
    
    - name: Configure Docker
      run: |
        gcloud auth configure-docker ${{ env.REGION }}-docker.pkg.dev
    
    - name: Build and Push Docker image
      run: |
        docker build -f Dockerfile.prod -t ${{ env.REGION }}-docker.pkg.dev/${{ env.PROJECT_ID }}/${{ env.REPOSITORY }}/${{ env.IMAGE }}:${{ github.sha }} .
        docker push ${{ env.REGION }}-docker.pkg.dev/${{ env.PROJECT_ID }}/${{ env.REPOSITORY }}/${{ env.IMAGE }}:${{ github.sha }}
    
    - name: Deploy to GKE
      run: |
        gcloud container clusters get-credentials swift-cluster --zone=${{ env.REGION }}-a
        kubectl set image deployment/swift-platform swift-app=${{ env.REGION }}-docker.pkg.dev/${{ env.PROJECT_ID }}/${{ env.REPOSITORY }}/${{ env.IMAGE }}:${{ github.sha }} -n swift-platform
        kubectl rollout status deployment/swift-platform -n swift-platform
```

---

## 📊 Monitoring & Maintenance

### Health Check Endpoints

```python
# web/health.py
from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

app = FastAPI()

@app.get("/health")
async def health_check():
    """Liveness probe endpoint"""
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"status": "healthy"}
    )

@app.get("/ready")
async def readiness_check():
    """Readiness probe endpoint"""
    # Check database connection
    db_ready = await check_database()
    # Check Redis connection
    redis_ready = await check_redis()
    # Check model loading
    models_ready = await check_models()
    
    if all([db_ready, redis_ready, models_ready]):
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ready"}
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not ready"}
        )
```

### Monitoring Dashboard

Create custom dashboard in Cloud Console:

```yaml
# monitoring/dashboard.yaml
displayName: SWIFT Platform Dashboard
dashboardFilters: []
gridLayout:
  widgets:
  - title: Request Rate
    xyChart:
      dataSets:
      - timeSeriesQuery:
          timeSeriesFilter:
            filter: metric.type="loadbalancing.googleapis.com/https/request_count"
  
  - title: Error Rate
    xyChart:
      dataSets:
      - timeSeriesQuery:
          timeSeriesFilter:
            filter: metric.type="logging.googleapis.com/user/error_count"
  
  - title: Latency P95
    xyChart:
      dataSets:
      - timeSeriesQuery:
          timeSeriesFilter:
            filter: metric.type="loadbalancing.googleapis.com/https/total_latencies"
  
  - title: CPU Utilization
    xyChart:
      dataSets:
      - timeSeriesQuery:
          timeSeriesFilter:
            filter: metric.type="kubernetes.io/container/cpu/core_usage_time"
  
  - title: Memory Usage
    xyChart:
      dataSets:
      - timeSeriesQuery:
          timeSeriesFilter:
            filter: metric.type="kubernetes.io/container/memory/used_bytes"
```

### Logging Configuration

```python
# config/logging.py
import logging
from google.cloud import logging as cloud_logging

def setup_logging():
    """Configure structured logging for GCP"""
    if os.getenv('ENVIRONMENT') == 'production':
        # Use Cloud Logging in production
        client = cloud_logging.Client()
        client.setup_logging()
    else:
        # Use local logging in development
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    # Create logger
    logger = logging.getLogger('swift-platform')
    
    # Add request ID to all logs
    class RequestIdFilter(logging.Filter):
        def filter(self, record):
            record.request_id = get_request_id()
            return True
    
    logger.addFilter(RequestIdFilter())
    return logger
```

---

## 🔧 Troubleshooting

### Common Issues and Solutions

#### Issue 1: Pod CrashLoopBackOff
```bash
# Check pod logs
kubectl logs -n swift-platform deployment/swift-platform --previous

# Common causes:
# - Missing environment variables
# - Database connection failure
# - Insufficient memory

# Solution:
kubectl describe pod <pod-name> -n swift-platform
# Fix configuration and redeploy
```

#### Issue 2: Slow Response Times
```bash
# Check resource utilization
kubectl top pods -n swift-platform
kubectl top nodes

# Scale up if needed
kubectl scale deployment swift-platform --replicas=5 -n swift-platform

# Or adjust HPA
kubectl edit hpa swift-hpa -n swift-platform
```

#### Issue 3: Database Connection Issues
```bash
# Check Cloud SQL proxy
kubectl logs -n swift-platform deployment/swift-platform -c cloud-sql-proxy

# Verify connection string
kubectl get secret swift-secrets -n swift-platform -o yaml

# Test connection manually
kubectl run -it --rm debug --image=postgres:14 --restart=Never -- \
  psql postgresql://swift_user@localhost:5432/swift_db
```

#### Issue 4: Image Loading Failures
```bash
# Check persistent volume
kubectl describe pvc datasets-pvc -n swift-platform

# Verify dataset mounting
kubectl exec -it <pod-name> -n swift-platform -- ls -la /app/datasets

# Re-sync datasets if needed
gsutil -m rsync -r gs://swift-datasets/medicat /local/path/medicat
```

### Performance Optimization

```yaml
# Optimization checklist
Database:
  - Enable connection pooling
  - Optimize queries with EXPLAIN ANALYZE
  - Create appropriate indexes
  - Use read replicas for queries

Caching:
  - Implement Redis caching for frequent queries
  - Cache generated articles for 24 hours
  - Use CDN for static assets

Application:
  - Enable async processing
  - Implement request batching
  - Use connection pools
  - Optimize image loading

Infrastructure:
  - Use appropriate machine types
  - Enable autoscaling
  - Distribute across zones
  - Use SSD persistent disks
```

---

## 🔐 Security Considerations

### Security Best Practices

```yaml
API Security:
  - Use API keys with restrictions
  - Implement rate limiting
  - Enable CORS properly
  - Validate all inputs

Data Security:
  - Encrypt data at rest
  - Use TLS for all connections
  - Implement proper authentication
  - Regular security audits

Infrastructure Security:
  - Use least privilege IAM
  - Enable VPC Service Controls
  - Regular security patches
  - Network segmentation

Compliance:
  - HIPAA compliance for medical data
  - GDPR for EU users
  - Regular compliance audits
  - Data retention policies
```

### Secrets Management

```bash
# Use Google Secret Manager
gcloud secrets create gemini-api-key \
  --data-file=- <<< "your-api-key"

# Grant access to service account
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:swift-app@swift-medical-platform.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# Use in application
from google.cloud import secretmanager

def get_secret(secret_id):
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{PROJECT_ID}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("UTF-8")
```

---

## 💰 Cost Optimization

### Cost Breakdown Estimate

```yaml
Monthly Costs (Estimated):
  GKE Cluster (3 nodes, n2-standard-4): ~$400
  Cloud SQL (db-n1-standard-4): ~$250
  Memorystore Redis (5GB): ~$150
  Cloud Storage (500GB): ~$25
  Load Balancer: ~$25
  Network Egress (1TB): ~$120
  Monitoring & Logging: ~$50
  Total: ~$1,020/month
```

### Cost Optimization Strategies

```bash
# 1. Use preemptible nodes for non-critical workloads
gcloud container node-pools create preemptible-pool \
  --cluster=swift-cluster \
  --preemptible \
  --num-nodes=2

# 2. Enable cluster autoscaling
gcloud container clusters update swift-cluster \
  --enable-autoscaling \
  --min-nodes=1 \
  --max-nodes=10

# 3. Use committed use discounts
gcloud compute commitments create swift-commitment \
  --region=us-central1 \
  --resources=vcpu=16,memory=64GB \
  --plan=twelve-months

# 4. Implement intelligent caching
# Cache frequent queries and results

# 5. Use Cloud CDN for static content
gcloud compute backend-services update swift-backend \
  --enable-cdn \
  --cache-mode=CACHE_ALL_STATIC
```

---

## 📝 Deployment Checklist

### Pre-Deployment
- [ ] All tests passing locally
- [ ] Environment variables configured
- [ ] API keys secured
- [ ] Datasets uploaded to Cloud Storage
- [ ] Docker images built and tested
- [ ] Kubernetes manifests reviewed
- [ ] Security scan completed
- [ ] Cost estimates approved

### Deployment
- [ ] GCP project created and configured
- [ ] Required APIs enabled
- [ ] Cloud SQL instance running
- [ ] Redis instance running
- [ ] GKE cluster deployed
- [ ] Application deployed to GKE
- [ ] Load balancer configured
- [ ] SSL certificates installed

### Post-Deployment
- [ ] Health checks passing
- [ ] Monitoring configured
- [ ] Alerts set up
- [ ] Logging verified
- [ ] Performance benchmarks met
- [ ] Security scan completed
- [ ] Documentation updated
- [ ] Team trained on operations

---

## 🎯 Success Metrics

### Key Performance Indicators

```yaml
Availability:
  Target: 99.9% uptime
  Measurement: Cloud Monitoring uptime checks

Performance:
  Article Generation: < 60 seconds
  Concurrent Users: Support 100+
  Response Time: P95 < 2 seconds

Quality:
  Medical Accuracy: > 95%
  User Satisfaction: > 4.5/5
  Error Rate: < 1%

Scale:
  Daily Articles: 10,000+
  Storage: < 1TB
  Cost per Article: < $0.10
```

---

## 📚 Additional Resources

### Documentation
- [Google Cloud Documentation](https://cloud.google.com/docs)
- [Kubernetes Documentation](https://kubernetes.io/docs)
- [Docker Documentation](https://docs.docker.com)
- [Gradio Documentation](https://www.gradio.app/docs)

### Support
- GCP Support: https://cloud.google.com/support
- Community Forum: https://groups.google.com/g/swift-platform
- GitHub Issues: https://github.com/your-org/swift-platform/issues

### Related Projects
- AI-Researcher: https://github.com/HKUDS/AI-Researcher
- MediCat Dataset: https://github.com/allenai/medicat
- ROCO Dataset: https://github.com/razorx89/roco-dataset

---

## 🏁 Conclusion

This deployment guide provides comprehensive instructions for deploying the SWIFT platform from local development to production on Google Cloud Platform. Follow the steps sequentially, starting with local testing to ensure everything works before moving to cloud deployment.

Remember to:
1. **Test thoroughly** in local environment first
2. **Monitor costs** during cloud deployment
3. **Implement security** best practices
4. **Set up monitoring** before going live
5. **Document any customizations** for your team

For questions or issues, refer to the troubleshooting section or contact the development team.

---

**Happy Deploying! 🚀**

*Last Updated: January 2025*  
*Version: 1.0*  
*Maintained by: SWIFT Platform Team*