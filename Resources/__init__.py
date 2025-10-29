"""
AI-Powered Dynamic Course Generation Platform - Mock Implementation
===================================================================

This package contains deterministic mock implementations of all system components
as specified in Plan.md. No external API calls or GPU requirements.

Directory Structure:
- frontend/       : Mock web interface handlers
- orchestration/  : DAG workflow orchestrator
- agents/         : 5 specialized AI agents (Curriculum, Script, Fact-Check, Image, Audio)
- utils/          : Shared utilities (mock LLM, caching, validation)

Tech Stack (Simulated):
- LLM: GPT-4-Turbo / Claude 3.5 (via mock_llm.py)
- Orchestration: FastAPI + Celery (simplified DAG execution)
- Vector Store: FAISS (mock similarity search)
- TTS: ElevenLabs / Coqui TTS (mock audio generation)
- Image APIs: Unsplash / Pexels (mock image sourcing)
"""

__version__ = "1.0.0"
__author__ = "AI Course Platform Team"
