"""
Database Setup Script for SWIFT Image Management System
========================================================
Initializes local databases and downloads/processes MediCat and ROCO datasets

Author: SWIFT Development Team
Date: January 2025
"""

import os
import sys
import json
import wget
import zipfile
import tarfile
import shutil
import argparse
import logging
from pathlib import Path
from typing import Dict, Any
import subprocess

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# Dataset URLs and Configuration
# ============================================================================

DATASET_URLS = {
    'medicat': {
        'images': 'https://ai2-s2-medicat.s3.us-west-2.amazonaws.com/medicat_images.tar.gz',
        'annotations': 'https://ai2-s2-medicat.s3.us-west-2.amazonaws.com/medicat_annotations.tar.gz',
        'size_gb': 15.2,
        'description': 'MediCat: 217K medical images with captions and annotations'
    },
    'roco': {
        'train': 'https://zenodo.org/record/6448396/files/train_images.zip',
        'test': 'https://zenodo.org/record/6448396/files/test_images.zip',
        'validation': 'https://zenodo.org/record/6448396/files/validation_images.zip',
        'metadata': 'https://github.com/razorx89/roco-dataset/raw/master/data/train/radiology_train.csv',
        'size_gb': 8.5,
        'description': 'ROCO: 116K radiology images with UMLS concepts'
    }
}

# ============================================================================
# Setup Functions
# ============================================================================

class DatasetSetup:
    """Handles dataset download and setup"""
    
    def __init__(self, base_dir: str = './datasets'):
        """
        Initialize dataset setup
        
        Args:
            base_dir: Base directory for datasets
        """
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        self.medicat_dir = self.base_dir / 'medicat'
        self.roco_dir = self.base_dir / 'roco'
        
    def check_disk_space(self, required_gb: float) -> bool:
        """Check if enough disk space is available"""
        
        import shutil
        stat = shutil.disk_usage(self.base_dir)
        available_gb = stat.free / (1024**3)
        
        if available_gb < required_gb:
            logger.error(f"Insufficient disk space. Required: {required_gb}GB, Available: {available_gb:.2f}GB")
            return False
            
        logger.info(f"Disk space check passed. Available: {available_gb:.2f}GB")
        return True
        
    def download_file(self, url: str, dest_path: Path, description: str = ""):
        """Download file with progress bar"""
        
        logger.info(f"Downloading {description or url}...")
        
        try:
            wget.download(url, str(dest_path))
            print()  # New line after progress bar
            logger.info(f"Downloaded to {dest_path}")
            return True
        except Exception as e:
            logger.error(f"Download failed: {e}")
            return False
            
    def extract_archive(self, archive_path: Path, dest_dir: Path):
        """Extract tar.gz or zip archive"""
        
        logger.info(f"Extracting {archive_path.name}...")
        
        if archive_path.suffix == '.gz':
            with tarfile.open(archive_path, 'r:gz') as tar:
                tar.extractall(dest_dir)
        elif archive_path.suffix == '.zip':
            with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                zip_ref.extractall(dest_dir)
        else:
            logger.error(f"Unknown archive format: {archive_path.suffix}")
            return False
            
        logger.info(f"Extracted to {dest_dir}")
        return True
        
    def setup_medicat(self, force_download: bool = False) -> bool:
        """Download and setup MediCat dataset"""
        
        logger.info("="*60)
        logger.info("Setting up MediCat dataset...")
        logger.info("="*60)
        
        # Check if already exists
        if self.medicat_dir.exists() and not force_download:
            logger.info("MediCat dataset already exists. Use --force to re-download.")
            return True
            
        # Check disk space
        if not self.check_disk_space(DATASET_URLS['medicat']['size_gb'] * 1.5):
            return False
            
        # Create directory
        self.medicat_dir.mkdir(parents=True, exist_ok=True)
        
        # Download images
        images_archive = self.medicat_dir / 'medicat_images.tar.gz'
        if not images_archive.exists() or force_download:
            if not self.download_file(
                DATASET_URLS['medicat']['images'],
                images_archive,
                "MediCat images"
            ):
                return False
                
        # Extract images
        images_dir = self.medicat_dir / 'images'
        if not images_dir.exists() or force_download:
            if not self.extract_archive(images_archive, self.medicat_dir):
                return False
                
        # Download annotations
        annotations_archive = self.medicat_dir / 'medicat_annotations.tar.gz'
        if not annotations_archive.exists() or force_download:
            if not self.download_file(
                DATASET_URLS['medicat']['annotations'],
                annotations_archive,
                "MediCat annotations"
            ):
                return False
                
        # Extract annotations
        annotations_dir = self.medicat_dir / 'annotations'
        if not annotations_dir.exists() or force_download:
            if not self.extract_archive(annotations_archive, self.medicat_dir):
                return False
                
        # Clean up archives (optional)
        if images_archive.exists():
            logger.info("Removing archive files to save space...")
            images_archive.unlink()
            annotations_archive.unlink()
            
        logger.info("✓ MediCat dataset setup complete!")
        return True
        
    def setup_roco(self, force_download: bool = False) -> bool:
        """Download and setup ROCO dataset"""
        
        logger.info("="*60)
        logger.info("Setting up ROCO dataset...")
        logger.info("="*60)
        
        # Check if already exists
        if self.roco_dir.exists() and not force_download:
            logger.info("ROCO dataset already exists. Use --force to re-download.")
            return True
            
        # Check disk space
        if not self.check_disk_space(DATASET_URLS['roco']['size_gb'] * 1.5):
            return False
            
        # Create directory structure
        self.roco_dir.mkdir(parents=True, exist_ok=True)
        
        # Download each split
        for split in ['train', 'test', 'validation']:
            split_dir = self.roco_dir / split
            split_dir.mkdir(exist_ok=True)
            
            # Download images
            if split in DATASET_URLS['roco']:
                archive_path = split_dir / f'{split}_images.zip'
                
                if not archive_path.exists() or force_download:
                    if not self.download_file(
                        DATASET_URLS['roco'][split],
                        archive_path,
                        f"ROCO {split} images"
                    ):
                        logger.warning(f"Failed to download {split} images")
                        continue
                        
                # Extract
                images_dir = split_dir / 'images'
                if not images_dir.exists() or force_download:
                    if not self.extract_archive(archive_path, split_dir):
                        logger.warning(f"Failed to extract {split} images")
                        continue
                        
                # Clean up archive
                if archive_path.exists():
                    archive_path.unlink()
                    
        # Download metadata files
        logger.info("Downloading ROCO metadata files...")
        
        # Note: You'll need to manually download or generate these CSV files
        # from the ROCO repository as they may not have direct download links
        
        metadata_info = """
        Please download the following metadata files manually from:
        https://github.com/razorx89/roco-dataset
        
        Required files:
        - train/radiology_train.csv
        - test/radiology_test.csv  
        - validation/radiology_validation.csv
        
        Place them in the respective directories under: {self.roco_dir}
        """
        
        logger.info(metadata_info)
        
        logger.info("✓ ROCO dataset setup complete!")
        return True
        
    def create_sample_config(self) -> Dict[str, Any]:
        """Create sample configuration file"""
        
        config = {
            'database': {
                'type': 'sqlite',  # or 'postgresql'
                'sqlite_path': str(self.base_dir / 'swift_images.db'),
                'postgres_config': {
                    'host': 'localhost',
                    'port': 5432,
                    'database': 'swift_images',
                    'user': 'swift_user',
                    'password': 'your_password'
                }
            },
            'datasets': {
                'medicat_path': str(self.medicat_dir),
                'roco_path': str(self.roco_dir)
            },
            'embeddings': {
                'model': 'allenai/scibert_scivocab_uncased',
                'clip_model': 'openai/clip-vit-base-patch32',
                'dimension': 768,
                'device': 'cuda'  # or 'cpu'
            },
            'processing': {
                'batch_size': 100,
                'num_workers': 4,
                'cache_embeddings': True
            },
            'api_keys': {
                'gemini_api_key': 'your-gemini-api-key',
                'pubmed_api_key': 'your-pubmed-api-key'
            }
        }
        
        config_path = self.base_dir / 'config.json'
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
            
        logger.info(f"Created sample configuration at: {config_path}")
        return config

# ============================================================================
# Database Setup
# ============================================================================

class DatabaseSetup:
    """Setup PostgreSQL or SQLite database"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize database setup
        
        Args:
            config: Database configuration
        """
        self.config = config
        self.db_type = config.get('type', 'sqlite')
        
    def setup_sqlite(self) -> bool:
        """Setup SQLite database"""
        
        logger.info("Setting up SQLite database...")
        
        db_path = Path(self.config.get('sqlite_path', 'swift_images.db'))
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Database will be created automatically by the image agent
        logger.info(f"SQLite database will be created at: {db_path}")
        
        return True
        
    def setup_postgresql(self) -> bool:
        """Setup PostgreSQL database"""
        
        logger.info("Setting up PostgreSQL database...")
        
        pg_config = self.config.get('postgres_config', {})
        
        # Check if PostgreSQL is installed
        try:
            result = subprocess.run(['psql', '--version'], capture_output=True, text=True)
            logger.info(f"PostgreSQL version: {result.stdout.strip()}")
        except FileNotFoundError:
            logger.error("PostgreSQL not found. Please install PostgreSQL first.")
            return False
            
        # Create database and user (requires admin privileges)
        create_script = f"""
        -- Create user if not exists
        DO
        $$
        BEGIN
           IF NOT EXISTS (
              SELECT FROM pg_catalog.pg_user
              WHERE usename = '{pg_config['user']}') THEN
              
              CREATE USER {pg_config['user']} WITH PASSWORD '{pg_config['password']}';
           END IF;
        END
        $$;
        
        -- Create database if not exists
        SELECT 'CREATE DATABASE {pg_config['database']}'
        WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '{pg_config['database']}')\\gexec
        
        -- Grant privileges
        GRANT ALL PRIVILEGES ON DATABASE {pg_config['database']} TO {pg_config['user']};
        
        -- Install required extensions
        \\c {pg_config['database']}
        CREATE EXTENSION IF NOT EXISTS vector;  -- For pgvector
        CREATE EXTENSION IF NOT EXISTS pg_trgm; -- For text search
        """
        
        script_path = Path('setup_postgres.sql')
        with open(script_path, 'w') as f:
            f.write(create_script)
            
        logger.info("PostgreSQL setup script created at: setup_postgres.sql")
        logger.info("Run the following command as PostgreSQL admin:")
        logger.info(f"  psql -U postgres -f setup_postgres.sql")
        
        return True
        
    def setup(self) -> bool:
        """Setup database based on configuration"""
        
        if self.db_type == 'sqlite':
            return self.setup_sqlite()
        elif self.db_type == 'postgresql':
            return self.setup_postgresql()
        else:
            logger.error(f"Unknown database type: {self.db_type}")
            return False

# ============================================================================
# Requirements Installation
# ============================================================================

def install_requirements():
    """Install Python requirements"""
    
    requirements = """
# Core dependencies
torch>=2.0.0
torchvision>=0.15.0
numpy>=1.24.0
pandas>=2.0.0
Pillow>=10.0.0
tqdm>=4.65.0

# Database
sqlalchemy>=2.0.0
aiosqlite>=0.19.0
asyncpg>=0.28.0  # For PostgreSQL
psycopg2-binary>=2.9.0  # For PostgreSQL

# NLP and Medical
spacy>=3.5.0
scispacy>=0.5.0
sentence-transformers>=2.2.0
transformers>=4.30.0

# Vector search
faiss-cpu>=1.7.4  # Use faiss-gpu for GPU support

# Image processing
opencv-python>=4.8.0
scikit-image>=0.21.0

# Web and async
aiohttp>=3.8.0
aiofiles>=23.0.0
wget>=3.2

# Utilities
python-dotenv>=1.0.0
pyyaml>=6.0
jsonschema>=4.0.0
"""
    
    req_path = Path('requirements.txt')
    with open(req_path, 'w') as f:
        f.write(requirements)
        
    logger.info(f"Created requirements.txt at: {req_path}")
    logger.info("Install with: pip install -r requirements.txt")
    
    # Also create a setup script for spaCy models
    spacy_setup = """
#!/bin/bash
# Install spaCy medical models

echo "Installing spaCy models..."

# Core scientific model
python -m spacy download en_core_sci_md

# UMLS linker
pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.0/en_ner_bc5cdr_md-0.5.0.tar.gz

# Optional: larger models for better accuracy
# python -m spacy download en_core_sci_lg
# pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.0/en_ner_bionlp13cg_md-0.5.0.tar.gz

echo "spaCy models installed successfully!"
"""
    
    spacy_path = Path('setup_spacy.sh')
    with open(spacy_path, 'w') as f:
        f.write(spacy_setup)
        
    # Make executable
    os.chmod(spacy_path, 0o755)
    
    logger.info(f"Created spaCy setup script at: {spacy_path}")
    logger.info("Run with: ./setup_spacy.sh")

# ============================================================================
# Docker Setup
# ============================================================================

def create_docker_setup():
    """Create Docker configuration files"""
    
    dockerfile = """
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    wget \\
    git \\
    gcc \\
    g++ \\
    postgresql-client \\
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install spaCy models
RUN python -m spacy download en_core_sci_md

# Copy application code
COPY . .

# Create directories for datasets
RUN mkdir -p /data/datasets /data/indexes /data/database

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DATASETS_DIR=/data/datasets
ENV DATABASE_DIR=/data/database
ENV INDEX_DIR=/data/indexes

# Expose port for API
EXPOSE 8000

# Run the application
CMD ["python", "main.py"]
"""
    
    docker_compose = """
version: '3.8'

services:
  swift-images:
    build: .
    container_name: swift-image-agent
    volumes:
      - ./datasets:/data/datasets
      - ./database:/data/database
      - ./indexes:/data/indexes
    environment:
      - DATABASE_TYPE=postgresql
      - POSTGRES_HOST=postgres
      - POSTGRES_PORT=5432
      - POSTGRES_DB=swift_images
      - POSTGRES_USER=swift_user
      - POSTGRES_PASSWORD=swift_password
    depends_on:
      - postgres
    ports:
      - "8000:8000"
      
  postgres:
    image: ankane/pgvector:latest
    container_name: swift-postgres
    environment:
      - POSTGRES_DB=swift_images
      - POSTGRES_USER=swift_user
      - POSTGRES_PASSWORD=swift_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
"""
    
    # Create Dockerfile
    with open('Dockerfile', 'w') as f:
        f.write(dockerfile)
        
    # Create docker-compose.yml
    with open('docker-compose.yml', 'w') as f:
        f.write(docker_compose)
        
    logger.info("Created Docker configuration files")
    logger.info("Build with: docker-compose build")
    logger.info("Run with: docker-compose up")

# ============================================================================
# Main Setup Script
# ============================================================================

def main():
    """Main setup function"""
    
    parser = argparse.ArgumentParser(
        description='Setup SWIFT Image Management System'
    )
    parser.add_argument(
        '--datasets-dir',
        default='./datasets',
        help='Directory for datasets'
    )
    parser.add_argument(
        '--medicat',
        action='store_true',
        help='Setup MediCat dataset'
    )
    parser.add_argument(
        '--roco',
        action='store_true',
        help='Setup ROCO dataset'
    )
    parser.add_argument(
        '--database',
        choices=['sqlite', 'postgresql'],
        default='sqlite',
        help='Database type to setup'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Force re-download of datasets'
    )
    parser.add_argument(
        '--docker',
        action='store_true',
        help='Create Docker configuration'
    )
    parser.add_argument(
        '--requirements',
        action='store_true',
        help='Create requirements.txt'
    )
    
    args = parser.parse_args()
    
    # Header
    print("="*60)
    print("SWIFT Image Management System Setup")
    print("="*60)
    print()
    
    # Create requirements if requested
    if args.requirements:
        install_requirements()
        print()
        
    # Create Docker config if requested
    if args.docker:
        create_docker_setup()
        print()
        
    # Setup datasets
    dataset_setup = DatasetSetup(args.datasets_dir)
    
    # Setup MediCat
    if args.medicat:
        if not dataset_setup.setup_medicat(args.force):
            logger.error("MediCat setup failed")
            sys.exit(1)
            
    # Setup ROCO
    if args.roco:
        if not dataset_setup.setup_roco(args.force):
            logger.error("ROCO setup failed")
            sys.exit(1)
            
    # Create configuration
    config = dataset_setup.create_sample_config()
    
    # Setup database
    db_setup = DatabaseSetup(config['database'])
    if not db_setup.setup():
        logger.error("Database setup failed")
        sys.exit(1)
        
    # Summary
    print()
    print("="*60)
    print("Setup Complete!")
    print("="*60)
    print()
    print("Next steps:")
    print("1. Install Python requirements:")
    print("   pip install -r requirements.txt")
    print()
    print("2. Install spaCy models:")
    print("   ./setup_spacy.sh")
    print()
    print("3. Edit configuration file:")
    print(f"   {args.datasets_dir}/config.json")
    print()
    print("4. Initialize the image database:")
    print("   python -c \"from image_agent import *; asyncio.run(main())\"")
    print()
    print("5. Process datasets (this will take several hours):")
    print("   python process_datasets.py")
    print()
    
    if args.docker:
        print("Or use Docker:")
        print("   docker-compose up")
        print()

if __name__ == "__main__":
    main()
