"""
Script Writer Agent
==================

Generates engaging educational narration optimized for TTS conversion.

Tech Stack (Simulated):
- LLM: GPT-4-Turbo with custom system prompt
- Temperature: 0.7 for creativity
- Post-processing: SSML tag injection

Performance Target: <3s latency
"""

import time
import re
from typing import Dict, Any, List
from ..utils.mock_llm import get_mock_llm


class ScriptWriterAgent:
    """
    Agent responsible for generating educational narration scripts.
    
    Input:
        {
            "curriculum": {...},  # From Curriculum Planner
            "modules": [...],
            "target_audience": "12-year-old students",
            "tone": "friendly"
        }
    
    Output:
        {
            "modules": [
                {
                    "module_id": 1,
                    "script": "Hey there! Have you ever wondered...",
                    "word_count": 132,
                    "estimated_duration_seconds": 55,
                    "readability_score": {"flesch_kincaid_grade": 6.8}
                }
            ],
            "total_word_count": 538
        }
    """
    
    VERSION = "v2.1"
    MODEL = "gpt-4-turbo"
    TEMPERATURE = 0.7
    MAX_TOKENS_PER_MODULE = 400
    TARGET_WORDS_PER_MINUTE = 145
    TIMEOUT_SECONDS = 3.0
    
    SCRIPT_LIBRARY = {
        "photosynthesis": {
            1: """Hey there! Have you ever wondered how plants eat? Well, here's the cool thing: they don't! Unlike us, plants don't need to hunt for food or go to the grocery store. Instead, they make their own food using a super clever process called photosynthesis.

The word 'photosynthesis' might sound complicated, but let's break it down. 'Photo' means light, and 'synthesis' means putting things together. So photosynthesis literally means 'putting things together using light.'

Every single plant on Earth—from the tiniest blade of grass to the tallest redwood tree—uses photosynthesis to survive. And here's the amazing part: when plants make their food, they also create oxygen, the very air we breathe! Without photosynthesis, life as we know it wouldn't exist.""",
            
            2: """So how do plants pull off this incredible trick? Think of photosynthesis like a recipe. Just like you need specific ingredients to bake cookies, plants need three main things to make their food.

First, they need sunlight. The sun's energy is like the power source for the whole operation. Plants capture this light using a special green pigment called chlorophyll, which is found inside tiny structures called chloroplasts in their leaves.

Second, they need water. Plants pull water up from the soil through their roots, and it travels all the way up to the leaves through tiny tubes. It's like the plant has its own plumbing system!

Third, they need carbon dioxide—that's a gas in the air that we breathe out. Plants take it in through tiny pores on their leaves called stomata. These are like little mouths that open and close.

When you mix sunlight, water, and carbon dioxide together inside a plant's leaves, something magical happens. The chloroplasts work like tiny factories, using the sun's energy to transform these simple ingredients into something plants can actually use as food.""",
            
            3: """Now for the big reveal: what do plants actually make? The main product is a type of sugar called glucose. Glucose is packed with energy, and plants use it to grow, make flowers, produce fruit, and basically do everything a plant needs to do.

But here's where it gets even better—photosynthesis has a bonus output: oxygen! Remember how plants take in carbon dioxide? Well, when they're done making glucose, they release oxygen back into the air as a waste product. One plant might not seem like much, but all the plants on Earth together produce about half of the oxygen in our atmosphere!

This creates a beautiful cycle: we breathe in oxygen and breathe out carbon dioxide. Plants take in our carbon dioxide and give us back oxygen. We need each other to survive! Every breath you take right now contains oxygen that was made by a plant somewhere through photosynthesis. Some scientists estimate that one large tree can provide a day's supply of oxygen for up to four people.

So the next time you see a tree or a plant, remember: it's not just sitting there looking pretty. It's a busy little factory working hard to make food for itself and oxygen for you. Pretty amazing, right?"""
        }
    }
    
    def __init__(self):
        self.llm = get_mock_llm(model=self.MODEL, temperature=self.TEMPERATURE)
        self.call_count = 0
        
    def generate_scripts(self, curriculum: Dict[str, Any], 
                        tone: str = "friendly") -> Dict[str, Any]:
        """
        Generate narration scripts for all modules.
        
        Returns structured scripts with readability metrics.
        """
        start_time = time.time()
        self.call_count += 1
        
        modules = curriculum.get("modules", [])
        target_audience = curriculum.get("target_audience", "general audience")
        topic = self._extract_topic_from_curriculum(curriculum)
        
        script_modules = []
        total_word_count = 0
        
        for module in modules:
            module_id = module.get("id", 0)
            module_title = module.get("title", "")
            
            # Generate script for this module
            script_text = self._generate_module_script(
                topic, module_id, module_title, target_audience, tone
            )
            
            # Calculate metrics
            word_count = len(script_text.split())
            duration_seconds = int((word_count / self.TARGET_WORDS_PER_MINUTE) * 60)
            readability = self._calculate_readability(script_text)
            ssml_markers = self._add_ssml_markers(script_text)
            
            script_modules.append({
                "module_id": module_id,
                "title": module_title,
                "script_text": script_text,
                "word_count": word_count,
                "estimated_duration_seconds": duration_seconds,
                "readability_score": readability,
                "ssml_markers": ssml_markers
            })
            
            total_word_count += word_count
        
        # Content safety scan
        safety_result = self._content_safety_scan(script_modules)
        
        result = {
            "modules": script_modules,
            "total_word_count": total_word_count,
            "total_estimated_duration_seconds": sum(m["estimated_duration_seconds"] 
                                                    for m in script_modules),
            "tone_analysis": tone,
            "content_safety_scan": safety_result,
            "agent_version": self.VERSION,
            "model": self.MODEL,
            "latency_ms": int((time.time() - start_time) * 1000)
        }
        
        return result
    
    def _extract_topic_from_curriculum(self, curriculum: Dict[str, Any]) -> str:
        """Extract topic from curriculum title."""
        title = curriculum.get("title", "")
        # Extract first meaningful word
        for word in title.split():
            if len(word) > 3 and word.lower() not in ["introduction", "course", "guide"]:
                return word.lower().strip(":,")
        return "general_topic"
    
    def _generate_module_script(self, topic: str, module_id: int, 
                                module_title: str, audience: str, tone: str) -> str:
        """Generate script for a single module."""
        
        # Check if we have pre-written script
        if topic in self.SCRIPT_LIBRARY:
            if module_id in self.SCRIPT_LIBRARY[topic]:
                return self.SCRIPT_LIBRARY[topic][module_id]
        
        # Fallback: generate using LLM
        prompt = f"""Write an engaging educational script for module: "{module_title}"
Topic: {topic}
Audience: {audience}
Tone: {tone}
Length: 150-200 words

The script should:
- Start with a hook to grab attention
- Explain concepts clearly with analogies
- Use conversational language
- End with a memorable takeaway"""
        
        llm_response = self.llm.generate(prompt, max_tokens=self.MAX_TOKENS_PER_MODULE)
        script = llm_response.get("content", "")
        
        # Clean up script
        script = self._clean_script(script)
        
        return script
    
    def _clean_script(self, script: str) -> str:
        """Remove markdown artifacts and clean text."""
        # Remove markdown headers
        script = re.sub(r'^#+\s+', '', script, flags=re.MULTILINE)
        # Remove bullet points
        script = re.sub(r'^\s*[-*]\s+', '', script, flags=re.MULTILINE)
        # Remove extra whitespace
        script = re.sub(r'\n{3,}', '\n\n', script)
        return script.strip()
    
    def _calculate_readability(self, text: str) -> Dict[str, float]:
        """
        Calculate Flesch-Kincaid readability metrics.
        
        Simplified formula:
        Grade Level = 0.39 * (words/sentences) + 11.8 * (syllables/words) - 15.59
        """
        sentences = text.count('.') + text.count('!') + text.count('?')
        sentences = max(1, sentences)
        
        words = len(text.split())
        
        # Simplified syllable counting
        syllables = sum(self._count_syllables(word) for word in text.split())
        
        avg_words_per_sentence = words / sentences
        avg_syllables_per_word = syllables / words if words > 0 else 0
        
        # Flesch-Kincaid Grade Level
        grade_level = (0.39 * avg_words_per_sentence + 
                      11.8 * avg_syllables_per_word - 15.59)
        
        # Flesch Reading Ease (0-100, higher = easier)
        reading_ease = (206.835 - 1.015 * avg_words_per_sentence - 
                       84.6 * avg_syllables_per_word)
        
        return {
            "flesch_kincaid_grade": round(grade_level, 1),
            "reading_ease": round(reading_ease, 1)
        }
    
    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word (simplified)."""
        word = word.lower()
        vowels = "aeiou"
        syllable_count = 0
        previous_was_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                syllable_count += 1
            previous_was_vowel = is_vowel
        
        # Adjust for silent 'e'
        if word.endswith('e'):
            syllable_count -= 1
        
        return max(1, syllable_count)
    
    def _add_ssml_markers(self, script: str) -> List[Dict[str, Any]]:
        """
        Add SSML markers for TTS prosody enhancement.
        
        Returns list of markers with positions and types.
        """
        markers = []
        
        # Find emphasis patterns (exclamation marks, important words)
        for match in re.finditer(r'\b(incredible|amazing|important|crucial)\b', 
                                 script, re.IGNORECASE):
            markers.append({
                "position": match.start(),
                "type": "emphasis",
                "level": "moderate"
            })
        
        # Add pauses at paragraph breaks
        for i, char in enumerate(script):
            if char == '\n' and i < len(script) - 1 and script[i+1] == '\n':
                markers.append({
                    "position": i,
                    "type": "break",
                    "duration_ms": 500
                })
        
        return markers
    
    def _content_safety_scan(self, script_modules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Scan scripts for unsafe content.
        
        Simulates Azure Content Moderator API.
        """
        # Check for prohibited content patterns
        all_text = " ".join(m["script_text"] for m in script_modules)
        
        unsafe_patterns = ["violence", "hate", "explicit", "dangerous"]
        flagged = [pattern for pattern in unsafe_patterns if pattern in all_text.lower()]
        
        return {
            "passed": len(flagged) == 0,
            "flagged_content": flagged,
            "moderation_score": 0.02  # 0-1, lower is safer
        }


# Singleton instance
_agent_instance = None


def get_script_writer_agent() -> ScriptWriterAgent:
    """Get or create singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = ScriptWriterAgent()
    return _agent_instance
