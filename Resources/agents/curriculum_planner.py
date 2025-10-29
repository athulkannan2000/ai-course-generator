"""
Curriculum Planner Agent
========================

Generates structured course syllabi tailored to user prompts and difficulty levels.

Tech Stack (Simulated):
- LLM: GPT-4-Turbo via LangChain
- Caching: Redis (TTL: 7 days)
- Output Format: JSON/YAML

Performance Target: <2s latency
"""

import time
import hashlib
from typing import Dict, Any, List
from ..utils.mock_llm import get_mock_llm


class CurriculumPlannerAgent:
    """
    Agent responsible for generating structured educational syllabi.
    
    Input:
        {
            "prompt": "Explain photosynthesis to a 12-year-old",
            "difficulty": "beginner",
            "duration_minutes": 5,
            "preferences": {"age": 12}
        }
    
    Output:
        {
            "title": "Photosynthesis: How Plants Make Their Own Food",
            "modules": [
                {"id": 1, "title": "What is Photosynthesis?", "duration_seconds": 60}
            ],
            "learning_objectives": [...],
            "coherence_score": 4.3
        }
    """
    
    VERSION = "v1.3"
    MODEL = "gpt-4-turbo"
    CACHE_TTL_DAYS = 7
    TIMEOUT_SECONDS = 2.0
    
    def __init__(self):
        self.llm = get_mock_llm(model=self.MODEL, temperature=0.7)
        self.cache = {}  # Simplified cache (production: Redis)
        self.call_count = 0
        
    def generate_curriculum(self, prompt: str, difficulty: str = "beginner",
                           duration_minutes: int = 5, 
                           preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate curriculum structure.
        
        Returns structured syllabus with modules, objectives, and timing.
        """
        start_time = time.time()
        self.call_count += 1
        
        # Check cache
        cache_key = self._get_cache_key(prompt, difficulty, duration_minutes)
        if cache_key in self.cache:
            cached_result = self.cache[cache_key].copy()
            cached_result["cache_hit"] = True
            cached_result["latency_ms"] = int((time.time() - start_time) * 1000)
            return cached_result
        
        # Extract topic from prompt
        topic = self._extract_topic(prompt)
        target_age = preferences.get("age", 12) if preferences else 12
        
        # Build LLM prompt
        llm_prompt = self._build_llm_prompt(topic, difficulty, duration_minutes, target_age)
        
        # Call LLM
        llm_response = self.llm.generate(llm_prompt, max_tokens=800, response_format="json")
        
        # Parse and structure output
        curriculum = self._parse_llm_response(llm_response["content"], topic, 
                                              duration_minutes, target_age)
        
        # Evaluate coherence
        coherence_score = self._evaluate_coherence(curriculum)
        curriculum["coherence_score"] = coherence_score
        
        # Add metadata
        curriculum.update({
            "agent_version": self.VERSION,
            "model": self.MODEL,
            "latency_ms": int((time.time() - start_time) * 1000),
            "cache_hit": False,
            "difficulty": difficulty
        })
        
        # Cache result
        self.cache[cache_key] = curriculum.copy()
        
        return curriculum
    
    def _extract_topic(self, prompt: str) -> str:
        """Extract main topic from user prompt."""
        prompt_lower = prompt.lower()
        
        # Common topic patterns
        topics = {
            "photosynthesis": ["photosynthesis", "plants make food", "chlorophyll"],
            "quantum_computing": ["quantum computing", "qubits", "quantum mechanics"],
            "machine_learning": ["machine learning", "neural networks", "ai", "ml"],
            "climate_change": ["climate change", "global warming", "greenhouse"],
            "python_programming": ["python", "programming", "coding"]
        }
        
        for topic_key, keywords in topics.items():
            if any(kw in prompt_lower for kw in keywords):
                return topic_key
        
        # Default: extract noun phrases (simplified)
        words = prompt.split()
        return " ".join(words[:3])  # First 3 words as topic
    
    def _build_llm_prompt(self, topic: str, difficulty: str, 
                          duration_minutes: int, age: int) -> str:
        """Construct curriculum generation prompt."""
        return f"""Generate a curriculum for teaching "{topic}" to a {age}-year-old student.
Difficulty level: {difficulty}
Target duration: {duration_minutes} minutes

Create a structured syllabus with 2-4 modules, each with:
- Module title
- Duration (distribute across {duration_minutes} minutes)
- Key concepts to cover
- Learning objectives

Format as JSON."""
    
    def _parse_llm_response(self, llm_output: Any, topic: str, 
                           duration_minutes: int, age: int) -> Dict[str, Any]:
        """Parse LLM output into standardized curriculum structure."""
        
        if isinstance(llm_output, dict) and "modules" in llm_output:
            # LLM returned structured JSON
            curriculum = llm_output
        else:
            # Fallback: use template
            curriculum = self._get_fallback_curriculum(topic)
        
        # Ensure required fields
        if "title" not in curriculum:
            curriculum["title"] = f"Introduction to {topic.title()}"
        
        # Normalize module durations
        total_duration = duration_minutes * 60  # Convert to seconds
        modules = curriculum.get("modules", [])
        
        for i, module in enumerate(modules):
            if "duration_seconds" not in module:
                # Distribute time evenly
                module["duration_seconds"] = total_duration // len(modules)
            
            if "learning_objectives" not in module:
                module["learning_objectives"] = [
                    f"Understand key concept {i+1}",
                    f"Apply knowledge from module {i+1}"
                ]
        
        curriculum["modules"] = modules
        curriculum["target_audience"] = f"{age}-year-old students"
        curriculum["estimated_duration_minutes"] = duration_minutes
        
        return curriculum
    
    def _get_fallback_curriculum(self, topic: str) -> Dict[str, Any]:
        """Fallback curriculum template when LLM fails."""
        return {
            "title": f"Introduction to {topic.title()}",
            "modules": [
                {
                    "id": 1,
                    "title": "Fundamentals",
                    "duration_seconds": 90,
                    "key_concepts": ["Basic principles", "Core definitions"]
                },
                {
                    "id": 2,
                    "title": "Deep Dive",
                    "duration_seconds": 120,
                    "key_concepts": ["Advanced topics", "Practical examples"]
                },
                {
                    "id": 3,
                    "title": "Applications",
                    "duration_seconds": 90,
                    "key_concepts": ["Real-world uses", "Future implications"]
                }
            ]
        }
    
    def _evaluate_coherence(self, curriculum: Dict[str, Any]) -> float:
        """
        Evaluate curriculum coherence using LLM-as-Judge pattern.
        
        Rubric:
        - Logical progression (1-5)
        - Completeness (1-5)
        - Age-appropriateness (1-5)
        
        Returns: Average score (1.0 - 5.0)
        """
        modules = curriculum.get("modules", [])
        
        # Simplified heuristic evaluation
        scores = []
        
        # Logical progression: check if modules build on each other
        if len(modules) >= 2:
            progression_score = 4.5 if "Fundamentals" in modules[0].get("title", "") else 4.0
        else:
            progression_score = 3.0
        scores.append(progression_score)
        
        # Completeness: check if objectives are defined
        completeness_score = 4.0 if all("learning_objectives" in m or "key_concepts" in m 
                                        for m in modules) else 3.5
        scores.append(completeness_score)
        
        # Age-appropriateness: check module count (2-4 ideal for short courses)
        appropriateness_score = 4.5 if 2 <= len(modules) <= 4 else 3.5
        scores.append(appropriateness_score)
        
        return round(sum(scores) / len(scores), 1)
    
    def _get_cache_key(self, prompt: str, difficulty: str, duration: int) -> str:
        """Generate cache key from request parameters."""
        content = f"{prompt}_{difficulty}_{duration}"
        return hashlib.md5(content.encode()).hexdigest()


# Singleton instance
_agent_instance = None


def get_curriculum_agent() -> CurriculumPlannerAgent:
    """Get or create singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = CurriculumPlannerAgent()
    return _agent_instance
