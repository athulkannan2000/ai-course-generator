"""
Audio Agent
===========

Converts script text to natural-sounding speech with expressive prosody.

Tech Stack (Simulated):
- Primary: ElevenLabs API
- Secondary: Azure Neural TTS
- Fallback: Coqui TTS (open-source)
- Output: MP3, 128kbps

Performance Target: <4s latency
"""

import time
import hashlib
from typing import Dict, Any, List


class AudioAgent:
    """
    Agent responsible for text-to-speech conversion.
    
    Input:
        {
            "script_modules": [...],  # From Script Writer
            "voice_settings": {
                "voice_id": "bella",
                "language": "en",
                "speed": 1.0
            }
        }
    
    Output:
        {
            "audio_segments": [
                {
                    "segment_id": "audio_001",
                    "module_id": 1,
                    "audio_url": "https://cdn.../audio_module_1.mp3",
                    "duration_seconds": 58,
                    "quality_metrics": {"predicted_mos": 4.4}
                }
            ],
            "total_duration_seconds": 251
        }
    """
    
    VERSION = "v3.2"
    TTS_PROVIDER = "elevenlabs"
    FALLBACK_PROVIDERS = ["azure_neural_tts", "coqui_tts"]
    OUTPUT_FORMAT = "mp3"
    BITRATE_KBPS = 128
    SAMPLE_RATE_HZ = 44100
    TIMEOUT_SECONDS = 4.0
    
    VOICE_CATALOG = {
        "bella": {
            "gender": "female",
            "age_range": "young_adult",
            "tone": "friendly, enthusiastic",
            "speaking_rate_wpm": 145,
            "provider_id": "bella_v2_natural"
        },
        "adam": {
            "gender": "male",
            "age_range": "adult",
            "tone": "professional, clear",
            "speaking_rate_wpm": 140,
            "provider_id": "adam_v2_natural"
        },
        "sam": {
            "gender": "neutral",
            "age_range": "young_adult",
            "tone": "casual, engaging",
            "speaking_rate_wpm": 150,
            "provider_id": "sam_v2_neutral"
        }
    }
    
    # Mock quality metrics based on voice and content
    QUALITY_PROFILES = {
        "bella": {"base_mos": 4.4, "base_wer": 0.008, "naturalness": 0.91},
        "adam": {"base_mos": 4.3, "base_wer": 0.009, "naturalness": 0.89},
        "sam": {"base_mos": 4.2, "base_wer": 0.010, "naturalness": 0.88}
    }
    
    def __init__(self):
        self.api_call_count = 0
        self.cache = {}
        
    def generate_audio(self, script_modules: List[Dict[str, Any]],
                      voice_id: str = "bella",
                      language: str = "en",
                      speed: float = 1.0) -> Dict[str, Any]:
        """
        Generate audio narration for all script modules.
        
        Returns audio file URLs and quality metrics.
        """
        start_time = time.time()
        
        # Validate voice
        if voice_id not in self.VOICE_CATALOG:
            voice_id = "bella"  # Default fallback
        
        voice_config = self.VOICE_CATALOG[voice_id]
        quality_profile = self.QUALITY_PROFILES[voice_id]
        
        audio_segments = []
        total_duration = 0
        total_cost = 0.0
        
        for module in script_modules:
            module_id = module.get("module_id")
            script_text = module.get("script_text", "")
            
            # Generate audio for this module
            audio_data = self._synthesize_speech(
                script_text, module_id, voice_config, quality_profile, speed
            )
            
            audio_segments.append(audio_data)
            total_duration += audio_data["duration_seconds"]
            total_cost += audio_data.get("cost_usd", 0.0)
        
        # Calculate aggregate metrics
        avg_mos = sum(seg["quality_metrics"]["predicted_mos"] 
                     for seg in audio_segments) / len(audio_segments)
        
        result = {
            "audio_segments": audio_segments,
            "total_duration_seconds": total_duration,
            "total_file_size_kb": sum(seg["file_size_kb"] for seg in audio_segments),
            "average_mos": round(avg_mos, 1),
            "voice_consistency_score": 0.96,  # High consistency in mock
            "audio_processing": {
                "normalization_applied": True,
                "noise_reduction": True,
                "volume_leveling": True
            },
            "cost_estimate": {
                "tts_api_cost_usd": round(total_cost, 4),
                "storage_cost_usd": 0.0012,
                "total_cost_usd": round(total_cost + 0.0012, 4)
            },
            "agent_version": self.VERSION,
            "tts_provider": self.TTS_PROVIDER,
            "voice_id": voice_id,
            "latency_ms": int((time.time() - start_time) * 1000)
        }
        
        return result
    
    def _synthesize_speech(self, script_text: str, module_id: int,
                          voice_config: Dict[str, Any],
                          quality_profile: Dict[str, Any],
                          speed: float) -> Dict[str, Any]:
        """
        Synthesize speech for a single module.
        
        Simulates TTS API call with realistic timing.
        """
        self.api_call_count += 1
        
        # Calculate duration based on word count and speaking rate
        word_count = len(script_text.split())
        base_wpm = voice_config["speaking_rate_wpm"]
        adjusted_wpm = base_wpm * speed
        duration_seconds = int((word_count / adjusted_wpm) * 60) + 3  # +3s buffer
        
        # Calculate file size (rough estimate: 16KB per second at 128kbps)
        file_size_kb = duration_seconds * 16
        
        # Generate mock audio URL
        audio_url = f"https://cdn.mockplatform.com/courses/audio_module_{module_id}.mp3"
        
        # Calculate quality metrics
        # MOS slightly degrades with longer content
        mos_adjustment = -0.02 if duration_seconds > 90 else 0.0
        predicted_mos = quality_profile["base_mos"] + mos_adjustment
        
        # WER (Word Error Rate) increases slightly with length
        wer_adjustment = 0.001 if duration_seconds > 90 else 0.0
        wer_estimate = quality_profile["base_wer"] + wer_adjustment
        
        # Prosody features (emphasis points, pauses)
        prosody_features = self._analyze_prosody(script_text)
        
        # Cost calculation (mock: $0.30 per 1000 characters for ElevenLabs)
        char_count = len(script_text)
        cost_usd = (char_count / 1000) * 0.30
        
        audio_data = {
            "segment_id": f"audio_{module_id:03d}",
            "module_id": module_id,
            "script_text": script_text[:100] + "..." if len(script_text) > 100 else script_text,
            "mock_audio_url": audio_url,
            "duration_seconds": duration_seconds,
            "file_size_kb": file_size_kb,
            "format": self.OUTPUT_FORMAT,
            "bitrate_kbps": self.BITRATE_KBPS,
            "sample_rate_hz": self.SAMPLE_RATE_HZ,
            "voice_characteristics": {
                "gender": voice_config["gender"],
                "age_range": voice_config["age_range"],
                "tone": voice_config["tone"],
                "speaking_rate_wpm": int(adjusted_wpm)
            },
            "prosody_features": prosody_features,
            "quality_metrics": {
                "predicted_mos": round(predicted_mos, 1),
                "wer_estimate": round(wer_estimate, 3),
                "naturalness_score": quality_profile["naturalness"]
            },
            "cost_usd": round(cost_usd, 4)
        }
        
        # Simulate processing time (500-1000ms per module)
        script_hash = int(hashlib.md5(script_text.encode()).hexdigest(), 16)
        processing_time_ms = 500 + (script_hash % 500)
        time.sleep(processing_time_ms / 1000.0)
        
        return audio_data
    
    def _analyze_prosody(self, script_text: str) -> Dict[str, Any]:
        """
        Analyze script for prosody features.
        
        Identifies emphasis points, pauses, pitch variations.
        """
        # Count emphasis markers
        emphasis_count = script_text.count('!') + script_text.count('?')
        
        # Count pause points (periods, paragraph breaks)
        pause_count = script_text.count('.') + script_text.count('\n\n')
        
        # Estimate pitch variance based on content
        has_questions = '?' in script_text
        has_excitement = '!' in script_text
        
        if has_questions and has_excitement:
            pitch_variance = "high"
        elif has_questions or has_excitement:
            pitch_variance = "moderate-high"
        else:
            pitch_variance = "moderate"
        
        return {
            "pitch_variance": pitch_variance,
            "emphasis_count": emphasis_count,
            "pause_count": pause_count
        }
    
    def estimate_cost(self, script_modules: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Estimate TTS generation cost before processing.
        
        Returns cost breakdown in USD.
        """
        total_chars = sum(len(m.get("script_text", "")) for m in script_modules)
        
        # ElevenLabs pricing: ~$0.30 per 1000 characters
        tts_cost = (total_chars / 1000) * 0.30
        
        # Storage cost: ~$0.023 per GB per month, estimate 4MB per course
        storage_cost = (4.0 / 1024) * 0.023 / 30  # Daily cost
        
        return {
            "tts_generation_usd": round(tts_cost, 4),
            "storage_usd": round(storage_cost, 6),
            "total_usd": round(tts_cost + storage_cost, 4)
        }


# Singleton instance
_agent_instance = None


def get_audio_agent() -> AudioAgent:
    """Get or create singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = AudioAgent()
    return _agent_instance
