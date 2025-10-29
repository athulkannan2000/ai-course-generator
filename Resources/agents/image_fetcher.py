"""
Image Fetcher Agent
===================

Retrieves copyright-compliant, real-world images matching lesson topics.

Tech Stack (Simulated):
- Primary: Unsplash API
- Secondary: Pexels API, Pixabay API
- Query Generation: GPT-3.5 keyword extraction
- License Verification: Automated metadata checks

Performance Target: <3s latency
"""

import time
import hashlib
from typing import Dict, Any, List
from ..utils.mock_llm import get_mock_llm


class ImageFetcherAgent:
    """
    Agent responsible for sourcing copyright-safe images.
    
    Input:
        {
            "script_modules": [...],  # For keyword extraction
            "curriculum": {...},      # For topic context
            "images_per_module": 1
        }
    
    Output:
        {
            "images": [
                {
                    "image_id": "img_001",
                    "module_id": 1,
                    "url": "https://images.unsplash.com/...",
                    "description": "Green plant leaves with sunlight",
                    "photographer": "John Doe",
                    "license": "Unsplash License (Free)",
                    "attribution": "Photo by John Doe on Unsplash"
                }
            ],
            "license_compliance_check": {"all_licenses_valid": true}
        }
    """
    
    VERSION = "v1.1"
    KEYWORD_MODEL = "gpt-3.5-turbo"
    PRIMARY_API = "unsplash"
    FALLBACK_APIS = ["pexels", "pixabay"]
    TIMEOUT_SECONDS = 3.0
    API_RATE_LIMIT = 50  # requests per hour
    
    # Mock image database
    IMAGE_DATABASE = {
        "photosynthesis": [
            {
                "keywords": ["green", "plant", "leaves", "sunlight"],
                "url": "https://cdn.mockplatform.com/courses/phot_001/green_leaves_sunlight.jpg",
                "photographer": "Jeremy Bishop",
                "photographer_url": "https://unsplash.com/@jeremybishop",
                "source": "unsplash",
                "description": "Close-up of vibrant green plant leaves with sunlight filtering through"
            },
            {
                "keywords": ["plant", "roots", "water", "soil"],
                "url": "https://cdn.mockplatform.com/courses/phot_001/plant_roots_water.jpg",
                "photographer": "Karolina Grabowska",
                "photographer_url": "https://www.pexels.com/@karolina-grabowska",
                "source": "pexels",
                "description": "Cross-section view of plant roots absorbing water from soil"
            },
            {
                "keywords": ["chloroplast", "cell", "structure", "diagram"],
                "url": "https://cdn.mockplatform.com/courses/phot_001/chloroplast_diagram_fallback.png",
                "photographer": "Educational Diagrams Collection",
                "photographer_url": None,
                "source": "fallback_placeholder",
                "description": "Scientific diagram of chloroplast structure"
            },
            {
                "keywords": ["oxygen", "bubbles", "water", "plants"],
                "url": "https://cdn.mockplatform.com/courses/phot_001/oxygen_bubbles_plants.jpg",
                "photographer": "Zoltan Tasi",
                "photographer_url": "https://unsplash.com/@zoltantasi",
                "source": "unsplash",
                "description": "Oxygen bubbles rising from aquatic plants underwater"
            }
        ],
        "quantum_computing": [
            {
                "keywords": ["quantum", "computer", "technology", "chip"],
                "url": "https://cdn.mockplatform.com/courses/quantum/quantum_chip.jpg",
                "photographer": "Alex Knight",
                "photographer_url": "https://unsplash.com/@agk42",
                "source": "unsplash",
                "description": "Close-up of a quantum computing chip"
            }
        ]
    }
    
    LICENSE_INFO = {
        "unsplash": {
            "name": "Unsplash License",
            "commercial_use": True,
            "attribution_required": True,
            "attribution_format": "Photo by {photographer} on Unsplash"
        },
        "pexels": {
            "name": "Pexels License",
            "commercial_use": True,
            "attribution_required": True,
            "attribution_format": "Photo by {photographer} on Pexels"
        },
        "pixabay": {
            "name": "Pixabay License",
            "commercial_use": True,
            "attribution_required": False,
            "attribution_format": "Image from Pixabay"
        },
        "fallback_placeholder": {
            "name": "CC0 Public Domain",
            "commercial_use": True,
            "attribution_required": False,
            "attribution_format": "Educational diagram - Public Domain"
        }
    }
    
    def __init__(self):
        self.keyword_extractor = get_mock_llm(model=self.KEYWORD_MODEL, temperature=0.3)
        self.api_call_count = 0
        self.cache = {}
        
    def fetch_images(self, script_modules: List[Dict[str, Any]],
                    curriculum: Dict[str, Any],
                    images_per_module: int = 1) -> Dict[str, Any]:
        """
        Fetch copyright-compliant images for course modules.
        
        Returns image manifest with URLs and attribution.
        """
        start_time = time.time()
        
        # Extract topic
        topic = self._extract_topic(curriculum)
        
        images = []
        fallbacks_triggered = 0
        
        for module in script_modules:
            module_id = module.get("module_id")
            script_text = module.get("script_text", "")
            module_title = module.get("title", "")
            
            # Extract keywords from script
            keywords = self._extract_keywords(script_text, module_title)
            
            # Search for relevant images
            for i in range(images_per_module):
                image_data = self._search_image(topic, keywords, module_id, i)
                
                if image_data.get("source") == "fallback_placeholder":
                    fallbacks_triggered += 1
                
                images.append(image_data)
        
        # License compliance check
        compliance = self._verify_license_compliance(images)
        
        # Calculate metrics
        api_success_rate = 1.0 - (fallbacks_triggered / len(images)) if images else 1.0
        
        result = {
            "total_images_requested": len(images),
            "images_sourced": len(images),
            "api_success_rate": round(api_success_rate, 3),
            "fallbacks_triggered": fallbacks_triggered,
            "images": images,
            "license_compliance_check": compliance,
            "agent_version": self.VERSION,
            "primary_api": self.PRIMARY_API,
            "latency_ms": int((time.time() - start_time) * 1000)
        }
        
        return result
    
    def _extract_topic(self, curriculum: Dict[str, Any]) -> str:
        """Extract main topic from curriculum."""
        title = curriculum.get("title", "").lower()
        
        for topic in self.IMAGE_DATABASE.keys():
            if topic in title:
                return topic
        
        return "general"
    
    def _extract_keywords(self, script_text: str, module_title: str) -> List[str]:
        """
        Extract relevant keywords for image search.
        
        Uses LLM to identify key visual concepts.
        """
        # Use LLM for keyword extraction
        prompt = f"Extract 3-5 visual keywords for image search from: {module_title}. {script_text[:200]}"
        
        response = self.keyword_extractor.generate(prompt, max_tokens=50)
        
        # Parse keywords from response
        content = response.get("content", "")
        if isinstance(content, dict) and "keywords" in content:
            keywords = content["keywords"]
        else:
            # Fallback: extract from title
            keywords = [word.lower() for word in module_title.split() if len(word) > 3]
        
        return keywords[:5]
    
    def _search_image(self, topic: str, keywords: List[str], 
                     module_id: int, image_index: int) -> Dict[str, Any]:
        """
        Search for image matching keywords.
        
        Simulates API calls with fallback chain.
        """
        self.api_call_count += 1
        
        # Check if we have images for this topic
        if topic not in self.IMAGE_DATABASE:
            topic = "general"
        
        topic_images = self.IMAGE_DATABASE.get(topic, [])
        
        # Find best matching image
        best_match = None
        best_score = 0
        
        for img in topic_images:
            img_keywords = img["keywords"]
            # Calculate keyword overlap
            overlap = len(set(keywords) & set(img_keywords))
            if overlap > best_score:
                best_score = overlap
                best_match = img
        
        # Simulate API rate limiting (trigger fallback for certain cases)
        if image_index >= 2 and "chloroplast" in keywords:
            # Simulate rate limit hit - use fallback
            best_match = next((img for img in topic_images 
                             if img["source"] == "fallback_placeholder"), topic_images[0])
            fallback_reason = "API rate limit reached on Unsplash; using curated educational placeholder"
        else:
            fallback_reason = None
        
        if not best_match:
            best_match = topic_images[0] if topic_images else self._get_placeholder_image()
        
        # Build image metadata
        source = best_match["source"]
        license_info = self.LICENSE_INFO.get(source, self.LICENSE_INFO["fallback_placeholder"])
        
        photographer = best_match["photographer"]
        attribution = license_info["attribution_format"].format(photographer=photographer)
        
        image_data = {
            "image_id": f"img_{module_id:03d}_{image_index:02d}",
            "module_id": module_id,
            "search_query": " ".join(keywords),
            "description": best_match["description"],
            "mock_url": best_match["url"],
            "source_api": source,
            "photographer": photographer,
            "photographer_url": best_match.get("photographer_url"),
            "license": license_info["name"],
            "attribution_text": attribution,
            "dimensions": {"width": 1920, "height": 1280},
            "file_size_kb": 300 + (image_index * 50),
            "relevance_score": round(0.85 + (best_score * 0.05), 2),
            "alt_text": self._generate_alt_text(best_match["description"], keywords)
        }
        
        if fallback_reason:
            image_data["fallback_reason"] = fallback_reason
            image_data["notes"] = "Fallback triggered. Production would retry alternative sources."
        
        return image_data
    
    def _get_placeholder_image(self) -> Dict[str, Any]:
        """Get generic placeholder image."""
        return {
            "keywords": ["placeholder"],
            "url": "https://cdn.mockplatform.com/placeholder.png",
            "photographer": "System Generated",
            "photographer_url": None,
            "source": "fallback_placeholder",
            "description": "Generic educational placeholder image"
        }
    
    def _generate_alt_text(self, description: str, keywords: List[str]) -> str:
        """Generate accessible alt text for image."""
        # Enhance description with context
        if len(description) > 50:
            return description
        return f"{description} - illustrating {', '.join(keywords[:2])}"
    
    def _verify_license_compliance(self, images: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Verify all images have valid licenses.
        
        Automated compliance check.
        """
        all_valid = True
        attribution_required_count = 0
        commercial_allowed_count = 0
        
        for img in images:
            source = img["source_api"]
            license_info = self.LICENSE_INFO.get(source)
            
            if not license_info:
                all_valid = False
                continue
            
            if license_info["attribution_required"]:
                attribution_required_count += 1
                # Verify attribution is present
                if not img.get("attribution_text"):
                    all_valid = False
            
            if license_info["commercial_use"]:
                commercial_allowed_count += 1
        
        return {
            "all_licenses_valid": all_valid,
            "attribution_required": attribution_required_count,
            "commercial_use_allowed": commercial_allowed_count,
            "audit_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        }


# Singleton instance
_agent_instance = None


def get_image_fetcher_agent() -> ImageFetcherAgent:
    """Get or create singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = ImageFetcherAgent()
    return _agent_instance
