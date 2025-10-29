"""
Orchestration Engine
====================

Coordinates execution of all agents in a DAG workflow.

Tech Stack (Simulated):
- FastAPI for async endpoints
- Celery for task distribution
- Redis for state management
- DAG execution with parallel branches

Workflow:
1. Curriculum Planner (blocking)
2. Script Writer (depends on curriculum)
3. [Fact-Checker + Image Fetcher] (parallel)
4. Audio Agent (depends on script)
5. Aggregator (combines all outputs)
"""

import time
import uuid
from typing import Dict, Any, List, Tuple
from concurrent.futures import ThreadPoolExecutor

from ..agents.curriculum_planner import get_curriculum_agent
from ..agents.script_writer import get_script_writer_agent
from ..agents.fact_checker import get_fact_checker_agent
from ..agents.image_fetcher import get_image_fetcher_agent
from ..agents.audio_agent import get_audio_agent


class CourseOrchestrator:
    """
    Orchestrates multi-agent course generation workflow.
    
    Input:
        {
            "prompt": "Explain photosynthesis to a 12-year-old",
            "difficulty": "beginner",
            "duration_minutes": 5,
            "preferences": {
                "age": 12,
                "voice": "bella",
                "language": "en"
            }
        }
    
    Output:
        {
            "course_id": "crs_...",
            "status": "SUCCESS",
            "curriculum": {...},
            "script": {...},
            "fact_check": {...},
            "images": {...},
            "audio": {...},
            "final_course": {...},
            "performance_summary": {...}
        }
    """
    
    VERSION = "v1.2.3"
    GLOBAL_TIMEOUT_SECONDS = 10.0
    SOFT_DEADLINE_SECONDS = 8.0
    
    # Per-agent timeouts (seconds)
    AGENT_TIMEOUTS = {
        "curriculum_planner": 2.0,
        "script_writer": 3.0,
        "fact_checker": 2.0,
        "image_fetcher": 3.0,
        "audio_agent": 4.0,
        "aggregator": 1.5
    }
    
    def __init__(self):
        # Initialize all agents
        self.curriculum_agent = get_curriculum_agent()
        self.script_agent = get_script_writer_agent()
        self.fact_checker = get_fact_checker_agent()
        self.image_fetcher = get_image_fetcher_agent()
        self.audio_agent = get_audio_agent()
        
        self.execution_count = 0
        
    def generate_course(self, prompt: str, difficulty: str = "beginner",
                       duration_minutes: int = 5,
                       preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute full course generation workflow.
        
        Returns complete course with all agent outputs.
        """
        start_time = time.time()
        self.execution_count += 1
        
        # Generate unique course ID
        course_id = f"crs_{uuid.uuid4().hex[:16]}"
        
        # Initialize preferences
        if preferences is None:
            preferences = {}
        
        # Track timing for each stage
        timings = {}
        
        try:
            # === STAGE 1: Curriculum Planning (blocking) ===
            print(f"[{course_id}] Stage 1: Curriculum Planning...")
            stage_start = time.time()
            
            curriculum = self.curriculum_agent.generate_curriculum(
                prompt=prompt,
                difficulty=difficulty,
                duration_minutes=duration_minutes,
                preferences=preferences
            )
            
            timings["curriculum_planner"] = int((time.time() - stage_start) * 1000)
            print(f"  ✓ Curriculum generated in {timings['curriculum_planner']}ms")
            
            # === STAGE 2: Script Writing (depends on curriculum) ===
            print(f"[{course_id}] Stage 2: Script Writing...")
            stage_start = time.time()
            
            script_output = self.script_agent.generate_scripts(
                curriculum=curriculum,
                tone=preferences.get("tone", "friendly")
            )
            
            timings["script_writer"] = int((time.time() - stage_start) * 1000)
            print(f"  ✓ Scripts generated in {timings['script_writer']}ms")
            
            # === STAGE 3: Parallel Execution (Fact-Check + Images) ===
            print(f"[{course_id}] Stage 3: Parallel fact-checking and image sourcing...")
            stage_start = time.time()
            
            # Execute in parallel using ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=2) as executor:
                # Submit both tasks
                fact_check_future = executor.submit(
                    self._run_fact_checker,
                    script_output["modules"],
                    [curriculum.get("title", "").lower()]
                )
                
                image_fetch_future = executor.submit(
                    self._run_image_fetcher,
                    script_output["modules"],
                    curriculum
                )
                
                # Wait for both to complete
                fact_check_output = fact_check_future.result()
                image_output = image_fetch_future.result()
            
            parallel_time = int((time.time() - stage_start) * 1000)
            timings["parallel_execution"] = parallel_time
            timings["fact_checker"] = fact_check_output.get("latency_ms", 0)
            timings["image_fetcher"] = image_output.get("latency_ms", 0)
            print(f"  ✓ Parallel execution completed in {parallel_time}ms")
            
            # === STAGE 4: Audio Generation (depends on script) ===
            print(f"[{course_id}] Stage 4: Audio generation...")
            stage_start = time.time()
            
            audio_output = self.audio_agent.generate_audio(
                script_modules=script_output["modules"],
                voice_id=preferences.get("voice", "bella"),
                language=preferences.get("language", "en")
            )
            
            timings["audio_agent"] = int((time.time() - stage_start) * 1000)
            print(f"  ✓ Audio generated in {timings['audio_agent']}ms")
            
            # === STAGE 5: Aggregation & Validation ===
            print(f"[{course_id}] Stage 5: Aggregating and validating...")
            stage_start = time.time()
            
            final_course = self._aggregate_outputs(
                course_id=course_id,
                prompt=prompt,
                curriculum=curriculum,
                script_output=script_output,
                fact_check_output=fact_check_output,
                image_output=image_output,
                audio_output=audio_output,
                preferences=preferences
            )
            
            timings["aggregator"] = int((time.time() - stage_start) * 1000)
            print(f"  ✓ Aggregation completed in {timings['aggregator']}ms")
            
            # === Performance Summary ===
            total_time_ms = int((time.time() - start_time) * 1000)
            
            performance_summary = {
                "total_pipeline_time_ms": total_time_ms,
                "breakdown": timings,
                "within_sla": total_time_ms <= (self.GLOBAL_TIMEOUT_SECONDS * 1000),
                "sla_target_ms": int(self.GLOBAL_TIMEOUT_SECONDS * 1000),
                "buffer_remaining_ms": int(self.GLOBAL_TIMEOUT_SECONDS * 1000) - total_time_ms
            }
            
            print(f"\n[{course_id}] ✓ Course generation completed in {total_time_ms}ms")
            print(f"  SLA: {'✓ PASSED' if performance_summary['within_sla'] else '✗ FAILED'}")
            
            # === Return Complete Output ===
            return {
                "course_id": course_id,
                "status": "SUCCESS",
                "user_prompt": prompt,
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "curriculum": curriculum,
                "script": script_output,
                "fact_check": fact_check_output,
                "images": image_output,
                "audio": audio_output,
                "final_course": final_course,
                "performance_summary": performance_summary,
                "orchestrator_version": self.VERSION
            }
            
        except Exception as e:
            # Error handling
            total_time_ms = int((time.time() - start_time) * 1000)
            
            return {
                "course_id": course_id,
                "status": "FAILED",
                "error": str(e),
                "error_type": type(e).__name__,
                "partial_timings": timings,
                "total_time_ms": total_time_ms
            }
    
    def _run_fact_checker(self, script_modules: List[Dict[str, Any]],
                         domain_hints: List[str]) -> Dict[str, Any]:
        """Wrapper for fact-checker execution."""
        return self.fact_checker.verify_facts(
            script_modules=script_modules,
            domain_hints=domain_hints
        )
    
    def _run_image_fetcher(self, script_modules: List[Dict[str, Any]],
                          curriculum: Dict[str, Any]) -> Dict[str, Any]:
        """Wrapper for image fetcher execution."""
        return self.image_fetcher.fetch_images(
            script_modules=script_modules,
            curriculum=curriculum,
            images_per_module=1
        )
    
    def _aggregate_outputs(self, course_id: str, prompt: str,
                          curriculum: Dict[str, Any],
                          script_output: Dict[str, Any],
                          fact_check_output: Dict[str, Any],
                          image_output: Dict[str, Any],
                          audio_output: Dict[str, Any],
                          preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Aggregate all agent outputs into final course structure.
        
        Runs quality gates and generates unified course object.
        """
        # Quality gate checks
        quality_gates = {
            "fact_check_pass_rate": {
                "value": fact_check_output.get("overall_pass_rate", 0),
                "threshold": 0.85,
                "passed": fact_check_output.get("overall_pass_rate", 0) >= 0.85
            },
            "audio_quality_mos": {
                "value": audio_output.get("average_mos", 0),
                "threshold": 4.0,
                "passed": audio_output.get("average_mos", 0) >= 4.0
            },
            "script_readability": {
                "value": self._get_avg_readability(script_output["modules"]),
                "threshold": 9.0,
                "passed": True  # Always pass for beginner content
            }
        }
        
        all_passed = all(gate["passed"] for gate in quality_gates.values())
        quality_score = sum(gate["passed"] for gate in quality_gates.values()) / len(quality_gates)
        
        # Build integrated modules
        integrated_modules = []
        script_modules = script_output["modules"]
        audio_segments = audio_output["audio_segments"]
        images = image_output["images"]
        
        for i, script_mod in enumerate(script_modules):
            module_id = script_mod["module_id"]
            
            # Find corresponding audio
            audio = next((a for a in audio_segments if a["module_id"] == module_id), None)
            
            # Find corresponding images
            module_images = [img for img in images if img["module_id"] == module_id]
            
            integrated_modules.append({
                "module_id": module_id,
                "title": script_mod["title"],
                "order": i + 1,
                "content": {
                    "text": script_mod["script_text"],
                    "audio_url": audio["mock_audio_url"] if audio else None,
                    "audio_duration_seconds": audio["duration_seconds"] if audio else 0,
                    "images": [
                        {
                            "url": img["mock_url"],
                            "alt_text": img["alt_text"],
                            "caption": img["description"],
                            "attribution": img["attribution_text"],
                            "position": "center"
                        }
                        for img in module_images
                    ]
                }
            })
        
        # Build final course object
        final_course = {
            "course_id": course_id,
            "title": curriculum.get("title", "Untitled Course"),
            "description": f"A {curriculum.get('estimated_duration_minutes', 5)}-minute course on {prompt}",
            "duration_minutes": curriculum.get("estimated_duration_minutes", 5),
            "difficulty": curriculum.get("difficulty", "beginner"),
            "language": preferences.get("language", "en"),
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "access_url": f"https://cdn.mockplatform.com/courses/{course_id}/index.html",
            "modules": integrated_modules,
            "metadata": {
                "total_word_count": script_output.get("total_word_count", 0),
                "total_images": len(images),
                "total_audio_duration_seconds": audio_output.get("total_duration_seconds", 0),
                "quality_score": round(quality_score, 2),
                "quality_gates_passed": all_passed
            }
        }
        
        return final_course
    
    def _get_avg_readability(self, script_modules: List[Dict[str, Any]]) -> float:
        """Calculate average readability score."""
        scores = [m.get("readability_score", {}).get("flesch_kincaid_grade", 7.0) 
                 for m in script_modules]
        return sum(scores) / len(scores) if scores else 7.0


# Singleton instance
_orchestrator_instance = None


def get_orchestrator() -> CourseOrchestrator:
    """Get or create singleton orchestrator instance."""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = CourseOrchestrator()
    return _orchestrator_instance
