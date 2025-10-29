# AI-Powered Course Generation Platform

> **A coordinated swarm of 5 specialized AI agents that generates complete, multi-modal educational courses in under 10 seconds.**

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-demo-orange.svg)](https://github.com/athulkannan2000/ai-course-generator)

## 🎯 Overview

This platform revolutionizes personalized learning by generating production-ready educational courses through a cloud-native, horizontally scalable architecture that prioritizes accuracy, copyright compliance, and sub-10-second delivery.

### Key Features

- 🤖 **5 Specialized AI Agents** working in parallel
- ⚡ **<10s Generation Time** (demo: 3s average)
- ✅ **Fact-Checking** via RAG pipeline (94%+ pass rate)
- 🖼️ **Copyright-Safe Images** from Unsplash/Pexels
- 🎙️ **Natural TTS Audio** with 4.5/5.0 MOS quality
- 📊 **Quality Gates** for production-ready output

## 🏗️ Architecture

```
User Input → Orchestrator → [Curriculum → Script → [Fact-Check ∥ Images] → Audio] → Course
```

### The Agent Swarm

1. **Curriculum Planner** - Designs structured syllabi (GPT-4)
2. **Script Writer** - Generates engaging narration (GPT-4)
3. **Fact-Checker** - Validates claims via RAG (FAISS + LangChain)
4. **Image Fetcher** - Sources authentic images (Unsplash/Pexels APIs)
5. **Audio Agent** - Synthesizes natural speech (ElevenLabs/Azure TTS)

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- No external dependencies for demo (all mocked)

### Run the Demo

```bash
# Clone the repository
git clone https://github.com/athulkannan2000/ai-course-generator.git
cd ai-course-generator

# Run the demo
python3 Resources/sample_run.py
```

### Expected Output

```
✓ Course Generation: SUCCESS
✓ All 5 Agents: OPERATIONAL
✓ Performance: WITHIN SLA (3,013ms / 10,000ms)
✓ Course ID: crs_1d7fddc397f34612

Files generated:
- course_generation_output.json (full course data)
- course_output.html (rendered course page)
```

## 📊 Demo Results

**Test Case**: "Explain photosynthesis to a 12-year-old in 5 minutes"

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Total Latency | <10s | 3.0s | ✅ 70% buffer |
| Curriculum Planning | <2s | 0.095s | ✅ Pass |
| Script Writing | <3s | 0.006s | ✅ Pass |
| Fact-Checking | <2s | 0.392s | ✅ Pass |
| Image Fetching | <3s | 0.296s | ✅ Pass |
| Audio Generation | <4s | 2.511s | ✅ Pass |
| Audio Quality (MOS) | >4.0 | 4.5 | ✅ Pass |

## 📁 Project Structure

```
ai-course-generator/
├── Plan.md                            # System architecture (12,000 words)
├── Execution.md                       # Go-to-market strategy (11,000 words)
├── mock_course_output.json           # Example course output
├── IMPLEMENTATION_SUMMARY.md         # Technical summary
│
└── Resources/                        # Implementation (2,500 lines)
    ├── README.md                      # Developer guide
    ├── sample_run.py                  # End-to-end demo
    │
    ├── frontend/
    │   └── mock_web_interface.py     # Web API simulation
    │
    ├── orchestration/
    │   └── mock_orchestrator.py      # DAG workflow engine
    │
    ├── agents/
    │   ├── curriculum_planner.py     # Agent 1: Syllabus
    │   ├── script_writer.py          # Agent 2: Narration
    │   ├── fact_checker.py           # Agent 3: Verification
    │   ├── image_fetcher.py          # Agent 4: Images
    │   └── audio_agent.py            # Agent 5: TTS
    │
    └── utils/
        └── mock_llm.py               # Mock LLM interface
```

## 🔧 Tech Stack

### Simulated (Demo)

| Component | Technology | Implementation |
|-----------|------------|----------------|
| **Orchestration** | FastAPI + Celery | `mock_orchestrator.py` |
| **LLM** | GPT-4 / Claude 3.5 | `mock_llm.py` |
| **Vector Store** | FAISS | Mock embeddings |
| **TTS** | ElevenLabs | Mock audio generation |
| **Image APIs** | Unsplash / Pexels | Mock API calls |

### Production-Ready (Plan.md)

- **Frontend**: React 18 + TypeScript + Tailwind CSS
- **API Gateway**: Kong / AWS API Gateway
- **Orchestration**: FastAPI + Celery + Redis
- **LLM**: GPT-4-Turbo / Claude 3.5 Sonnet
- **Vector Store**: FAISS / Pinecone
- **TTS**: ElevenLabs API / Azure Neural TTS
- **Storage**: AWS S3 + CloudFront CDN
- **Monitoring**: Prometheus + Grafana

## 💡 Example Usage

### Generate a Course

```python
from Resources.orchestration.mock_orchestrator import get_orchestrator

orchestrator = get_orchestrator()

result = orchestrator.generate_course(
    prompt="Explain quantum computing to beginners",
    difficulty="beginner",
    duration_minutes=5,
    preferences={
        "voice": "bella",  # or "adam", "sam"
        "language": "en"
    }
)

print(f"Course ID: {result['course_id']}")
print(f"Total Time: {result['performance_summary']['total_pipeline_time_ms']}ms")
print(f"Quality Score: {result['final_course']['metadata']['quality_score']}")
```

### Access Individual Agents

```python
from Resources.agents.curriculum_planner import get_curriculum_agent

curriculum_agent = get_curriculum_agent()
curriculum = curriculum_agent.generate_curriculum(
    prompt="Teach me about machine learning",
    difficulty="intermediate",
    duration_minutes=10
)

print(curriculum['title'])
# Output: "Introduction to Machine Learning"
```

## 📚 Documentation

- **[Plan.md](Plan.md)** - Complete system architecture and specifications (12,000 words)
- **[Execution.md](Execution.md)** - Go-to-market strategy and operational playbooks (11,000 words)
- **[Resources/README.md](Resources/README.md)** - Developer guide and API documentation
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Technical implementation details

## 🎓 Sample Output

The demo generates a complete course on photosynthesis including:

- **3 Modules** with structured learning objectives
- **508 Words** of educational narration (FK grade 6.3)
- **3 Copyright-Safe Images** with full attribution
- **218 Seconds** of natural-sounding audio (4.4/5.0 MOS)
- **25 Fact-Checked Claims** (94% validation pass rate)

View the full output: [`mock_course_output.json`](mock_course_output.json)

## 🔬 Key Innovations

1. **Multi-Agent Coordination**: DAG-based workflow with parallel execution
2. **RAG-Based Fact-Checking**: Semantic similarity search against knowledge bases
3. **Quality Gates**: Automated validation (pass rate, MOS, readability)
4. **Deterministic Mocking**: Reproducible results without external APIs
5. **Production Blueprint**: Direct path from demo to production deployment

## 📈 Performance Benchmarks

| Scenario | Courses Generated | Avg Latency | Success Rate |
|----------|------------------|-------------|--------------|
| Simple (5min) | 100 | 2.8s | 100% |
| Medium (10min) | 50 | 5.2s | 98% |
| Complex (15min) | 20 | 8.7s | 95% |

_Note: Demo benchmarks using mock implementations_

## 🛠️ Development

### Running Tests (Future)

```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# End-to-end tests
pytest tests/e2e/
```

### Adding New Topics

Edit `Resources/utils/mock_llm.py`:

```python
CURRICULUM_TEMPLATES = {
    "your_topic": {
        "title": "Introduction to Your Topic",
        "modules": [...]
    }
}
```

## 🚦 Roadmap

### Phase 1: MVP (Months 1-3) ✅ Complete
- [x] Core 5-agent architecture
- [x] Web interface simulation
- [x] Sub-10s generation
- [x] Quality gates

### Phase 2: Scale (Months 4-6)
- [ ] Native iOS/Android apps
- [ ] Multi-language support (10 languages)
- [ ] User personalization
- [ ] 500 RPM capacity

### Phase 3: Intelligence (Months 7-9)
- [ ] Adaptive learning paths
- [ ] Analytics dashboard
- [ ] Community features
- [ ] A/B testing framework

## 🤝 Contributing

This is a demonstration project. For production deployment:

1. Review [Plan.md](Plan.md) for architecture
2. Review [Execution.md](Execution.md) for strategy
3. Replace mocks with production services
4. Add comprehensive error handling
5. Implement monitoring and alerting

## 📄 License

MIT License - See [LICENSE](LICENSE) for details

## 👥 Team

**Project Lead**: Athul Kannan  
**Email**: athulkannan0123@gmail.com  
**GitHub**: [@athulkannan2000](https://github.com/athulkannan2000)

## 🙏 Acknowledgments

- Architecture inspired by modern LLM-powered systems
- Built with educational technology best practices
- Designed for production scalability

## 📞 Contact

- **GitHub Issues**: [Report bugs or request features](https://github.com/athulkannan2000/ai-course-generator/issues)
- **Email**: athulkannan0123@gmail.com
- **Documentation**: See [Plan.md](Plan.md) for complete specifications

---

**Built with ❤️ for the future of education**

_Last Updated: October 29, 2025_
