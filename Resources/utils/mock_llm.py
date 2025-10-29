"""
Mock LLM Interface
=================

Unified interface for all LLM-based agents. Returns deterministic, context-aware
responses without external API calls.

Simulates:
- GPT-4-Turbo for curriculum planning & script writing
- Claude 3.5 for fact-checking
- GPT-3.5 for keyword extraction (image search)
"""

import time
import hashlib
from typing import Dict, Any, List


class MockLLM:
    """
    Deterministic mock LLM that generates realistic outputs based on input hashing.
    
    Usage:
        llm = MockLLM(model="gpt-4-turbo")
        response = llm.generate(prompt="Explain photosynthesis", temperature=0.7)
    """
    
    CURRICULUM_TEMPLATES = {
        "photosynthesis": {
            "title": "Photosynthesis: How Plants Make Their Own Food",
            "modules": [
                {"id": 1, "title": "What is Photosynthesis?", "duration": "60s"},
                {"id": 2, "title": "The Recipe: What Plants Need", "duration": "90s"},
                {"id": 3, "title": "What Plants Make and Why It Matters", "duration": "90s"}
            ]
        },
        "quantum_computing": {
            "title": "Quantum Computing for Beginners",
            "modules": [
                {"id": 1, "title": "Introduction to Qubits", "duration": "120s"},
                {"id": 2, "title": "Superposition and Entanglement", "duration": "180s"},
                {"id": 3, "title": "Real-World Applications", "duration": "120s"}
            ]
        },
        "default": {
            "title": "Introduction to {topic}",
            "modules": [
                {"id": 1, "title": "Fundamentals", "duration": "90s"},
                {"id": 2, "title": "Deep Dive", "duration": "120s"},
                {"id": 3, "title": "Practical Applications", "duration": "90s"}
            ]
        }
    }
    
    SCRIPT_SNIPPETS = {
        "photosynthesis": {
            1: "Hey there! Have you ever wondered how plants eat? Well, here's the cool thing: they don't! Instead, they make their own food using a super clever process called photosynthesis...",
            2: "So how do plants pull off this incredible trick? Think of photosynthesis like a recipe. Just like you need specific ingredients to bake cookies, plants need three main things...",
            3: "Now for the big reveal: what do plants actually make? The main product is a type of sugar called glucose. But here's where it gets even better—photosynthesis has a bonus output: oxygen!"
        }
    }
    
    def __init__(self, model: str = "gpt-4-turbo", temperature: float = 0.7):
        self.model = model
        self.temperature = temperature
        self.call_count = 0
        
    def generate(self, prompt: str, max_tokens: int = 1500, 
                 response_format: str = "text") -> Dict[str, Any]:
        """
        Generate mock LLM response.
        
        Input:
            prompt: str - User prompt or system instruction
            max_tokens: int - Maximum response length
            response_format: str - "text" | "json"
        
        Output:
            {
                "content": str or dict,
                "model": str,
                "tokens_used": int,
                "latency_ms": int
            }
        """
        self.call_count += 1
        start = time.time()
        
        # Simulate processing time (50-200ms per call)
        prompt_hash = int(hashlib.md5(prompt.encode()).hexdigest(), 16)
        latency_ms = 50 + (prompt_hash % 150)
        time.sleep(latency_ms / 1000.0)
        
        # Determine response based on prompt content
        content = self._generate_context_aware_response(prompt, response_format)
        
        return {
            "content": content,
            "model": self.model,
            "tokens_used": len(str(content).split()) * 1.3,  # Rough token estimate
            "latency_ms": int((time.time() - start) * 1000),
            "temperature": self.temperature
        }
    
    def _generate_context_aware_response(self, prompt: str, response_format: str) -> Any:
        """Generate response based on prompt keywords."""
        prompt_lower = prompt.lower()
        
        # Curriculum planning
        if "curriculum" in prompt_lower or "syllabus" in prompt_lower:
            for topic, template in self.CURRICULUM_TEMPLATES.items():
                if topic in prompt_lower:
                    return template if response_format == "json" else str(template)
            return self.CURRICULUM_TEMPLATES["default"]
        
        # Script writing
        if "script" in prompt_lower or "narration" in prompt_lower:
            if "photosynthesis" in prompt_lower:
                module_id = 1
                if "recipe" in prompt_lower or "ingredients" in prompt_lower:
                    module_id = 2
                elif "glucose" in prompt_lower or "oxygen" in prompt_lower:
                    module_id = 3
                return self.SCRIPT_SNIPPETS["photosynthesis"].get(module_id, 
                       "This is an engaging educational script about the topic...")
        
        # Keyword extraction for image search
        if "keyword" in prompt_lower or "extract" in prompt_lower:
            keywords = self._extract_keywords(prompt)
            return {"keywords": keywords} if response_format == "json" else ", ".join(keywords)
        
        # Fact-checking
        if "verify" in prompt_lower or "fact" in prompt_lower:
            return {
                "is_accurate": True,
                "confidence": 0.92,
                "sources": ["Wikipedia", "Educational Resources"]
            }
        
        # Default response
        return "This is a mock LLM response simulating {}.".format(self.model)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords for image search."""
        # Simple keyword extraction based on common terms
        important_words = []
        for word in text.split():
            if len(word) > 4 and word.lower() not in ['about', 'where', 'which', 'their']:
                important_words.append(word.lower().strip('.,!?'))
        return important_words[:5]  # Top 5 keywords


class MockEmbeddingModel:
    """
    Mock text embedding model for RAG/similarity search.
    
    Simulates: text-embedding-ada-002 / sentence-transformers
    """
    
    def __init__(self, model: str = "text-embedding-ada-002"):
        self.model = model
        self.dimension = 1536  # OpenAI ada-002 dimension
        
    def encode(self, texts: List[str]) -> List[List[float]]:
        """
        Generate mock embeddings.
        
        Input:  ["Plants perform photosynthesis", "Water is essential"]
        Output: [[0.23, -0.45, ...], [0.12, 0.67, ...]]  (1536-dim vectors)
        """
        embeddings = []
        for text in texts:
            # Deterministic embedding based on text hash
            text_hash = hashlib.md5(text.encode()).hexdigest()
            seed = int(text_hash[:8], 16)
            
            # Generate pseudo-random but deterministic vector
            embedding = []
            for i in range(self.dimension):
                val = ((seed + i * 7919) % 1000) / 500.0 - 1.0  # Range: -1 to 1
                embedding.append(val)
            
            embeddings.append(embedding)
        
        return embeddings
    
    def similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Compute cosine similarity between two embeddings."""
        dot_product = sum(a * b for a, b in zip(embedding1, embedding2))
        norm1 = sum(a * a for a in embedding1) ** 0.5
        norm2 = sum(b * b for b in embedding2) ** 0.5
        return dot_product / (norm1 * norm2) if norm1 and norm2 else 0.0


# Singleton instances
_llm_cache = {}


def get_mock_llm(model: str = "gpt-4-turbo", temperature: float = 0.7) -> MockLLM:
    """Get or create cached MockLLM instance."""
    cache_key = f"{model}_{temperature}"
    if cache_key not in _llm_cache:
        _llm_cache[cache_key] = MockLLM(model, temperature)
    return _llm_cache[cache_key]


def get_mock_embedding_model(model: str = "text-embedding-ada-002") -> MockEmbeddingModel:
    """Get or create cached embedding model."""
    if model not in _llm_cache:
        _llm_cache[model] = MockEmbeddingModel(model)
    return _llm_cache[model]
