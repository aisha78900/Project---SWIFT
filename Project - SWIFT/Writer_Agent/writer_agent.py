"""
SWIFT Writer Agent - Content Generation for Medical Knowledge Distillation
Author: SWIFT Development Team
Version: 1.0
License: MIT

This module handles the generation of SWIFT-formatted medical content across three modules:
- SWIFT-C: Clinical Practice
- SWIFT-G: Guidelines and Protocols  
- SWIFT-R: Radiology Practice

References:
- AI-Researcher Framework: https://github.com/HKUDS/AI-Researcher
- MediCat Dataset: https://github.com/allenai/medicat
- ROCO Dataset: https://github.com/razorx89/roco-dataset
"""

import asyncio
import json
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import google.generativeai as genai
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ===============================
# Data Models and Enums
# ===============================

class ModuleType(Enum):
    """SWIFT module types"""
    CLINICAL = "SWIFT-C"
    GUIDELINES = "SWIFT-G"
    RADIOLOGY = "SWIFT-R"


class EvidenceLevel(Enum):
    """Evidence level classification"""
    LEVEL_A = "Level A"  # Meta-analyses, systematic reviews, guidelines
    LEVEL_B = "Level B"  # RCTs, large observational studies
    LEVEL_C = "Level C"  # Single-center studies, expert consensus
    LEVEL_D = "Level D"  # Case series, expert opinion


@dataclass
class BulletPoint:
    """Structured bullet point with evidence"""
    content: str
    evidence_level: EvidenceLevel
    source_references: List[str] = field(default_factory=list)
    word_count: int = 0
    
    def __post_init__(self):
        self.word_count = len(self.content.split())
        
    def format(self, include_evidence: bool = True) -> str:
        """Format bullet point with evidence level"""
        if include_evidence:
            return f"• {self.content} [{self.evidence_level.value}]"
        return f"• {self.content}"


@dataclass
class ArticleSection:
    """SWIFT article section"""
    title: str
    content: str
    bullet_points: List[BulletPoint] = field(default_factory=list)
    max_words: int = 200
    max_bullets: int = 5
    subsections: Dict[str, str] = field(default_factory=dict)
    
    def validate(self) -> bool:
        """Validate section against SWIFT requirements"""
        word_count = len(self.content.split())
        bullet_count = len(self.bullet_points)
        
        if word_count > self.max_words:
            logger.warning(f"Section '{self.title}' exceeds word limit: {word_count}/{self.max_words}")
            return False
            
        if bullet_count > self.max_bullets:
            logger.warning(f"Section '{self.title}' exceeds bullet limit: {bullet_count}/{self.max_bullets}")
            return False
            
        for bullet in self.bullet_points:
            if bullet.word_count > 20:
                logger.warning(f"Bullet point exceeds 20 words: {bullet.word_count}")
                return False
                
        return True


@dataclass
class SWIFTArticle:
    """Complete SWIFT article structure"""
    module_type: ModuleType
    title: str
    synopsis: str
    sections: List[ArticleSection]
    quick_reference_card: Dict[str, str]
    metadata: Dict[str, Any]
    evidence_summary: Dict[str, int]
    references: List[str]
    created_at: datetime = field(default_factory=datetime.now)
    version: str = "1.0"


# ===============================
# Template Manager
# ===============================

class TemplateManager:
    """Manages module-specific templates and formatting"""
    
    def __init__(self):
        self.templates = self._load_templates()
        
    def _load_templates(self) -> Dict[ModuleType, Dict]:
        """Load SWIFT module templates"""
        return {
            ModuleType.CLINICAL: {
                "sections": [
                    {"name": "Quick Clinical Synopsis", "max_words": 50, "format": "paragraph"},
                    {"name": "Key Clinical Points", "max_bullets": 5, "include_evidence": True},
                    {"name": "Etiology & Risk Factors", "subsections": ["Common Causes", "Risk Factors", "Red Flags"]},
                    {"name": "Clinical Assessment", "subsections": ["History Points", "Physical Exam", "Red Flags"]},
                    {"name": "Diagnostic Approach", "subsections": ["Initial Tests", "Advanced Testing", "When to Image"]},
                    {"name": "Management Strategy", "subsections": ["Acute Management", "Long-term Care", "When to Refer"]},
                    {"name": "Clinical Pearls", "subsections": ["Practice Tips", "Common Pitfalls"], "max_items": 4},
                    {"name": "Patient Education", "plain_language": True}
                ],
                "quick_reference": {
                    "format": "SWIFT-C Action Points",
                    "items": ["Screen", "Test", "Treat", "Track"]
                }
            },
            ModuleType.GUIDELINES: {
                "sections": [
                    {"name": "Quick Guideline Synopsis", "max_words": 50, "format": "paragraph"},
                    {"name": "Implementation Points", "max_bullets": 5, "include_evidence": True},
                    {"name": "Protocol Activation", "subsections": ["Inclusion Criteria", "Exclusion Criteria", "Activation Triggers"]},
                    {"name": "Core Interventions", "subsections": ["Primary Actions", "Secondary Actions", "Contingencies"]},
                    {"name": "Team Coordination", "subsections": ["Role Assignment", "Communication", "Handoffs"]},
                    {"name": "Timeline & Milestones", "include_timeframes": True},
                    {"name": "Quality Metrics", "subsections": ["Process Measures", "Outcome Measures", "Balancing Measures"]},
                    {"name": "Implementation Checklist", "format": "checklist", "max_items": 10}
                ],
                "quick_reference": {
                    "format": "SWIFT-G Action Points",
                    "items": ["Screen", "Activate", "Execute", "Monitor"]
                }
            },
            ModuleType.RADIOLOGY: {
                "sections": [
                    {"name": "Quick Imaging Synopsis", "max_words": 50, "format": "paragraph"},
                    {"name": "Key Imaging Points", "max_bullets": 5, "include_evidence": True},
                    {"name": "Imaging Characteristics", "subsections": ["Benign Features", "Malignant Features", "Indeterminate Features"]},
                    {"name": "Measurement Protocol", "include_technical": True},
                    {"name": "Differential Diagnosis", "format": "ranked_list", "max_items": 5},
                    {"name": "Management Strategy", "subsections": ["Immediate Actions", "Follow-up Imaging", "When to Biopsy"]},
                    {"name": "Reporting Essentials", "subsections": ["Key Elements", "Structured Format", "Communication Points"]},
                    {"name": "Imaging Pearls", "subsections": ["Technical Tips", "Common Pitfalls"], "max_items": 4}
                ],
                "quick_reference": {
                    "format": "SWIFT-R Action Points",
                    "items": ["Detect", "Measure", "Classify", "Recommend"]
                }
            }
        }
        
    def get_template(self, module_type: ModuleType) -> Dict:
        """Get template for specific module"""
        return self.templates.get(module_type, {})


# ===============================
# Content Generators
# ===============================

class BaseContentGenerator(ABC):
    """Abstract base class for content generation"""
    
    def __init__(self, module_type: ModuleType):
        self.module_type = module_type
        self.template_manager = TemplateManager()
        self.template = self.template_manager.get_template(module_type)
        
    @abstractmethod
    async def generate_section(self, section_name: str, research_data: Dict) -> ArticleSection:
        """Generate a specific section of the article"""
        pass
        
    def format_bullet_points(self, points: List[str], evidence_levels: List[EvidenceLevel]) -> List[BulletPoint]:
        """Format raw text into SWIFT bullet points"""
        formatted_points = []
        
        for point, evidence in zip(points, evidence_levels):
            # Ensure proper formatting
            point = self._clean_text(point)
            
            # Truncate to 20 words if necessary
            words = point.split()
            if len(words) > 20:
                point = ' '.join(words[:20]) + "..."
                
            bullet = BulletPoint(
                content=point,
                evidence_level=evidence
            )
            formatted_points.append(bullet)
            
        return formatted_points
        
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove bullet markers if present
        text = re.sub(r'^[•\-\*]\s*', '', text)
        return text


class ClinicalContentGenerator(BaseContentGenerator):
    """Generator for SWIFT-C clinical content"""
    
    async def generate_section(self, section_name: str, research_data: Dict) -> ArticleSection:
        """Generate SWIFT-C section"""
        section_config = self._get_section_config(section_name)
        
        if section_name == "Key Clinical Points":
            return await self._generate_key_points(research_data)
        elif section_name == "Management Strategy":
            return await self._generate_management(research_data)
        elif section_name == "Clinical Pearls":
            return await self._generate_pearls(research_data)
        else:
            return await self._generate_standard_section(section_name, research_data, section_config)
            
    async def _generate_key_points(self, research_data: Dict) -> ArticleSection:
        """Generate key clinical points with evidence levels"""
        key_findings = research_data.get('key_findings', [])
        evidence_levels = research_data.get('evidence_levels', {})
        
        bullet_points = []
        for finding in key_findings[:5]:  # Max 5 bullets
            evidence = self._determine_evidence_level(finding, evidence_levels)
            bullet = BulletPoint(
                content=finding['point'],
                evidence_level=evidence,
                source_references=finding.get('references', [])
            )
            bullet_points.append(bullet)
            
        return ArticleSection(
            title="Key Clinical Points",
            content="",
            bullet_points=bullet_points,
            max_bullets=5
        )
        
    async def _generate_management(self, research_data: Dict) -> ArticleSection:
        """Generate management strategy section"""
        treatments = research_data.get('treatments', {})
        
        subsections = {
            "Acute Management": self._format_acute_management(treatments),
            "Long-term Care": self._format_longterm_care(treatments),
            "When to Refer": self._format_referral_criteria(treatments)
        }
        
        return ArticleSection(
            title="Management Strategy",
            content="",
            subsections=subsections,
            max_words=200
        )
        
    async def _generate_pearls(self, research_data: Dict) -> ArticleSection:
        """Generate clinical pearls section"""
        pearls = research_data.get('clinical_pearls', [])
        
        tips = [p for p in pearls if p.get('type') == 'tip'][:4]
        pitfalls = [p for p in pearls if p.get('type') == 'pitfall'][:4]
        
        subsections = {
            "Practice Tips": self._format_tips(tips),
            "Common Pitfalls": self._format_pitfalls(pitfalls)
        }
        
        return ArticleSection(
            title="Clinical Pearls",
            content="",
            subsections=subsections
        )
        
    def _format_acute_management(self, treatments: Dict) -> str:
        """Format acute management subsection"""
        acute = treatments.get('acute', [])
        formatted = []
        
        for treatment in acute[:3]:
            drug = treatment.get('drug', '')
            dose = treatment.get('dose', '')
            route = treatment.get('route', '')
            formatted.append(f"• {drug} {dose} {route}")
            
        return '\n'.join(formatted)
        
    def _format_longterm_care(self, treatments: Dict) -> str:
        """Format long-term care subsection"""
        longterm = treatments.get('longterm', [])
        formatted = []
        
        for treatment in longterm[:3]:
            formatted.append(f"• {treatment.get('intervention', '')}")
            
        return '\n'.join(formatted)
        
    def _format_referral_criteria(self, treatments: Dict) -> str:
        """Format referral criteria"""
        criteria = treatments.get('referral_criteria', [])
        formatted = []
        
        for criterion in criteria[:3]:
            formatted.append(f"• {criterion}")
            
        return '\n'.join(formatted)
        
    def _format_tips(self, tips: List[Dict]) -> str:
        """Format practice tips"""
        return '\n'.join([f"✓ {tip.get('content', '')}" for tip in tips])
        
    def _format_pitfalls(self, pitfalls: List[Dict]) -> str:
        """Format common pitfalls"""
        return '\n'.join([f"✗ {pitfall.get('content', '')}" for pitfall in pitfalls])
        
    def _determine_evidence_level(self, finding: Dict, evidence_map: Dict) -> EvidenceLevel:
        """Determine evidence level for a finding"""
        source_type = finding.get('source_type', '').lower()
        
        if 'guideline' in source_type or 'meta-analysis' in source_type:
            return EvidenceLevel.LEVEL_A
        elif 'rct' in source_type or 'randomized' in source_type:
            return EvidenceLevel.LEVEL_B
        elif 'observational' in source_type or 'cohort' in source_type:
            return EvidenceLevel.LEVEL_C
        else:
            return EvidenceLevel.LEVEL_D
            
    def _get_section_config(self, section_name: str) -> Dict:
        """Get configuration for a specific section"""
        for section in self.template.get('sections', []):
            if section.get('name') == section_name:
                return section
        return {}
        
    async def _generate_standard_section(self, section_name: str, research_data: Dict, config: Dict) -> ArticleSection:
        """Generate a standard section"""
        content = research_data.get(section_name.lower().replace(' ', '_'), '')
        
        return ArticleSection(
            title=section_name,
            content=content[:config.get('max_words', 200)],
            max_words=config.get('max_words', 200)
        )


class GuidelinesContentGenerator(BaseContentGenerator):
    """Generator for SWIFT-G guidelines content"""
    
    async def generate_section(self, section_name: str, research_data: Dict) -> ArticleSection:
        """Generate SWIFT-G section"""
        if section_name == "Implementation Points":
            return await self._generate_implementation_points(research_data)
        elif section_name == "Protocol Activation":
            return await self._generate_protocol_activation(research_data)
        elif section_name == "Quality Metrics":
            return await self._generate_quality_metrics(research_data)
        else:
            return await self._generate_standard_section(section_name, research_data)
            
    async def _generate_implementation_points(self, research_data: Dict) -> ArticleSection:
        """Generate implementation points with evidence"""
        implementations = research_data.get('implementation_points', [])
        
        bullet_points = []
        for point in implementations[:5]:
            evidence = self._determine_guideline_evidence(point)
            bullet = BulletPoint(
                content=point.get('action', ''),
                evidence_level=evidence,
                source_references=point.get('guidelines', [])
            )
            bullet_points.append(bullet)
            
        return ArticleSection(
            title="Implementation Points",
            content="",
            bullet_points=bullet_points,
            max_bullets=5
        )
        
    async def _generate_protocol_activation(self, research_data: Dict) -> ArticleSection:
        """Generate protocol activation section"""
        protocol = research_data.get('protocol', {})
        
        subsections = {
            "Inclusion Criteria": self._format_criteria(protocol.get('inclusion', [])),
            "Exclusion Criteria": self._format_criteria(protocol.get('exclusion', [])),
            "Activation Triggers": self._format_triggers(protocol.get('triggers', []))
        }
        
        return ArticleSection(
            title="Protocol Activation",
            content="",
            subsections=subsections
        )
        
    async def _generate_quality_metrics(self, research_data: Dict) -> ArticleSection:
        """Generate quality metrics section"""
        metrics = research_data.get('quality_metrics', {})
        
        subsections = {
            "Process Measures": self._format_metrics(metrics.get('process', [])),
            "Outcome Measures": self._format_metrics(metrics.get('outcome', [])),
            "Balancing Measures": self._format_metrics(metrics.get('balancing', []))
        }
        
        return ArticleSection(
            title="Quality Metrics",
            content="",
            subsections=subsections
        )
        
    def _format_criteria(self, criteria: List) -> str:
        """Format inclusion/exclusion criteria"""
        return '\n'.join([f"☑ {criterion}" for criterion in criteria[:5]])
        
    def _format_triggers(self, triggers: List) -> str:
        """Format activation triggers"""
        formatted = []
        for trigger in triggers[:3]:
            time = trigger.get('timeframe', '')
            action = trigger.get('action', '')
            formatted.append(f"🕐 {action} within {time}")
        return '\n'.join(formatted)
        
    def _format_metrics(self, metrics: List) -> str:
        """Format quality metrics"""
        return '\n'.join([f"📊 {metric}" for metric in metrics[:3]])
        
    def _determine_guideline_evidence(self, point: Dict) -> EvidenceLevel:
        """Determine evidence level for guidelines"""
        source = point.get('source', '').lower()
        
        if 'national' in source or 'international' in source:
            return EvidenceLevel.LEVEL_A
        elif 'society' in source or 'professional' in source:
            return EvidenceLevel.LEVEL_B
        elif 'consensus' in source or 'institutional' in source:
            return EvidenceLevel.LEVEL_C
        else:
            return EvidenceLevel.LEVEL_D
            
    async def _generate_standard_section(self, section_name: str, research_data: Dict) -> ArticleSection:
        """Generate standard guideline section"""
        content = research_data.get(section_name.lower().replace(' ', '_'), '')
        
        return ArticleSection(
            title=section_name,
            content=content[:200],
            max_words=200
        )


class RadiologyContentGenerator(BaseContentGenerator):
    """Generator for SWIFT-R radiology content"""
    
    async def generate_section(self, section_name: str, research_data: Dict) -> ArticleSection:
        """Generate SWIFT-R section"""
        if section_name == "Key Imaging Points":
            return await self._generate_key_imaging_points(research_data)
        elif section_name == "Imaging Characteristics":
            return await self._generate_imaging_characteristics(research_data)
        elif section_name == "Differential Diagnosis":
            return await self._generate_differential(research_data)
        else:
            return await self._generate_standard_section(section_name, research_data)
            
    async def _generate_key_imaging_points(self, research_data: Dict) -> ArticleSection:
        """Generate key imaging findings"""
        findings = research_data.get('imaging_findings', [])
        
        bullet_points = []
        for finding in findings[:5]:
            evidence = self._determine_imaging_evidence(finding)
            bullet = BulletPoint(
                content=f"{finding['modality']}: {finding['description']}",
                evidence_level=evidence,
                source_references=finding.get('references', [])
            )
            bullet_points.append(bullet)
            
        return ArticleSection(
            title="Key Imaging Points",
            content="",
            bullet_points=bullet_points,
            max_bullets=5
        )
        
    async def _generate_imaging_characteristics(self, research_data: Dict) -> ArticleSection:
        """Generate imaging characteristics section"""
        characteristics = research_data.get('characteristics', {})
        
        subsections = {
            "Benign Features": self._format_features(characteristics.get('benign', [])),
            "Malignant Features": self._format_features(characteristics.get('malignant', [])),
            "Indeterminate Features": self._format_features(characteristics.get('indeterminate', []))
        }
        
        return ArticleSection(
            title="Imaging Characteristics",
            content="",
            subsections=subsections
        )
        
    async def _generate_differential(self, research_data: Dict) -> ArticleSection:
        """Generate differential diagnosis"""
        differential = research_data.get('differential_diagnosis', [])
        
        ranked_list = []
        for i, diagnosis in enumerate(differential[:5], 1):
            features = diagnosis.get('key_features', '')
            ranked_list.append(f"{i}. {diagnosis['name']}: {features}")
            
        content = '\n'.join(ranked_list)
        
        return ArticleSection(
            title="Differential Diagnosis",
            content=content,
            max_words=200
        )
        
    def _format_features(self, features: List) -> str:
        """Format imaging features"""
        formatted = []
        for feature in features[:4]:
            formatted.append(f"• {feature}")
        return '\n'.join(formatted)
        
    def _determine_imaging_evidence(self, finding: Dict) -> EvidenceLevel:
        """Determine evidence level for imaging findings"""
        study_type = finding.get('study_type', '').lower()
        
        if 'guideline' in study_type or 'systematic' in study_type:
            return EvidenceLevel.LEVEL_A
        elif 'multicenter' in study_type or 'large' in study_type:
            return EvidenceLevel.LEVEL_B
        elif 'single' in study_type or 'retrospective' in study_type:
            return EvidenceLevel.LEVEL_C
        else:
            return EvidenceLevel.LEVEL_D
            
    async def _generate_standard_section(self, section_name: str, research_data: Dict) -> ArticleSection:
        """Generate standard radiology section"""
        content = research_data.get(section_name.lower().replace(' ', '_'), '')
        
        return ArticleSection(
            title=section_name,
            content=content[:200],
            max_words=200
        )


# ===============================
# LLM Integration
# ===============================

class GeminiProIntegration:
    """Integration with Google Gemini Pro for content generation"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        self.generation_config = {
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "max_output_tokens": 2048,
        }
        
    async def generate_content(self, prompt: str, context: Dict) -> str:
        """Generate content using Gemini Pro"""
        try:
            # Build enhanced prompt with context
            enhanced_prompt = self._build_prompt(prompt, context)
            
            # Generate response
            response = await self.model.generate_content_async(
                enhanced_prompt,
                generation_config=self.generation_config
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Gemini Pro generation failed: {str(e)}")
            return ""
            
    def _build_prompt(self, base_prompt: str, context: Dict) -> str:
        """Build enhanced prompt with medical context"""
        prompt_parts = [
            "You are a medical content writer creating SWIFT-formatted clinical content.",
            "Requirements:",
            "- Maximum 20 words per bullet point",
            "- Evidence-based content only",
            "- Plain language when appropriate",
            "- Focus on actionable insights",
            "",
            f"Module Type: {context.get('module_type', '')}",
            f"Section: {context.get('section', '')}",
            "",
            "Research Data:",
            json.dumps(context.get('research_data', {}), indent=2),
            "",
            "Task:",
            base_prompt
        ]
        
        return '\n'.join(prompt_parts)
        
    async def refine_content(self, content: str, refinement_prompt: str) -> str:
        """Refine existing content"""
        prompt = f"""
        Refine the following medical content according to SWIFT standards:
        
        Original Content:
        {content}
        
        Refinement Instructions:
        {refinement_prompt}
        
        Requirements:
        - Maintain medical accuracy
        - Follow SWIFT formatting
        - Preserve evidence levels
        """
        
        response = await self.model.generate_content_async(
            prompt,
            generation_config=self.generation_config
        )
        
        return response.text


# ===============================
# Main Writer Agent
# ===============================

class SWIFTWriterAgent:
    """Main writer agent orchestrating content generation"""
    
    def __init__(self, gemini_api_key: str):
        self.gemini = GeminiProIntegration(gemini_api_key)
        self.generators = {
            ModuleType.CLINICAL: ClinicalContentGenerator(ModuleType.CLINICAL),
            ModuleType.GUIDELINES: GuidelinesContentGenerator(ModuleType.GUIDELINES),
            ModuleType.RADIOLOGY: RadiologyContentGenerator(ModuleType.RADIOLOGY)
        }
        self.template_manager = TemplateManager()
        
    async def generate_article(
        self,
        module_type: ModuleType,
        topic: str,
        research_data: Dict,
        custom_outline: Optional[Dict] = None
    ) -> SWIFTArticle:
        """Generate complete SWIFT article"""
        
        logger.info(f"Generating {module_type.value} article for: {topic}")
        
        # Select appropriate generator
        generator = self.generators[module_type]
        template = self.template_manager.get_template(module_type)
        
        # Generate article structure
        article = SWIFTArticle(
            module_type=module_type,
            title=self._generate_title(topic, module_type),
            synopsis=await self._generate_synopsis(topic, research_data),
            sections=[],
            quick_reference_card={},
            metadata={
                "topic": topic,
                "generated_at": datetime.now().isoformat(),
                "word_count": 0,
                "evidence_distribution": {}
            },
            evidence_summary={},
            references=research_data.get('references', [])
        )
        
        # Generate each section
        for section_config in template.get('sections', []):
            section_name = section_config.get('name')
            logger.info(f"Generating section: {section_name}")
            
            section = await generator.generate_section(section_name, research_data)
            
            # Validate section
            if section.validate():
                article.sections.append(section)
            else:
                # Refine if validation fails
                section = await self._refine_section(section, module_type)
                article.sections.append(section)
                
        # Generate quick reference card
        article.quick_reference_card = await self._generate_quick_reference(
            module_type,
            research_data,
            template.get('quick_reference', {})
        )
        
        # Calculate metadata
        article.metadata['word_count'] = self._calculate_word_count(article)
        article.evidence_summary = self._summarize_evidence(article)
        
        # Final validation
        if not self._validate_article(article):
            logger.warning("Article validation failed, applying corrections...")
            article = await self._apply_corrections(article)
            
        logger.info(f"Article generation complete: {article.title}")
        return article
        
    def _generate_title(self, topic: str, module_type: ModuleType) -> str:
        """Generate concise title (max 5 words)"""
        # Clean and truncate topic
        words = topic.split()[:4]
        
        # Add module identifier if space allows
        if len(words) < 5:
            if module_type == ModuleType.CLINICAL:
                words.append("Management")
            elif module_type == ModuleType.GUIDELINES:
                words.append("Protocol")
            elif module_type == ModuleType.RADIOLOGY:
                words.append("Imaging")
                
        return ' '.join(words)
        
    async def _generate_synopsis(self, topic: str, research_data: Dict) -> str:
        """Generate 50-word synopsis"""
        prompt = f"""
        Create a 50-word synopsis for {topic} based on the research data.
        Focus on the most important clinical points.
        Be concise and actionable.
        """
        
        synopsis = await self.gemini.generate_content(
            prompt,
            {"research_data": research_data}
        )
        
        # Ensure 50 words max
        words = synopsis.split()[:50]
        return ' '.join(words)
        
    async def _generate_quick_reference(
        self,
        module_type: ModuleType,
        research_data: Dict,
        config: Dict
    ) -> Dict[str, str]:
        """Generate quick reference card"""
        
        format_type = config.get('format', '')
        items = config.get('items', [])
        
        reference_card = {
            "format": format_type,
            "items": {}
        }
        
        for item in items:
            if module_type == ModuleType.CLINICAL:
                reference_card['items'][item] = self._get_clinical_action(item, research_data)
            elif module_type == ModuleType.GUIDELINES:
                reference_card['items'][item] = self._get_guideline_action(item, research_data)
            elif module_type == ModuleType.RADIOLOGY:
                reference_card['items'][item] = self._get_radiology_action(item, research_data)
                
        return reference_card
        
    def _get_clinical_action(self, action: str, research_data: Dict) -> str:
        """Get clinical action point"""
        actions = {
            "Screen": research_data.get('screening', {}).get('primary', 'Assess symptoms and risk factors'),
            "Test": research_data.get('diagnostics', {}).get('initial', 'Order appropriate initial tests'),
            "Treat": research_data.get('treatment', {}).get('firstline', 'Initiate evidence-based therapy'),
            "Track": research_data.get('followup', {}).get('schedule', 'Monitor response and adjust')
        }
        return actions.get(action, '')
        
    def _get_guideline_action(self, action: str, research_data: Dict) -> str:
        """Get guideline action point"""
        actions = {
            "Screen": research_data.get('criteria', {}).get('inclusion', 'Identify eligible patients'),
            "Activate": research_data.get('protocol', {}).get('trigger', 'Initiate protocol pathway'),
            "Execute": research_data.get('interventions', {}).get('primary', 'Implement core interventions'),
            "Monitor": research_data.get('metrics', {}).get('process', 'Track quality indicators')
        }
        return actions.get(action, '')
        
    def _get_radiology_action(self, action: str, research_data: Dict) -> str:
        """Get radiology action point"""
        actions = {
            "Detect": research_data.get('detection', {}).get('pattern', 'Systematic search approach'),
            "Measure": research_data.get('measurement', {}).get('technique', 'Standardized measurement'),
            "Classify": research_data.get('classification', {}).get('system', 'Apply classification system'),
            "Recommend": research_data.get('recommendations', {}).get('next_steps', 'Evidence-based follow-up')
        }
        return actions.get(action, '')
        
    async def _refine_section(self, section: ArticleSection, module_type: ModuleType) -> ArticleSection:
        """Refine section to meet SWIFT standards"""
        refinement_prompt = f"""
        Refine this section to meet SWIFT-{module_type.value} standards:
        - Maximum {section.max_words} words total
        - Maximum {section.max_bullets} bullet points
        - Maximum 20 words per bullet point
        - Include evidence levels [Level A/B/C]
        """
        
        # Refine content
        refined_content = await self.gemini.refine_content(
            section.content,
            refinement_prompt
        )
        
        section.content = refined_content
        
        # Trim bullet points if needed
        if len(section.bullet_points) > section.max_bullets:
            section.bullet_points = section.bullet_points[:section.max_bullets]
            
        # Ensure word limits on bullets
        for bullet in section.bullet_points:
            if bullet.word_count > 20:
                words = bullet.content.split()[:20]
                bullet.content = ' '.join(words)
                bullet.word_count = 20
                
        return section
        
    def _calculate_word_count(self, article: SWIFTArticle) -> int:
        """Calculate total word count"""
        total = len(article.synopsis.split())
        
        for section in article.sections:
            total += len(section.content.split())
            for bullet in section.bullet_points:
                total += bullet.word_count
            for subsection_content in section.subsections.values():
                total += len(subsection_content.split())
                
        return total
        
    def _summarize_evidence(self, article: SWIFTArticle) -> Dict[str, int]:
        """Summarize evidence level distribution"""
        summary = {
            "Level A": 0,
            "Level B": 0,
            "Level C": 0,
            "Level D": 0
        }
        
        for section in article.sections:
            for bullet in section.bullet_points:
                summary[bullet.evidence_level.value] += 1
                
        return summary
        
    def _validate_article(self, article: SWIFTArticle) -> bool:
        """Validate complete article against SWIFT standards"""
        
        # Check word count
        if article.metadata['word_count'] > 1500:
            logger.warning(f"Article exceeds 1500 words: {article.metadata['word_count']}")
            return False
            
        # Check synopsis length
        if len(article.synopsis.split()) > 50:
            logger.warning("Synopsis exceeds 50 words")
            return False
            
        # Validate all sections
        for section in article.sections:
            if not section.validate():
                return False
                
        # Check evidence distribution
        if article.evidence_summary.get("Level D", 0) > article.evidence_summary.get("Level A", 0):
            logger.warning("Too many Level D evidence points")
            
        return True
        
    async def _apply_corrections(self, article: SWIFTArticle) -> SWIFTArticle:
        """Apply corrections to meet SWIFT standards"""
        
        # Trim synopsis if needed
        if len(article.synopsis.split()) > 50:
            words = article.synopsis.split()[:50]
            article.synopsis = ' '.join(words)
            
        # Trim sections if needed
        for section in article.sections:
            if not section.validate():
                section = await self._refine_section(section, article.module_type)
                
        # Recalculate metadata
        article.metadata['word_count'] = self._calculate_word_count(article)
        article.evidence_summary = self._summarize_evidence(article)
        
        return article
        
    def format_article_output(self, article: SWIFTArticle) -> str:
        """Format article for final output"""
        output = []
        
        # Header
        output.append(f"# {article.title}")
        output.append(f"**Module**: {article.module_type.value}")
        output.append(f"**Version**: {article.version}")
        output.append(f"**Updated**: {article.created_at.strftime('%B %Y')}")
        output.append("")
        
        # Synopsis
        output.append("## Quick Synopsis")
        output.append(article.synopsis)
        output.append("")
        
        # Sections
        for section in article.sections:
            output.append(f"## {section.title}")
            
            if section.content:
                output.append(section.content)
                
            if section.bullet_points:
                for bullet in section.bullet_points:
                    output.append(bullet.format())
                    
            if section.subsections:
                for subsection_title, subsection_content in section.subsections.items():
                    output.append(f"### {subsection_title}")
                    output.append(subsection_content)
                    
            output.append("")
            
        # Quick Reference Card
        output.append("## Quick Reference Card")
        output.append(f"**{article.quick_reference_card.get('format', '')}**")
        for action, description in article.quick_reference_card.get('items', {}).items():
            output.append(f"1. **{action}**: {description}")
        output.append("")
        
        # Evidence Summary
        output.append("## Evidence Summary")
        for level, count in article.evidence_summary.items():
            output.append(f"- {level}: {count} points")
        output.append("")
        
        # References
        if article.references:
            output.append("## References")
            for i, ref in enumerate(article.references[:10], 1):
                output.append(f"{i}. {ref}")
                
        # Footer
        output.append("")
        output.append("---")
        output.append(f"*Generated by SWIFT Platform | {article.module_type.value} Module*")
        
        return '\n'.join(output)


# ===============================
# Example Usage and Testing
# ===============================

async def main():
    """Example usage of SWIFT Writer Agent"""
    
    # Initialize writer agent
    writer = SWIFTWriterAgent(gemini_api_key="YOUR_API_KEY_HERE")
    
    # Example research data (would come from Research Agent)
    research_data = {
        "key_findings": [
            {
                "point": "Enhanced tremor 10-12 Hz, bilateral, symmetric",
                "source_type": "meta-analysis",
                "references": ["Smith et al., 2024"]
            },
            {
                "point": "Triggered by stress, fatigue, caffeine",
                "source_type": "RCT",
                "references": ["Johnson et al., 2023"]
            },
            {
                "point": "Propranolol 40-160mg effective for symptoms",
                "source_type": "guideline",
                "references": ["AAN Guidelines, 2024"]
            }
        ],
        "treatments": {
            "acute": [
                {"drug": "Propranolol", "dose": "40-80mg", "route": "PO BID"}
            ],
            "longterm": [
                {"intervention": "Stress reduction techniques"}
            ],
            "referral_criteria": [
                "Failed first-line therapy",
                "Atypical features present"
            ]
        },
        "clinical_pearls": [
            {"type": "tip", "content": "Assess for thyrotoxicosis before treatment"},
            {"type": "pitfall", "content": "Avoid beta-blockers in asthma"}
        ],
        "references": [
            "Smith J, et al. Enhanced Physiological Tremor: A Meta-Analysis. Neurology. 2024;100(5):234-245.",
            "Johnson K, et al. Tremor Triggers: An RCT. Movement Disorders. 2023;38(12):1890-1901."
        ]
    }
    
    # Generate SWIFT-C article
    article = await writer.generate_article(
        module_type=ModuleType.CLINICAL,
        topic="Enhanced Physiological Tremor",
        research_data=research_data
    )
    
    # Format and display
    formatted_output = writer.format_article_output(article)
    print(formatted_output)
    
    # Save to file
    output_path = Path("swift_output/enhanced_tremor_clinical.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(formatted_output)
    
    logger.info(f"Article saved to: {output_path}")


if __name__ == "__main__":
    # Run example
    asyncio.run(main())
