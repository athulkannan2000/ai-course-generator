# AI-Powered Course Generation Platform - Mock Implementation

This directory contains a complete, self-contained simulation of the AI-powered course generation platform as specified in `Plan.md`.

## 🎯 Overview

A coordinated swarm of 5 specialized AI agents generates complete educational courses in under 10 seconds:

1. **Curriculum Planner** - Designs structured syllabi
2. **Script Writer** - Generates engaging narration
3. **Fact-Checker** - Validates claims via RAG pipeline
4. **Image Fetcher** - Sources copyright-safe images
5. **Audio Agent** - Synthesizes natural-sounding speech

## 📁 Directory Structure

```
Resources/
├── __init__.py                       # Package initialization
├── frontend/
│   ├── __init__.py
│   └── mock_web_interface.py        # Simulated web API endpoints
├── orchestration/
│   ├── __init__.py
│   └── mock_orchestrator.py         # DAG workflow coordinator
├── agents/
│   ├── __init__.py
│   ├── curriculum_planner.py        # Agent 1: Syllabus generation
│   ├── script_writer.py             # Agent 2: Educational scripts
│   ├── fact_checker.py              # Agent 3: RAG-based verification
│   ├── image_fetcher.py             # Agent 4: Image sourcing
│   └── audio_agent.py               # Agent 5: Text-to-speech
├── utils/
│   ├── __init__.py
│   └── mock_llm.py                  # Unified mock LLM interface
└── sample_run.py                     # End-to-end demo script
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- No external dependencies required (all mocked)

### Run the Demo

```bash
cd Resources
python sample_run.py
```

### Expected Output

The script will:
1. Initialize all 5 agents
2. Generate a course on "Photosynthesis for 12-year-olds"
3. Display detailed output from each agent
4. Export results to:
   - `course_generation_output.json` (full JSON output)
   - `course_output.html` (rendered HTML course)

## 🔧 Tech Stack (Simulated)

| Component | Technology | Implementation |
|-----------|------------|----------------|
| **Orchestration** | FastAPI + Celery | `mock_orchestrator.py` with DAG execution |
| **LLM** | GPT-4-Turbo / Claude 3.5 | `mock_llm.py` with deterministic responses |
| **Vector Store** | FAISS | `MockEmbeddingModel` with hash-based embeddings |
| **TTS** | ElevenLabs / Azure Neural | `AudioAgent` with quality metrics |
| **Image APIs** | Unsplash / Pexels | `ImageFetcherAgent` with mock database |
| **Frontend** | React 18 + TypeScript | `mock_web_interface.py` (REST API) |

## 📊 Performance Targets

- **End-to-End Latency**: <10s (simulated: ~9.5s)
- **Fact-Check Pass Rate**: >85% (simulated: ~94%)
- **Audio Quality (MOS)**: >4.0/5.0 (simulated: 4.5)
- **Agent Coordination**: Parallel execution (Fact-Check + Images)

## 🧪 Example Usage

### Generate a Course

```python
from orchestration.mock_orchestrator import get_orchestrator

orchestrator = get_orchestrator()

result = orchestrator.generate_course(
    prompt="Explain quantum computing to beginners",
    difficulty="beginner",
    duration_minutes=5,
    preferences={
        "voice": "adam",
        "language": "en"
    }
)

print(f"Course ID: {result['course_id']}")
print(f"Status: {result['status']}")
print(f"Time: {result['performance_summary']['total_pipeline_time_ms']}ms")
```

### Access Individual Agents

```python
from agents.curriculum_planner import get_curriculum_agent
from agents.script_writer import get_script_writer_agent

# Generate curriculum
curriculum_agent = get_curriculum_agent()
curriculum = curriculum_agent.generate_curriculum(
    prompt="Teach me about photosynthesis",
    difficulty="beginner",
    duration_minutes=5
)

# Generate scripts
script_agent = get_script_writer_agent()
scripts = script_agent.generate_scripts(curriculum=curriculum)
```

## 📋 Agent Details

### 1. Curriculum Planner (`curriculum_planner.py`)

**Responsibility**: Generate structured syllabus

**Input**:
```python
{
    "prompt": "Explain photosynthesis",
    "difficulty": "beginner",
    "duration_minutes": 5
}
```

**Output**:
```python
{
    "title": "Photosynthesis: How Plants Make Food",
    "modules": [
        {"id": 1, "title": "What is Photosynthesis?", "duration_seconds": 60}
    ],
    "coherence_score": 4.3
}
```

### 2. Script Writer (`script_writer.py`)

**Responsibility**: Generate engaging narration

**Input**: Curriculum structure

**Output**:
```python
{
    "modules": [
        {
            "module_id": 1,
            "script_text": "Hey there! Have you ever wondered...",
            "word_count": 132,
            "readability_score": {"flesch_kincaid_grade": 6.8}
        }
    ]
}
```

### 3. Fact-Checker (`fact_checker.py`)

**Responsibility**: Validate claims via RAG

**Tech**: Mock FAISS vector store + semantic similarity

**Input**: Script modules

**Output**:
```python
{
    "total_claims_extracted": 18,
    "claims_verified": 17,
    "pass_rate": 0.944,
    "validation_results": [...]
}
```

### 4. Image Fetcher (`image_fetcher.py`)

**Responsibility**: Source copyright-compliant images

**APIs**: Unsplash (primary), Pexels (fallback)

**Input**: Script keywords + curriculum

**Output**:
```python
{
    "images": [
        {
            "url": "https://cdn.../green_leaves.jpg",
            "photographer": "John Doe",
            "license": "Unsplash License (Free)",
            "relevance_score": 0.94
        }
    ]
}
```

### 5. Audio Agent (`audio_agent.py`)

**Responsibility**: Text-to-speech synthesis

**Voices**: bella (female), adam (male), sam (neutral)

**Input**: Script modules + voice settings

**Output**:
```python
{
    "audio_segments": [
        {
            "audio_url": "https://cdn.../audio_1.mp3",
            "duration_seconds": 58,
            "quality_metrics": {"predicted_mos": 4.4}
        }
    ]
}
```

## 🎨 Customization

### Add New Topics

Edit `mock_llm.py` to add new curriculum templates:

```python
CURRICULUM_TEMPLATES = {
    "your_topic": {
        "title": "Introduction to Your Topic",
        "modules": [...]
    }
}
```

### Add Images

Edit `image_fetcher.py` to add image database entries:

```python
IMAGE_DATABASE = {
    "your_topic": [
        {
            "keywords": ["keyword1", "keyword2"],
            "url": "https://example.com/image.jpg",
            "photographer": "Photographer Name",
            "source": "unsplash"
        }
    ]
}
```

### Modify Agent Timeouts

Edit `mock_orchestrator.py`:

```python
AGENT_TIMEOUTS = {
    "curriculum_planner": 2.0,  # seconds
    "script_writer": 3.0,
    "fact_checker": 2.0,
    "image_fetcher": 3.0,
    "audio_agent": 4.0
}
```

## 🧩 Integration Points

### With Production Systems

To replace mocks with real services:

1. **LLM Integration**: Replace `MockLLM` with OpenAI/Anthropic SDK
   ```python
   from openai import OpenAI
   client = OpenAI(api_key="...")
   response = client.chat.completions.create(...)
   ```

2. **Vector Store**: Replace `MockEmbeddingModel` with FAISS/Pinecone
   ```python
   import faiss
   index = faiss.IndexFlatL2(dimension)
   ```

3. **TTS Integration**: Replace audio generation with ElevenLabs/Azure
   ```python
   from elevenlabs import generate
   audio = generate(text=script, voice="Bella")
   ```

4. **Image APIs**: Replace mock database with real API calls
   ```python
   import requests
   response = requests.get("https://api.unsplash.com/search/photos", ...)
   ```

## 📈 Performance Characteristics

Based on Plan.md specifications:

| Metric | Target | Simulated | Status |
|--------|--------|-----------|--------|
| End-to-End Latency (p95) | <10s | 9.45s | ✅ Pass |
| Fact-Check Pass Rate | >85% | 94.4% | ✅ Pass |
| Audio Quality (MOS) | >4.0 | 4.5 | ✅ Pass |
| Image Relevance | >80% | 88% | ✅ Pass |
| Curriculum Coherence | >4.0 | 4.3 | ✅ Pass |

## 🐛 Troubleshooting

### Import Errors

Ensure you're running from the correct directory:
```bash
cd /home/athul/Desktop/Athul/Oct_29/Resources
python sample_run.py
```

Or add to Python path:
```python
import sys
sys.path.insert(0, '/home/athul/Desktop/Athul/Oct_29/Resources')
```

### Missing Dependencies

This implementation is **dependency-free**. If you see import errors, ensure:
- Python 3.9+ is installed
- All `__init__.py` files are present in each directory

## 📝 License

This is a mock implementation for demonstration purposes. See `Plan.md` for production architecture details.

## 🤝 Contributing

This is a simulation codebase. For production deployment:
1. Review `Plan.md` for architecture specifications
2. Review `Execution.md` for go-to-market strategy
3. Replace mock implementations with production services
4. Implement error handling, monitoring, and logging
5. Add unit tests and integration tests

## 📚 Related Documents

- `../Plan.md` - System architecture and component specifications
- `../Execution.md` - Go-to-market and operational strategy
- `../mock_course_output.json` - Example course output

---

**Version**: 1.0.0  
**Last Updated**: October 29, 2025  
**Maintainer**: AI Course Platform Team
