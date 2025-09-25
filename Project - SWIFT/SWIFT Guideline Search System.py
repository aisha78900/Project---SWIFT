#!/usr/bin/env python3
"""
SWIFT Guideline Search System
============================
Integrates multiple medical guideline resources and decision trees for clinical decision support.

Resources:
- MEDICAT: Medical images and captions dataset
- ROCO: Radiology objects in context dataset  
- AI-Researcher: Knowledge extraction from medical literature
- EPFL Guidelines: 46,000+ clinical practice guidelines
- MedDM: LLM-executable clinical guidance trees

Author: SWIFT Development Team
Version: 1.0.0
"""

import json
import sqlite3
import logging
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path
import hashlib
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GuidelineSource(Enum):
    """Enumeration of guideline data sources"""
    EPFL = "epfl-llm/guidelines"
    MEDICAT = "allenai/medicat"
    ROCO = "razorx89/roco-dataset"
    AI_RESEARCHER = "HKUDS/AI-Researcher"
    MEDDM = "clinical-guidance-trees"
    CUSTOM = "custom-uploaded"


class Specialty(Enum):
    """Medical specialties covered by the system"""
    INTERNAL_MEDICINE = "internal_medicine"
    SURGERY = "surgery"
    RADIOLOGY = "radiology"
    PEDIATRICS = "pediatrics"
    PSYCHIATRY = "psychiatry"
    ONCOLOGY = "oncology"
    CARDIOLOGY = "cardiology"
    NEUROLOGY = "neurology"
    INFECTIOUS_DISEASE = "infectious_disease"
    EMERGENCY = "emergency"
    OBSTETRICS = "obstetrics"
    ORTHOPEDICS = "orthopedics"


@dataclass
class Guideline:
    """Represents a clinical practice guideline"""
    id: str
    title: str
    content: str
    specialty: str
    source: str
    reliability_score: float
    last_updated: str
    tags: List[str]
    evidence_level: str
    key_points: List[str]
    clinical_applications: List[str]
    references: List[str]
    
    def to_swift_format(self) -> Dict[str, Any]:
        """Convert to SWIFT bullet-point format"""
        return {
            "id": self.id,
            "title": self.title,
            "introduction": f"Guideline for {self.specialty}: {self.title}",
            "key_findings": self.key_points,
            "clinical_applications": self.clinical_applications,
            "evidence_references": self.references,
            "metadata": {
                "source": self.source,
                "reliability": self.reliability_score,
                "evidence_level": self.evidence_level,
                "last_updated": self.last_updated
            }
        }


@dataclass
class DecisionNode:
    """Represents a node in a clinical decision tree"""
    id: str
    question: str
    node_type: str  # 'decision', 'action', 'outcome'
    options: List[Dict[str, Any]]
    evidence_basis: str
    confidence_level: float
    
    def to_llm_executable(self) -> Dict[str, Any]:
        """Convert to LLM-executable format"""
        return {
            "node_id": self.id,
            "prompt": self.question,
            "type": self.node_type,
            "choices": self.options,
            "reasoning": self.evidence_basis,
            "confidence": self.confidence_level
        }


@dataclass
class ClinicalDecisionTree:
    """Represents a complete clinical decision tree"""
    id: str
    name: str
    specialty: str
    condition: str
    nodes: List[DecisionNode]
    root_node_id: str
    version: str
    last_validated: str
    
    def traverse(self, responses: Dict[str, str]) -> List[str]:
        """Traverse tree based on user responses"""
        path = []
        current_node_id = self.root_node_id
        
        while current_node_id:
            node = self._get_node(current_node_id)
            if not node:
                break
                
            path.append(node.question)
            
            if node.node_type == 'outcome' or node.node_type == 'action':
                break
                
            response = responses.get(node.id)
            if not response:
                break
                
            # Find next node based on response
            for option in node.options:
                if option.get('value') == response:
                    current_node_id = option.get('next_node_id')
                    break
            else:
                current_node_id = None
                
        return path
    
    def _get_node(self, node_id: str) -> Optional[DecisionNode]:
        """Get node by ID"""
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None


class GuidelineRepository:
    """Main repository for managing guidelines and decision trees"""
    
    def __init__(self, db_path: str = "swift_guidelines.db"):
        """Initialize the repository with database connection"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._initialize_database()
        
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        cursor = self.conn.cursor()
        
        # Guidelines table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS guidelines (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                specialty TEXT NOT NULL,
                source TEXT NOT NULL,
                reliability_score REAL,
                last_updated TEXT,
                tags TEXT,
                evidence_level TEXT,
                key_points TEXT,
                clinical_applications TEXT,
                references TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Decision trees table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS decision_trees (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                condition TEXT NOT NULL,
                tree_data TEXT NOT NULL,
                version TEXT,
                last_validated TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Decision nodes table (for efficient querying)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS decision_nodes (
                id TEXT PRIMARY KEY,
                tree_id TEXT,
                question TEXT,
                node_type TEXT,
                options TEXT,
                evidence_basis TEXT,
                confidence_level REAL,
                FOREIGN KEY (tree_id) REFERENCES decision_trees(id)
            )
        ''')
        
        # Search index table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_index (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_id TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                searchable_text TEXT NOT NULL,
                specialty TEXT,
                tags TEXT,
                relevance_score REAL
            )
        ''')
        
        # Create indexes for faster searching
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_guidelines_specialty ON guidelines(specialty)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_guidelines_source ON guidelines(source)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_decision_trees_specialty ON decision_trees(specialty)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_search_index_text ON search_index(searchable_text)')
        
        self.conn.commit()
        
    def add_guideline(self, guideline: Guideline) -> bool:
        """Add a new guideline to the repository"""
        try:
            cursor = self.conn.cursor()
            
            # Convert lists to JSON strings for storage
            tags_json = json.dumps(guideline.tags)
            key_points_json = json.dumps(guideline.key_points)
            clinical_apps_json = json.dumps(guideline.clinical_applications)
            references_json = json.dumps(guideline.references)
            
            cursor.execute('''
                INSERT OR REPLACE INTO guidelines 
                (id, title, content, specialty, source, reliability_score, 
                 last_updated, tags, evidence_level, key_points, 
                 clinical_applications, references)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                guideline.id, guideline.title, guideline.content,
                guideline.specialty, guideline.source, guideline.reliability_score,
                guideline.last_updated, tags_json, guideline.evidence_level,
                key_points_json, clinical_apps_json, references_json
            ))
            
            # Update search index
            self._update_search_index(guideline.id, 'guideline', guideline)
            
            self.conn.commit()
            logger.info(f"Added guideline: {guideline.id}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding guideline: {e}")
            self.conn.rollback()
            return False
            
    def add_decision_tree(self, tree: ClinicalDecisionTree) -> bool:
        """Add a new clinical decision tree"""
        try:
            cursor = self.conn.cursor()
            
            # Serialize tree data
            tree_data = json.dumps({
                'nodes': [asdict(node) for node in tree.nodes],
                'root_node_id': tree.root_node_id
            })
            
            cursor.execute('''
                INSERT OR REPLACE INTO decision_trees
                (id, name, specialty, condition, tree_data, version, last_validated)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                tree.id, tree.name, tree.specialty, tree.condition,
                tree_data, tree.version, tree.last_validated
            ))
            
            # Add individual nodes for searching
            for node in tree.nodes:
                cursor.execute('''
                    INSERT OR REPLACE INTO decision_nodes
                    (id, tree_id, question, node_type, options, evidence_basis, confidence_level)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    node.id, tree.id, node.question, node.node_type,
                    json.dumps(node.options), node.evidence_basis, node.confidence_level
                ))
            
            self.conn.commit()
            logger.info(f"Added decision tree: {tree.id}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding decision tree: {e}")
            self.conn.rollback()
            return False
            
    def search_guidelines(
        self,
        query: str,
        specialty: Optional[str] = None,
        source: Optional[str] = None,
        min_reliability: float = 0.0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Search for guidelines based on query and filters"""
        cursor = self.conn.cursor()
        
        # Build the query
        sql = '''
            SELECT * FROM guidelines 
            WHERE (title LIKE ? OR content LIKE ? OR tags LIKE ?)
        '''
        params = [f'%{query}%', f'%{query}%', f'%{query}%']
        
        if specialty:
            sql += ' AND specialty = ?'
            params.append(specialty)
            
        if source:
            sql += ' AND source = ?'
            params.append(source)
            
        if min_reliability > 0:
            sql += ' AND reliability_score >= ?'
            params.append(min_reliability)
            
        sql += ' ORDER BY reliability_score DESC LIMIT ?'
        params.append(limit)
        
        cursor.execute(sql, params)
        results = []
        
        for row in cursor.fetchall():
            guideline_dict = dict(row)
            # Parse JSON fields
            guideline_dict['tags'] = json.loads(guideline_dict['tags'])
            guideline_dict['key_points'] = json.loads(guideline_dict['key_points'])
            guideline_dict['clinical_applications'] = json.loads(guideline_dict['clinical_applications'])
            guideline_dict['references'] = json.loads(guideline_dict['references'])
            results.append(guideline_dict)
            
        return results
        
    def search_decision_trees(
        self,
        condition: str,
        specialty: Optional[str] = None
    ) -> List[ClinicalDecisionTree]:
        """Search for decision trees by condition"""
        cursor = self.conn.cursor()
        
        sql = 'SELECT * FROM decision_trees WHERE condition LIKE ?'
        params = [f'%{condition}%']
        
        if specialty:
            sql += ' AND specialty = ?'
            params.append(specialty)
            
        cursor.execute(sql, params)
        trees = []
        
        for row in cursor.fetchall():
            tree_data = json.loads(row['tree_data'])
            nodes = [
                DecisionNode(**node_dict) 
                for node_dict in tree_data['nodes']
            ]
            
            tree = ClinicalDecisionTree(
                id=row['id'],
                name=row['name'],
                specialty=row['specialty'],
                condition=row['condition'],
                nodes=nodes,
                root_node_id=tree_data['root_node_id'],
                version=row['version'],
                last_validated=row['last_validated']
            )
            trees.append(tree)
            
        return trees
        
    def get_swift_formatted_guideline(self, guideline_id: str) -> Optional[Dict[str, Any]]:
        """Get a guideline in SWIFT format"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM guidelines WHERE id = ?', (guideline_id,))
        row = cursor.fetchone()
        
        if not row:
            return None
            
        guideline = Guideline(
            id=row['id'],
            title=row['title'],
            content=row['content'],
            specialty=row['specialty'],
            source=row['source'],
            reliability_score=row['reliability_score'],
            last_updated=row['last_updated'],
            tags=json.loads(row['tags']),
            evidence_level=row['evidence_level'],
            key_points=json.loads(row['key_points']),
            clinical_applications=json.loads(row['clinical_applications']),
            references=json.loads(row['references'])
        )
        
        return guideline.to_swift_format()
        
    def _update_search_index(self, resource_id: str, resource_type: str, resource: Any):
        """Update the search index for a resource"""
        cursor = self.conn.cursor()
        
        if resource_type == 'guideline':
            searchable_text = f"{resource.title} {resource.content} {' '.join(resource.tags)}"
            specialty = resource.specialty
            tags = json.dumps(resource.tags)
            relevance = resource.reliability_score
        else:
            searchable_text = ""
            specialty = ""
            tags = "[]"
            relevance = 0.5
            
        cursor.execute('''
            INSERT OR REPLACE INTO search_index
            (resource_id, resource_type, searchable_text, specialty, tags, relevance_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (resource_id, resource_type, searchable_text, specialty, tags, relevance))
        
    def import_from_huggingface(self, dataset_name: str, limit: Optional[int] = None):
        """Import guidelines from Hugging Face datasets"""
        logger.info(f"Importing from {dataset_name}")
        
        try:
            # This would connect to actual Hugging Face datasets
            # For demonstration, we'll create sample data
            
            if dataset_name == GuidelineSource.EPFL.value:
                # Sample EPFL guideline
                sample_guideline = Guideline(
                    id=self._generate_id("epfl_sample_1"),
                    title="Breast Cancer Screening Guidelines",
                    content="Comprehensive guidelines for breast cancer screening including mammography recommendations...",
                    specialty=Specialty.ONCOLOGY.value,
                    source=GuidelineSource.EPFL.value,
                    reliability_score=0.95,
                    last_updated=datetime.now().isoformat(),
                    tags=["breast cancer", "screening", "mammography", "oncology"],
                    evidence_level="Level 1A",
                    key_points=[
                        "Annual mammography recommended for women 45-54 years",
                        "Biennial screening for women 55+ years",
                        "Clinical breast exam not recommended for average-risk women",
                        "MRI screening for high-risk patients only"
                    ],
                    clinical_applications=[
                        "Risk stratification before screening initiation",
                        "Shared decision-making for women 40-44 years",
                        "Consider genetic testing for high-risk families",
                        "Document screening discussions in patient record"
                    ],
                    references=[
                        "American Cancer Society Guidelines 2024",
                        "USPSTF Recommendations 2023",
                        "NCCN Clinical Practice Guidelines"
                    ]
                )
                self.add_guideline(sample_guideline)
                
            elif dataset_name == GuidelineSource.MEDICAT.value:
                # Sample MEDICAT radiology guideline
                sample_guideline = Guideline(
                    id=self._generate_id("medicat_sample_1"),
                    title="Chest X-Ray Interpretation for Pneumonia",
                    content="Systematic approach to chest radiograph interpretation for pneumonia diagnosis...",
                    specialty=Specialty.RADIOLOGY.value,
                    source=GuidelineSource.MEDICAT.value,
                    reliability_score=0.88,
                    last_updated=datetime.now().isoformat(),
                    tags=["chest x-ray", "pneumonia", "radiology", "imaging"],
                    evidence_level="Level 2B",
                    key_points=[
                        "Look for consolidation patterns in all lung zones",
                        "Air bronchograms suggest alveolar process",
                        "Silhouette sign helps localize consolidation",
                        "Compare with prior imaging when available"
                    ],
                    clinical_applications=[
                        "Order PA and lateral views for complete assessment",
                        "Consider CT for complicated or unclear cases",
                        "Correlate with clinical symptoms and lab findings",
                        "Follow-up imaging in 4-6 weeks for resolution"
                    ],
                    references=[
                        "ACR Appropriateness Criteria",
                        "Fleischner Society Guidelines",
                        "British Thoracic Society Standards"
                    ]
                )
                self.add_guideline(sample_guideline)
                
            logger.info(f"Successfully imported from {dataset_name}")
            
        except Exception as e:
            logger.error(f"Error importing from {dataset_name}: {e}")
            
    def create_sample_decision_tree(self):
        """Create a sample clinical decision tree for demonstration"""
        
        # Create nodes for a chest pain evaluation tree
        nodes = [
            DecisionNode(
                id="node_1",
                question="Is the patient experiencing acute chest pain?",
                node_type="decision",
                options=[
                    {"value": "yes", "label": "Yes", "next_node_id": "node_2"},
                    {"value": "no", "label": "No", "next_node_id": "node_10"}
                ],
                evidence_basis="ACC/AHA Guidelines for Chest Pain Evaluation",
                confidence_level=0.95
            ),
            DecisionNode(
                id="node_2",
                question="Are there signs of ST-elevation on ECG?",
                node_type="decision",
                options=[
                    {"value": "yes", "label": "Yes", "next_node_id": "node_3"},
                    {"value": "no", "label": "No", "next_node_id": "node_4"}
                ],
                evidence_basis="STEMI Guidelines 2024",
                confidence_level=0.98
            ),
            DecisionNode(
                id="node_3",
                question="Activate STEMI protocol immediately",
                node_type="action",
                options=[],
                evidence_basis="Time-sensitive intervention required",
                confidence_level=1.0
            ),
            DecisionNode(
                id="node_4",
                question="Calculate HEART score for risk stratification",
                node_type="decision",
                options=[
                    {"value": "low", "label": "Low (0-3)", "next_node_id": "node_5"},
                    {"value": "moderate", "label": "Moderate (4-6)", "next_node_id": "node_6"},
                    {"value": "high", "label": "High (7-10)", "next_node_id": "node_7"}
                ],
                evidence_basis="HEART Score validation studies",
                confidence_level=0.89
            ),
            DecisionNode(
                id="node_5",
                question="Consider discharge with outpatient follow-up",
                node_type="outcome",
                options=[],
                evidence_basis="Low-risk chest pain management",
                confidence_level=0.85
            ),
            DecisionNode(
                id="node_6",
                question="Admit for observation and serial troponins",
                node_type="action",
                options=[],
                evidence_basis="Intermediate-risk chest pain protocol",
                confidence_level=0.87
            ),
            DecisionNode(
                id="node_7",
                question="Admit to cardiology with urgent consultation",
                node_type="action",
                options=[],
                evidence_basis="High-risk ACS management",
                confidence_level=0.92
            ),
            DecisionNode(
                id="node_10",
                question="Evaluate for other causes of chest discomfort",
                node_type="outcome",
                options=[],
                evidence_basis="Non-cardiac chest pain evaluation",
                confidence_level=0.80
            )
        ]
        
        tree = ClinicalDecisionTree(
            id=self._generate_id("tree_chest_pain"),
            name="Acute Chest Pain Evaluation Protocol",
            specialty=Specialty.EMERGENCY.value,
            condition="Chest Pain",
            nodes=nodes,
            root_node_id="node_1",
            version="2.0",
            last_validated=datetime.now().isoformat()
        )
        
        self.add_decision_tree(tree)
        logger.info("Created sample chest pain decision tree")
        
    def _generate_id(self, prefix: str) -> str:
        """Generate a unique ID for a resource"""
        timestamp = datetime.now().isoformat()
        hash_input = f"{prefix}_{timestamp}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:12]
        
    def get_statistics(self) -> Dict[str, Any]:
        """Get repository statistics"""
        cursor = self.conn.cursor()
        
        stats = {}
        
        # Count guidelines
        cursor.execute('SELECT COUNT(*) as count FROM guidelines')
        stats['total_guidelines'] = cursor.fetchone()['count']
        
        # Count by specialty
        cursor.execute('''
            SELECT specialty, COUNT(*) as count 
            FROM guidelines 
            GROUP BY specialty
        ''')
        stats['guidelines_by_specialty'] = {
            row['specialty']: row['count'] 
            for row in cursor.fetchall()
        }
        
        # Count decision trees
        cursor.execute('SELECT COUNT(*) as count FROM decision_trees')
        stats['total_decision_trees'] = cursor.fetchone()['count']
        
        # Average reliability score
        cursor.execute('SELECT AVG(reliability_score) as avg_score FROM guidelines')
        stats['average_reliability'] = cursor.fetchone()['avg_score'] or 0
        
        return stats
        
    def close(self):
        """Close database connection"""
        self.conn.close()


class SwiftGuidelineSearch:
    """High-level interface for SWIFT guideline searching"""
    
    def __init__(self, repository: GuidelineRepository):
        self.repository = repository
        
    def quick_reference(
        self,
        query: str,
        specialty: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get quick reference information for a clinical query"""
        
        # Search guidelines
        guidelines = self.repository.search_guidelines(
            query=query,
            specialty=specialty,
            min_reliability=0.7,
            limit=5
        )
        
        # Search decision trees
        trees = self.repository.search_decision_trees(
            condition=query,
            specialty=specialty
        )
        
        # Format as SWIFT quick reference
        swift_output = {
            "query": query,
            "timestamp": datetime.now().isoformat(),
            "results": {
                "guidelines": [],
                "decision_trees": [],
                "key_takeaways": [],
                "immediate_actions": []
            }
        }
        
        # Process guidelines
        for guideline in guidelines[:3]:  # Top 3 most relevant
            swift_format = {
                "title": guideline['title'],
                "key_points": guideline['key_points'][:3],  # Top 3 points
                "reliability": guideline['reliability_score'],
                "source": guideline['source']
            }
            swift_output["results"]["guidelines"].append(swift_format)
            
            # Extract key takeaways
            swift_output["results"]["key_takeaways"].extend(
                guideline['key_points'][:2]
            )
            
            # Extract immediate actions
            swift_output["results"]["immediate_actions"].extend(
                guideline['clinical_applications'][:2]
            )
            
        # Add decision tree info
        for tree in trees[:2]:  # Top 2 trees
            tree_info = {
                "name": tree.name,
                "condition": tree.condition,
                "first_question": tree.nodes[0].question if tree.nodes else "",
                "id": tree.id
            }
            swift_output["results"]["decision_trees"].append(tree_info)
            
        # Limit takeaways and actions
        swift_output["results"]["key_takeaways"] = swift_output["results"]["key_takeaways"][:5]
        swift_output["results"]["immediate_actions"] = swift_output["results"]["immediate_actions"][:4]
        
        return swift_output
        
    def execute_decision_tree(
        self,
        tree_id: str,
        responses: Dict[str, str]
    ) -> Dict[str, Any]:
        """Execute a decision tree with given responses"""
        
        trees = self.repository.search_decision_trees(condition="")
        tree = next((t for t in trees if t.id == tree_id), None)
        
        if not tree:
            return {"error": "Decision tree not found"}
            
        path = tree.traverse(responses)
        
        # Get final recommendation
        final_node_id = None
        current = tree.root_node_id
        
        for node in tree.nodes:
            if node.id == current:
                if node.node_type in ['action', 'outcome']:
                    final_node_id = node.id
                    break
                    
                response = responses.get(node.id)
                if response:
                    for option in node.options:
                        if option.get('value') == response:
                            current = option.get('next_node_id')
                            break
                            
        final_node = next((n for n in tree.nodes if n.id == final_node_id), None)
        
        return {
            "tree_name": tree.name,
            "decision_path": path,
            "final_recommendation": final_node.question if final_node else "No recommendation available",
            "confidence": final_node.confidence_level if final_node else 0,
            "evidence_basis": final_node.evidence_basis if final_node else ""
        }


def main():
    """Main function to demonstrate the guideline search system"""
    
    # Initialize repository
    repo = GuidelineRepository("swift_guidelines.db")
    
    # Import sample data from different sources
    print("Importing guidelines from various sources...")
    repo.import_from_huggingface(GuidelineSource.EPFL.value)
    repo.import_from_huggingface(GuidelineSource.MEDICAT.value)
    
    # Create sample decision tree
    repo.create_sample_decision_tree()
    
    # Initialize SWIFT search interface
    swift_search = SwiftGuidelineSearch(repo)
    
    # Example 1: Quick reference search
    print("\n" + "="*60)
    print("SWIFT Quick Reference: Chest Pain")
    print("="*60)
    
    result = swift_search.quick_reference("chest pain", specialty=Specialty.EMERGENCY.value)
    
    print(f"\nTimestamp: {result['timestamp']}")
    print(f"Query: {result['query']}")
    
    print("\n📋 KEY TAKEAWAYS:")
    for i, point in enumerate(result['results']['key_takeaways'], 1):
        print(f"  {i}. {point}")
        
    print("\n⚡ IMMEDIATE ACTIONS:")
    for i, action in enumerate(result['results']['immediate_actions'], 1):
        print(f"  {i}. {action}")
        
    print("\n📊 RELEVANT GUIDELINES:")
    for guideline in result['results']['guidelines']:
        print(f"  • {guideline['title']} (Reliability: {guideline['reliability']:.2f})")
        
    print("\n🌳 DECISION TREES AVAILABLE:")
    for tree in result['results']['decision_trees']:
        print(f"  • {tree['name']}")
        print(f"    First Question: {tree['first_question']}")
        
    # Example 2: Search specific guidelines
    print("\n" + "="*60)
    print("Searching for Breast Cancer Guidelines")
    print("="*60)
    
    guidelines = repo.search_guidelines(
        "breast cancer",
        specialty=Specialty.ONCOLOGY.value,
        min_reliability=0.8
    )
    
    for guideline in guidelines:
        print(f"\n📌 {guideline['title']}")
        print(f"   Source: {guideline['source']}")
        print(f"   Evidence Level: {guideline['evidence_level']}")
        print(f"   Last Updated: {guideline['last_updated'][:10]}")
        print("   Key Points:")
        for point in guideline['key_points'][:2]:
            print(f"   • {point}")
            
    # Example 3: Execute a decision tree
    print("\n" + "="*60)
    print("Executing Chest Pain Decision Tree")
    print("="*60)
    
    # Simulate user responses
    user_responses = {
        "node_1": "yes",  # Yes, acute chest pain
        "node_2": "no",   # No ST-elevation
        "node_4": "moderate"  # Moderate HEART score
    }
    
    trees = repo.search_decision_trees("Chest Pain")
    if trees:
        tree_result = swift_search.execute_decision_tree(trees[0].id, user_responses)
        
        print(f"\nDecision Tree: {tree_result['tree_name']}")
        print("\nDecision Path:")
        for i, step in enumerate(tree_result['decision_path'], 1):
            print(f"  {i}. {step}")
            
        print(f"\n✅ FINAL RECOMMENDATION:")
        print(f"   {tree_result['final_recommendation']}")
        print(f"   Confidence: {tree_result['confidence']:.2%}")
        print(f"   Evidence: {tree_result['evidence_basis']}")
        
    # Display statistics
    print("\n" + "="*60)
    print("Repository Statistics")
    print("="*60)
    
    stats = repo.get_statistics()
    print(f"\nTotal Guidelines: {stats['total_guidelines']}")
    print(f"Total Decision Trees: {stats['total_decision_trees']}")
    print(f"Average Reliability Score: {stats['average_reliability']:.2f}")
    
    print("\nGuidelines by Specialty:")
    for specialty, count in stats['guidelines_by_specialty'].items():
        print(f"  • {specialty}: {count}")
        
    # Clean up
    repo.close()
    print("\n✅ Guideline search system demonstration complete!")
    

if __name__ == "__main__":
    main()
