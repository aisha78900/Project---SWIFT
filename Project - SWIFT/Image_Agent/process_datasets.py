"""
Process Datasets Script for SWIFT Image Management
==================================================
Main script to process MediCat and ROCO datasets and build indexes

Author: SWIFT Development Team
Date: January 2025
"""

import asyncio
import argparse
import json
import logging
from pathlib import Path
from typing import Dict, Any
import sys
import time

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from image_agent import (
    SWIFTImageAgent,
    ImageSearchQuery,
    ImageModality,
    ImageSource
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# Processing Functions
# ============================================================================

async def process_datasets(config_path: str, datasets: list = None):
    """
    Process specified datasets
    
    Args:
        config_path: Path to configuration file
        datasets: List of datasets to process ['medicat', 'roco'] or None for all
    """
    
    # Load configuration
    logger.info(f"Loading configuration from: {config_path}")
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    # Initialize agent
    logger.info("Initializing SWIFT Image Agent...")
    agent = SWIFTImageAgent(config['datasets'])
    await agent.initialize()
    
    # Process datasets
    start_time = time.time()
    
    if datasets is None or 'medicat' in datasets:
        if config['datasets'].get('medicat_path'):
            logger.info("Processing MediCat dataset...")
            await agent.medicat_processor.process_dataset()
        else:
            logger.warning("MediCat path not configured")
            
    if datasets is None or 'roco' in datasets:
        if config['datasets'].get('roco_path'):
            logger.info("Processing ROCO dataset...")
            await agent.roco_processor.process_dataset()
        else:
            logger.warning("ROCO path not configured")
            
    # Build embeddings and indexes
    logger.info("Building embeddings and vector indexes...")
    await agent._build_embeddings()
    
    # Save indexes
    index_path = config['datasets'].get('index_path', 'swift_image_index')
    agent.vector_manager.save_index(index_path)
    
    elapsed_time = time.time() - start_time
    logger.info(f"Processing complete in {elapsed_time/3600:.2f} hours")
    
    # Generate statistics
    await generate_statistics(agent)

async def generate_statistics(agent: SWIFTImageAgent):
    """Generate and display dataset statistics"""
    
    logger.info("Generating dataset statistics...")
    
    stats = {
        'total_images': 0,
        'by_source': {},
        'by_modality': {},
        'quality_distribution': {
            '0-1': 0,
            '1-2': 0,
            '2-3': 0,
            '3-4': 0,
            '4-5': 0
        }
    }
    
    # Query all images for statistics
    query = ImageSearchQuery(
        text_query="",
        max_results=1000000  # Get all
    )
    
    images = await agent.db_manager.search_images(query)
    stats['total_images'] = len(images)
    
    for image in images:
        # By source
        source = image.source.value
        stats['by_source'][source] = stats['by_source'].get(source, 0) + 1
        
        # By modality
        modality = image.modality.value
        stats['by_modality'][modality] = stats['by_modality'].get(modality, 0) + 1
        
        # Quality distribution
        if image.quality_score <= 1:
            stats['quality_distribution']['0-1'] += 1
        elif image.quality_score <= 2:
            stats['quality_distribution']['1-2'] += 1
        elif image.quality_score <= 3:
            stats['quality_distribution']['2-3'] += 1
        elif image.quality_score <= 4:
            stats['quality_distribution']['3-4'] += 1
        else:
            stats['quality_distribution']['4-5'] += 1
            
    # Display statistics
    print("\n" + "="*60)
    print("DATASET STATISTICS")
    print("="*60)
    print(f"Total Images: {stats['total_images']:,}")
    
    print("\nBy Source:")
    for source, count in stats['by_source'].items():
        percentage = (count / stats['total_images']) * 100
        print(f"  {source}: {count:,} ({percentage:.1f}%)")
        
    print("\nBy Modality:")
    for modality, count in sorted(stats['by_modality'].items(), 
                                 key=lambda x: x[1], reverse=True)[:10]:
        percentage = (count / stats['total_images']) * 100
        print(f"  {modality}: {count:,} ({percentage:.1f}%)")
        
    print("\nQuality Score Distribution:")
    for range_key, count in stats['quality_distribution'].items():
        percentage = (count / stats['total_images']) * 100
        bar = '█' * int(percentage / 2)
        print(f"  {range_key}: {bar} {count:,} ({percentage:.1f}%)")
        
    # Save statistics to file
    stats_path = Path('dataset_statistics.json')
    with open(stats_path, 'w') as f:
        json.dump(stats, f, indent=2)
        
    logger.info(f"Statistics saved to: {stats_path}")

async def test_search(config_path: str):
    """Test image search functionality"""
    
    # Load configuration
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    # Initialize agent
    agent = SWIFTImageAgent(config['datasets'])
    await agent.initialize()
    
    # Test queries
    test_queries = [
        {
            'text': "chest x-ray showing pneumonia with consolidation",
            'modality': ImageModality.XRAY,
            'module': "SWIFT-R"
        },
        {
            'text': "MRI brain tumor glioblastoma",
            'modality': ImageModality.MRI,
            'module': "SWIFT-R"
        },
        {
            'text': "CT scan liver cirrhosis portal hypertension",
            'modality': ImageModality.CT,
            'module': "SWIFT-R"
        },
        {
            'text': "clinical management diabetes mellitus type 2",
            'modality': None,
            'module': "SWIFT-C"
        },
        {
            'text': "surgical procedure appendectomy",
            'modality': None,
            'module': "SWIFT-G"
        }
    ]
    
    print("\n" + "="*60)
    print("TESTING IMAGE SEARCH")
    print("="*60)
    
    for test in test_queries:
        print(f"\nQuery: {test['text']}")
        print(f"Module: {test['module']}")
        if test['modality']:
            print(f"Modality Filter: {test['modality'].value}")
            
        query = ImageSearchQuery(
            text_query=test['text'],
            modality_filter=test['modality'],
            max_results=3,
            swift_module=test['module'],
            min_quality_score=2.0
        )
        
        results = await agent.search_images(query)
        
        if results:
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. Score: {result.relevance_score:.3f}")
                print(f"     Source: {result.image.source.value}")
                print(f"     Modality: {result.image.modality.value}")
                print(f"     Caption: {result.image.caption[:80]}...")
                print(f"     Explanation: {result.explanation}")
        else:
            print("  No results found")
            
        print("-" * 40)

async def test_article_integration(config_path: str):
    """Test image selection for a sample article"""
    
    # Load configuration
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    # Initialize agent
    agent = SWIFTImageAgent(config['datasets'])
    await agent.initialize()
    
    # Sample article content
    sample_article = """
    # Pneumonia on Chest X-Ray
    ## SWIFT-R Radiology Practice Summary
    
    ## Quick Imaging Synopsis
    Pneumonia presents as airspace consolidation on chest radiography, typically 
    appearing as areas of increased opacity that obscure normal lung markings. 
    Most commonly affects lower lobes with air bronchograms visible in bacterial 
    pneumonia cases.
    
    ## Key Imaging Points
    • **Consolidation pattern**: Homogeneous opacity with air bronchograms [Level A]
    • **Lobar distribution**: Lower lobe predominance in 60-70% of cases [Level A]
    • **Silhouette sign**: Loss of cardiac or diaphragmatic borders indicates 
      adjacent consolidation [Level B]
    • **Air bronchograms**: Visible in 80% of bacterial pneumonia [Level A]
    • **Pleural effusion**: Present in 40% of hospitalized cases [Level B]
    
    ## Imaging Characteristics
    The classic appearance includes dense airspace opacification that may be 
    segmental or lobar in distribution. Air bronchograms are a key distinguishing 
    feature from other causes of opacity such as pleural effusion or masses.
    
    ## Differential Diagnosis
    Consider pulmonary edema, pulmonary hemorrhage, and lung cancer. Pulmonary 
    edema typically shows bilateral distribution with perihilar predominance, 
    while pneumonia is often unilateral and peripheral.
    """
    
    print("\n" + "="*60)
    print("TESTING ARTICLE IMAGE SELECTION")
    print("="*60)
    print("\nArticle: Pneumonia on Chest X-Ray")
    print("Module: SWIFT-R")
    
    # Select images for article
    selected_images = await agent.select_images_for_article(
        sample_article,
        swift_module="SWIFT-R",
        max_images=3
    )
    
    print(f"\nSelected {len(selected_images)} images:")
    
    for i, result in enumerate(selected_images, 1):
        print(f"\n{i}. Image Selection:")
        print(f"   Image ID: {result.image.image_id}")
        print(f"   Source: {result.image.source.value}")
        print(f"   Modality: {result.image.modality.value}")
        print(f"   Relevance: {result.relevance_score:.3f}")
        print(f"   Quality: {result.image.quality_score:.1f}/5.0")
        print(f"   Caption: {result.image.caption[:150]}...")
        print(f"   Reasoning: {result.explanation}")
        
        # Show how it would be embedded
        print(f"\n   Markdown Embedding:")
        print(f"   ![{result.image.caption[:50]}...]({result.image.file_path})")
        print(f"   *Figure {i}: {result.image.caption[:100]}...*")

async def rebuild_indexes(config_path: str):
    """Rebuild vector indexes from database"""
    
    # Load configuration
    with open(config_path, 'r') as f:
        config = json.load(f)
        
    # Initialize agent
    agent = SWIFTImageAgent(config['datasets'])
    await agent.initialize()
    
    logger.info("Rebuilding vector indexes...")
    
    # Build embeddings
    await agent._build_embeddings()
    
    # Save indexes
    index_path = config['datasets'].get('index_path', 'swift_image_index')
    agent.vector_manager.save_index(index_path)
    
    logger.info(f"Indexes rebuilt and saved to: {index_path}")

# ============================================================================
# Main Script
# ============================================================================

def main():
    """Main entry point"""
    
    parser = argparse.ArgumentParser(
        description='Process SWIFT Image Datasets'
    )
    
    parser.add_argument(
        '--config',
        default='datasets/config.json',
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '--action',
        choices=['process', 'test-search', 'test-article', 'rebuild-index', 'stats'],
        default='process',
        help='Action to perform'
    )
    
    parser.add_argument(
        '--datasets',
        nargs='+',
        choices=['medicat', 'roco'],
        help='Specific datasets to process'
    )
    
    args = parser.parse_args()
    
    # Check configuration exists
    if not Path(args.config).exists():
        logger.error(f"Configuration file not found: {args.config}")
        logger.error("Run setup_databases.py first to create configuration")
        sys.exit(1)
        
    # Run selected action
    if args.action == 'process':
        asyncio.run(process_datasets(args.config, args.datasets))
        
    elif args.action == 'test-search':
        asyncio.run(test_search(args.config))
        
    elif args.action == 'test-article':
        asyncio.run(test_article_integration(args.config))
        
    elif args.action == 'rebuild-index':
        asyncio.run(rebuild_indexes(args.config))
        
    elif args.action == 'stats':
        # Just generate statistics
        with open(args.config, 'r') as f:
            config = json.load(f)
        agent = SWIFTImageAgent(config['datasets'])
        asyncio.run(agent.initialize())
        asyncio.run(generate_statistics(agent))

if __name__ == "__main__":
    main()
