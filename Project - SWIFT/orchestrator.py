"""
SWIFT Platform Orchestrator
Central coordination system for managing medical literature synthesis pipeline.
Handles workflow between research, writing, and image agents for SWIFT-R, SWIFT-C, and SWIFT-G modules.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field
import traceback

# Agent imports
from agents.research_agent import ResearchAgent
from agents.writer_agent import WriterAgent
from agents.image_agent import ImageAgent

# Sub-agent imports
from sub_agents.pubmed_searcher import PubMedSearcher
from sub_agents.text_extractor import TextExtractor
from sub_agents.bullet_formatter import BulletFormatter
from sub_agents.evidence_grader import EvidenceGrader
from sub_agents.medical_validator import MedicalValidator
from sub_agents.image_matcher import ImageMatcher

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SWIFTModule(Enum):
    """SWIFT system modules."""
    SWIFT_R = "radiology"  # Synthesized Wisdom in Findings-based Radiology
    SWIFT_C = "clinical"   # Synthesized Wisdom in Field Clinical Practice
    SWIFT_G = "guidelines" # Synthesized Wisdom in Framework-based Guidelines


class ProcessingStatus(Enum):
    """Processing pipeline status."""
    PENDING = "pending"
    RESEARCHING = "researching"
    EXTRACTING = "extracting"
    VALIDATING = "validating"
    WRITING = "writing"
    FORMATTING = "formatting"
    IMAGING = "imaging"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class SWIFTRequest:
    """Request structure for SWIFT processing."""
    topic: str
    module: SWIFTModule
    specialty: Optional[str] = None
    urgency: str = "standard"  # standard, urgent, stat
    max_sources: int = 10
    include_images: bool = True
    evidence_level: str = "high"  # high, moderate, all
    output_format: str = "bullet"  # bullet, narrative, mixed
    metadata: Dict = field(default_factory=dict)
    request_id: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SWIFTResponse:
    """Response structure from SWIFT processing."""
    request_id: str
    status: ProcessingStatus
    module: SWIFTModule
    content: Dict[str, Any]
    evidence_score: float
    validation_status: Dict[str, bool]
    processing_time: float
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    sources: List[Dict] = field(default_factory=list)
    images: List[Dict] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


class SWIFTOrchestrator:
    """
    Central orchestrator for the SWIFT medical platform.
    Coordinates all agents and manages the synthesis pipeline.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the SWIFT Orchestrator.
        
        Args:
            config: Configuration dictionary for system settings
        """
        self.config = config or self._default_config()
        
        # Initialize main agents
        self.research_agent = ResearchAgent(self.config.get("research", {}))
        self.writer_agent = WriterAgent(self.config.get("writer", {}))
        self.image_agent = ImageAgent(self.config.get("image", {}))
        
        # Initialize sub-agents
        self.pubmed_searcher = PubMedSearcher(self.config.get("pubmed", {}))
        self.text_extractor = TextExtractor(self.config.get("extractor", {}))
        self.bullet_formatter = BulletFormatter(self.config.get("formatter", {}))
        self.evidence_grader = EvidenceGrader(self.config.get("grader", {}))
        self.medical_validator = MedicalValidator(self.config.get("validator", {}))
        self.image_matcher = ImageMatcher(self.config.get("matcher", {}))
        
        # Processing queue and state management
        self.processing_queue = asyncio.Queue()
        self.active_requests = {}
        self.completed_requests = {}
        
        # Performance metrics
        self.metrics = {
            "total_processed": 0,
            "successful": 0,
            "failed": 0,
            "average_time": 0,
            "by_module": {module.value: 0 for module in SWIFTModule}
        }
        
        logger.info("SWIFT Orchestrator initialized successfully")
    
    def _default_config(self) -> Dict:
        """Provide default configuration."""
        return {
            "max_concurrent": 5,
            "timeout": 300,  # 5 minutes
            "cache_enabled": True,
            "validation_required": True,
            "research": {
                "max_papers": 20,
                "min_relevance": 0.7
            },
            "writer": {
                "max_bullet_points": 10,
                "include_evidence": True
            },
            "validator": {
                "strict_mode": True,
                "verify_sources": True
            }
        }
    
    async def process_request(self, request: SWIFTRequest) -> SWIFTResponse:
        """
        Process a SWIFT request through the complete pipeline.
        
        Args:
            request: SWIFT request object
            
        Returns:
            SWIFT response with synthesized content
        """
        start_time = datetime.now()
        request_id = request.request_id or self._generate_request_id()
        
        # Initialize response
        response = SWIFTResponse(
            request_id=request_id,
            status=ProcessingStatus.PENDING,
            module=request.module,
            content={},
            evidence_score=0.0,
            validation_status={},
            processing_time=0.0
        )
        
        try:
            # Update status tracking
            self.active_requests[request_id] = response
            logger.info(f"Processing SWIFT request {request_id} for module {request.module.value}")
            
            # Step 1: Research Phase
            response.status = ProcessingStatus.RESEARCHING
            research_results = await self._research_phase(request)
            response.sources = research_results["sources"]
            
            # Step 2: Extraction Phase
            response.status = ProcessingStatus.EXTRACTING
            extracted_content = await self._extraction_phase(
                research_results["papers"],
                request
            )
            
            # Step 3: Validation Phase
            response.status = ProcessingStatus.VALIDATING
            validation_results = await self._validation_phase(
                extracted_content,
                request
            )
            response.validation_status = validation_results["status"]
            response.warnings = validation_results.get("warnings", [])
            
            # Step 4: Writing Phase
            response.status = ProcessingStatus.WRITING
            written_content = await self._writing_phase(
                validation_results["validated_content"],
                request
            )
            
            # Step 5: Formatting Phase
            response.status = ProcessingStatus.FORMATTING
            formatted_content = await self._formatting_phase(
                written_content,
                request
            )
            response.content = formatted_content
            
            # Step 6: Image Selection Phase (if requested)
            if request.include_images:
                response.status = ProcessingStatus.IMAGING
                image_results = await self._image_phase(
                    formatted_content,
                    request
                )
                response.images = image_results
            
            # Calculate evidence score
            response.evidence_score = await self._calculate_evidence_score(
                response.sources,
                validation_results
            )
            
            # Mark as complete
            response.status = ProcessingStatus.COMPLETE
            response.processing_time = (datetime.now() - start_time).total_seconds()
            
            # Update metrics
            self._update_metrics(request, response)
            
            logger.info(f"Successfully completed request {request_id} in {response.processing_time:.2f}s")
            
        except Exception as e:
            response.status = ProcessingStatus.ERROR
            response.error_message = str(e)
            response.processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Error processing request {request_id}: {str(e)}\n{traceback.format_exc()}")
            self.metrics["failed"] += 1
        
        finally:
            # Move to completed and clean up
            if request_id in self.active_requests:
                del self.active_requests[request_id]
            self.completed_requests[request_id] = response
        
        return response
    
    async def _research_phase(self, request: SWIFTRequest) -> Dict:
        """
        Execute research phase using research agent and PubMed searcher.
        
        Args:
            request: SWIFT request
            
        Returns:
            Research results dictionary
        """
        logger.info(f"Starting research phase for topic: {request.topic}")
        
        # Search PubMed for relevant papers
        search_results = await self.pubmed_searcher.search(
            query=request.topic,
            max_results=request.max_sources * 2,  # Get more for filtering
            filters={
                "specialty": request.specialty,
                "evidence_level": request.evidence_level
            }
        )
        
        # Use research agent to analyze and filter papers
        research_analysis = await self.research_agent.analyze(
            papers=search_results,
            topic=request.topic,
            module=request.module.value,
            max_sources=request.max_sources
        )
        
        return {
            "papers": research_analysis["selected_papers"],
            "sources": research_analysis["citations"],
            "relevance_scores": research_analysis["scores"]
        }
    
    async def _extraction_phase(self, papers: List[Dict], request: SWIFTRequest) -> Dict:
        """
        Extract key information from research papers.
        
        Args:
            papers: List of research papers
            request: SWIFT request
            
        Returns:
            Extracted content dictionary
        """
        logger.info(f"Extracting content from {len(papers)} papers")
        
        extracted_data = []
        for paper in papers:
            # Extract text content
            extraction = await self.text_extractor.extract(
                paper=paper,
                focus_areas=self._get_focus_areas(request.module)
            )
            
            # Grade evidence quality
            evidence_grade = await self.evidence_grader.grade(
                content=extraction["content"],
                source=paper["source"],
                criteria=self._get_grading_criteria(request.module)
            )
            
            if evidence_grade["score"] >= self.config["research"]["min_relevance"]:
                extracted_data.append({
                    "content": extraction["content"],
                    "key_points": extraction["key_points"],
                    "evidence_grade": evidence_grade,
                    "source": paper["source"]
                })
        
        return {
            "extracted": extracted_data,
            "total_extracted": len(extracted_data),
            "extraction_metadata": {
                "module": request.module.value,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    async def _validation_phase(self, content: Dict, request: SWIFTRequest) -> Dict:
        """
        Validate extracted medical content.
        
        Args:
            content: Extracted content
            request: SWIFT request
            
        Returns:
            Validation results
        """
        logger.info("Validating medical content")
        
        validation_results = await self.medical_validator.validate(
            content=content["extracted"],
            module=request.module.value,
            strict=self.config["validator"]["strict_mode"]
        )
        
        # Filter out invalid content if strict validation
        if self.config["validation_required"]:
            validated_content = [
                item for item in content["extracted"]
                if validation_results["item_status"].get(
                    item.get("source", {}).get("id"), False
                )
            ]
        else:
            validated_content = content["extracted"]
        
        return {
            "validated_content": validated_content,
            "status": validation_results["overall_status"],
            "warnings": validation_results.get("warnings", []),
            "validation_score": validation_results["score"]
        }
    
    async def _writing_phase(self, content: List[Dict], request: SWIFTRequest) -> Dict:
        """
        Generate written content using writer agent.
        
        Args:
            content: Validated content
            request: SWIFT request
            
        Returns:
            Written content
        """
        logger.info("Generating written content")
        
        written_output = await self.writer_agent.write(
            content=content,
            style=self._get_writing_style(request.module),
            format=request.output_format,
            max_length=self._get_max_length(request.module)
        )
        
        return {
            "main_content": written_output["content"],
            "summary": written_output.get("summary", ""),
            "clinical_applications": written_output.get("applications", []),
            "key_takeaways": written_output.get("takeaways", [])
        }
    
    async def _formatting_phase(self, content: Dict, request: SWIFTRequest) -> Dict:
        """
        Format content into bullet points or specified format.
        
        Args:
            content: Written content
            request: SWIFT request
            
        Returns:
            Formatted content
        """
        logger.info(f"Formatting content as {request.output_format}")
        
        if request.output_format == "bullet":
            formatted = await self.bullet_formatter.format(
                content=content,
                max_points=self.config["writer"]["max_bullet_points"],
                style=self._get_bullet_style(request.module)
            )
        else:
            # For narrative or mixed formats, apply minimal formatting
            formatted = {
                "formatted_content": content,
                "structure": "narrative",
                "sections": self._organize_sections(content, request.module)
            }
        
        # Add module-specific formatting
        formatted["module_format"] = self._apply_module_format(
            formatted["formatted_content"],
            request.module
        )
        
        return formatted
    
    async def _image_phase(self, content: Dict, request: SWIFTRequest) -> List[Dict]:
        """
        Select and match relevant medical images.
        
        Args:
            content: Formatted content
            request: SWIFT request
            
        Returns:
            List of matched images
        """
        logger.info("Selecting relevant medical images")
        
        # Extract key concepts for image matching
        concepts = await self.image_agent.extract_concepts(
            content=content,
            module=request.module.value
        )
        
        # Match images from databases
        matched_images = await self.image_matcher.match(
            concepts=concepts,
            sources=["medicat", "roco"],  # Reference to provided image datasets
            max_images=5
        )
        
        # Process and annotate images
        processed_images = []
        for image in matched_images:
            processed = await self.image_agent.process(
                image=image,
                annotations=self._get_image_annotations(request.module),
                enhance=True
            )
            processed_images.append(processed)
        
        return processed_images
    
    async def _calculate_evidence_score(self, sources: List[Dict], 
                                       validation: Dict) -> float:
        """
        Calculate overall evidence score for the response.
        
        Args:
            sources: List of sources used
            validation: Validation results
            
        Returns:
            Evidence score (0.0 to 1.0)
        """
        source_score = sum(s.get("reliability", 0) for s in sources) / max(len(sources), 1)
        validation_score = validation.get("validation_score", 0)
        
        # Weighted average
        evidence_score = (source_score * 0.6 + validation_score * 0.4)
        
        return min(max(evidence_score, 0.0), 1.0)
    
    def _get_focus_areas(self, module: SWIFTModule) -> List[str]:
        """Get extraction focus areas based on module."""
        focus_map = {
            SWIFTModule.SWIFT_R: ["findings", "imaging features", "differential diagnosis"],
            SWIFTModule.SWIFT_C: ["clinical presentation", "treatment", "outcomes"],
            SWIFTModule.SWIFT_G: ["recommendations", "evidence level", "implementation"]
        }
        return focus_map.get(module, ["key findings"])
    
    def _get_grading_criteria(self, module: SWIFTModule) -> Dict:
        """Get evidence grading criteria based on module."""
        return {
            "module": module.value,
            "require_rct": module == SWIFTModule.SWIFT_G,
            "min_sample_size": 100 if module == SWIFTModule.SWIFT_C else 50,
            "recency_years": 5 if module == SWIFTModule.SWIFT_G else 10
        }
    
    def _get_writing_style(self, module: SWIFTModule) -> str:
        """Get writing style based on module."""
        style_map = {
            SWIFTModule.SWIFT_R: "technical-descriptive",
            SWIFTModule.SWIFT_C: "clinical-practical",
            SWIFTModule.SWIFT_G: "prescriptive-actionable"
        }
        return style_map.get(module, "clinical")
    
    def _get_max_length(self, module: SWIFTModule) -> int:
        """Get maximum content length based on module."""
        length_map = {
            SWIFTModule.SWIFT_R: 500,
            SWIFTModule.SWIFT_C: 750,
            SWIFTModule.SWIFT_G: 1000
        }
        return length_map.get(module, 750)
    
    def _get_bullet_style(self, module: SWIFTModule) -> str:
        """Get bullet point style based on module."""
        style_map = {
            SWIFTModule.SWIFT_R: "findings",
            SWIFTModule.SWIFT_C: "action-oriented",
            SWIFTModule.SWIFT_G: "numbered-recommendations"
        }
        return style_map.get(module, "standard")
    
    def _organize_sections(self, content: Dict, module: SWIFTModule) -> List[Dict]:
        """Organize content into module-specific sections."""
        if module == SWIFTModule.SWIFT_R:
            return [
                {"title": "Key Imaging Findings", "content": content.get("main_content", "")},
                {"title": "Differential Diagnosis", "content": content.get("clinical_applications", [])},
                {"title": "Follow-up Recommendations", "content": content.get("key_takeaways", [])}
            ]
        elif module == SWIFTModule.SWIFT_C:
            return [
                {"title": "Clinical Presentation", "content": content.get("summary", "")},
                {"title": "Management Approach", "content": content.get("main_content", "")},
                {"title": "Expected Outcomes", "content": content.get("clinical_applications", [])}
            ]
        else:  # SWIFT_G
            return [
                {"title": "Key Recommendations", "content": content.get("main_content", "")},
                {"title": "Implementation Strategy", "content": content.get("clinical_applications", [])},
                {"title": "Evidence Summary", "content": content.get("summary", "")}
            ]
    
    def _apply_module_format(self, content: Any, module: SWIFTModule) -> Dict:
        """Apply module-specific formatting rules."""
        formatted = {
            "module": module.value,
            "format_version": "1.0",
            "content": content
        }
        
        if module == SWIFTModule.SWIFT_R:
            formatted["imaging_checklist"] = True
            formatted["measurement_units"] = "metric"
        elif module == SWIFTModule.SWIFT_C:
            formatted["include_dosing"] = True
            formatted["include_contraindications"] = True
        elif module == SWIFTModule.SWIFT_G:
            formatted["evidence_levels"] = True
            formatted["recommendation_strength"] = True
        
        return formatted
    
    def _get_image_annotations(self, module: SWIFTModule) -> List[str]:
        """Get required image annotations based on module."""
        annotation_map = {
            SWIFTModule.SWIFT_R: ["anatomical_landmarks", "pathology_indicators", "measurements"],
            SWIFTModule.SWIFT_C: ["clinical_features", "treatment_areas"],
            SWIFTModule.SWIFT_G: ["procedure_steps", "technique_demonstration"]
        }
        return annotation_map.get(module, ["general"])
    
    def _generate_request_id(self) -> str:
        """Generate unique request ID."""
        import uuid
        return f"swift_{datetime.now().strftime('%Y%m%d')}_{str(uuid.uuid4())[:8]}"
    
    def _update_metrics(self, request: SWIFTRequest, response: SWIFTResponse):
        """Update performance metrics."""
        self.metrics["total_processed"] += 1
        
        if response.status == ProcessingStatus.COMPLETE:
            self.metrics["successful"] += 1
            self.metrics["by_module"][request.module.value] += 1
            
            # Update average processing time
            current_avg = self.metrics["average_time"]
            n = self.metrics["successful"]
            self.metrics["average_time"] = (
                (current_avg * (n - 1) + response.processing_time) / n
            )
    
    async def batch_process(self, requests: List[SWIFTRequest]) -> List[SWIFTResponse]:
        """
        Process multiple SWIFT requests in batch.
        
        Args:
            requests: List of SWIFT requests
            
        Returns:
            List of SWIFT responses
        """
        logger.info(f"Starting batch processing of {len(requests)} requests")
        
        # Create tasks for concurrent processing
        tasks = []
        for request in requests:
            # Respect max concurrent limit
            if len(self.active_requests) >= self.config["max_concurrent"]:
                await asyncio.sleep(0.1)  # Brief wait
            
            task = asyncio.create_task(self.process_request(request))
            tasks.append(task)
        
        # Wait for all tasks to complete
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        processed_responses = []
        for i, response in enumerate(responses):
            if isinstance(response, Exception):
                logger.error(f"Batch processing error for request {i}: {str(response)}")
                # Create error response
                error_response = SWIFTResponse(
                    request_id=f"batch_{i}",
                    status=ProcessingStatus.ERROR,
                    module=requests[i].module,
                    content={},
                    evidence_score=0.0,
                    validation_status={},
                    processing_time=0.0,
                    error_message=str(response)
                )
                processed_responses.append(error_response)
            else:
                processed_responses.append(response)
        
        return processed_responses
    
    def get_metrics(self) -> Dict:
        """Get current performance metrics."""
        return {
            **self.metrics,
            "active_requests": len(self.active_requests),
            "completed_requests": len(self.completed_requests),
            "success_rate": (
                self.metrics["successful"] / max(self.metrics["total_processed"], 1)
            )
        }
    
    def get_request_status(self, request_id: str) -> Optional[ProcessingStatus]:
        """
        Get the current status of a request.
        
        Args:
            request_id: Request identifier
            
        Returns:
            Current processing status or None if not found
        """
        if request_id in self.active_requests:
            return self.active_requests[request_id].status
        elif request_id in self.completed_requests:
            return self.completed_requests[request_id].status
        return None
    
    async def cancel_request(self, request_id: str) -> bool:
        """
        Cancel an active request.
        
        Args:
            request_id: Request identifier
            
        Returns:
            True if cancelled, False if not found or already complete
        """
        if request_id in self.active_requests:
            response = self.active_requests[request_id]
            response.status = ProcessingStatus.ERROR
            response.error_message = "Request cancelled by user"
            del self.active_requests[request_id]
            self.completed_requests[request_id] = response
            logger.info(f"Cancelled request {request_id}")
            return True
        return False
    
    async def shutdown(self):
        """Gracefully shutdown the orchestrator."""
        logger.info("Shutting down SWIFT Orchestrator")
        
        # Cancel all active requests
        for request_id in list(self.active_requests.keys()):
            await self.cancel_request(request_id)
        
        # Clean up resources
        await self.research_agent.cleanup()
        await self.writer_agent.cleanup()
        await self.image_agent.cleanup()
        
        logger.info("SWIFT Orchestrator shutdown complete")


# Example usage and testing
async def main():
    """Example usage of SWIFT Orchestrator."""
    
    # Initialize orchestrator
    orchestrator = SWIFTOrchestrator()
    
    # Create a sample request
    request = SWIFTRequest(
        topic="COVID-19 pneumonia imaging findings",
        module=SWIFTModule.SWIFT_R,
        specialty="radiology",
        urgency="standard",
        max_sources=5,
        include_images=True,
        evidence_level="high"
    )
    
    # Process the request
    response = await orchestrator.process_request(request)
    
    # Display results
    print(f"Request ID: {response.request_id}")
    print(f"Status: {response.status.value}")
    print(f"Evidence Score: {response.evidence_score:.2f}")
    print(f"Processing Time: {response.processing_time:.2f} seconds")
    
    if response.status == ProcessingStatus.COMPLETE:
        print("\n=== Content ===")
        print(json.dumps(response.content, indent=2))
        
        print(f"\n=== Sources ({len(response.sources)}) ===")
        for source in response.sources[:3]:  # Show first 3
            print(f"- {source.get('title', 'Unknown')}")
        
        if response.images:
            print(f"\n=== Images ({len(response.images)}) ===")
            for img in response.images:
                print(f"- {img.get('description', 'No description')}")
    
    # Show metrics
    print("\n=== Performance Metrics ===")
    print(json.dumps(orchestrator.get_metrics(), indent=2))
    
    # Shutdown
    await orchestrator.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
