 # Plan.md: AI-Powered Dynamic Course Generation Platform

## Executive Summary

This platform revolutionizes personalized learning by generating complete, multi-modal educational courses in under 10 seconds through a coordinated swarm of specialized AI agents. Users submit natural language learning requests via web or mobile interfaces, triggering parallel execution of curriculum design, content generation, fact-checking, multimedia enrichment, and audio synthesis—all orchestrated through a cloud-native, horizontally scalable architecture that prioritizes accuracy, copyright compliance, and sub-10-second delivery of production-ready courses.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACES                              │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────────┐   │
│  │  Web Client  │  │Mobile Web UI │  │ Native Apps (Phase 2)  │   │
│  └──────┬───────┘  └──────┬───────┘  └───────────┬────────────┘   │
└─────────┼──────────────────┼────────────────────┼─────────────────┘
          │                  │                    │
          └──────────────────┼────────────────────┘
                             ▼
                  ┌──────────────────────┐
                  │   API Gateway/LB     │
                  │  (Rate Limit/Auth)   │
                  └──────────┬───────────┘
                             ▼
          ┌──────────────────────────────────────┐
          │   Orchestration Engine (FastAPI)     │
          │   - Request Validation                │
          │   - Workflow DAG Management           │
          │   - Agent Dispatch & Monitoring       │
          └──────────┬───────────────────────────┘
                     ▼
          ┌──────────────────────────────────────┐
          │   Message Queue (Redis/RabbitMQ)     │
          │   + Celery Task Broker               │
          └─┬─────┬─────┬─────┬─────┬───────────┘
            │     │     │     │     │
    ┌───────▼─┐ ┌─▼────┐ ┌──▼───┐ ┌▼─────┐ ┌──▼──────┐
    │Curricul.│ │Script│ │Fact  │ │Image │ │  Audio  │
    │Planner  │ │Writer│ │Check │ │Fetch │ │  Agent  │
    │Agent    │ │Agent │ │Agent │ │Agent │ │         │
    │(GPT-4)  │ │(GPT) │ │(RAG) │ │(API) │ │(TTS)    │
    └────┬────┘ └──┬───┘ └──┬───┘ └──┬───┘ └───┬─────┘
         │         │        │        │         │
         └─────────┼────────┼────────┼─────────┘
                   ▼        ▼        ▼
          ┌────────────────────────────────────┐
          │   Aggregator & Validator Service   │
          │   - Content Assembly               │
          │   - Quality Gate Checks            │
          │   - HTML Generation                │
          └──────────┬─────────────────────────┘
                     ▼
          ┌──────────────────────────────────┐
          │   Content Delivery Layer         │
          │   - Object Storage (S3)          │
          │   - CDN (CloudFront/Cloudflare)  │
          │   - Course API Response          │
          └──────────────────────────────────┘
                     ▼
                  [USER]
```

---

## Component Breakdown

### 1. Frontend Layer

**Responsibility:**  
User authentication, prompt submission, preference capture (difficulty, language, duration), real-time progress tracking, course delivery/playback.

**Tech Stack:**
- Web: React 18 + TypeScript + Tailwind CSS
- Mobile Web: Progressive Web App (PWA) with service workers
- State Management: Zustand / React Query
- Hosting: Vercel / Netlify (edge deployment)

**I/O Contracts:**
- **Input:** User prompt (string), preferences (JSON: `{difficulty, language, format}`)
- **Output:** WebSocket connection for progress updates, final course URL

**Failure Handling:**
- WebSocket reconnection with exponential backoff
- Graceful degradation to HTTP polling if WS unavailable
- Cached previous courses for offline viewing

---

### 2. API Gateway & Load Balancer

**Responsibility:**  
Request validation, rate limiting (per-user/per-IP), authentication (JWT), SSL termination, routing to orchestration layer.

**Tech Stack:**
- Kong Gateway / AWS API Gateway + ALB
- Rate Limiting: Redis-based token bucket (100 RPM/user)
- Auth: Auth0 / Keycloak for OAuth2

**I/O Contracts:**
- **Input:** HTTPS POST `/api/v1/course/generate` with payload
- **Output:** `202 Accepted` + task ID + WebSocket URL

**Failure Handling:**
- 429 responses with Retry-After header
- Circuit breaker for downstream orchestrator failures

---

### 3. Orchestration Engine

**Responsibility:**  
Parse request, construct agent execution DAG, dispatch tasks to message queue, monitor agent health, aggregate results, enforce 10s timeout.

**Tech Stack:**
- FastAPI (async endpoints)
- Celery for distributed task execution
- Redis for task state + caching
- Temporal.io / Apache Airflow for DAG workflow (optional for complex flows)

**I/O Contracts:**
- **Input:** Validated course request + user context
- **Output:** Orchestration task ID, agent job IDs, progress events (via Redis Pub/Sub)

**DAG Structure:**
```
1. Curriculum Planner (blocking, 2s timeout)
   ├─→ 2. Script Writer (depends on curriculum, 3s timeout)
   │   ├─→ 4. Fact-Checker (parallel to image fetch, 2s timeout)
   │   └─→ 5. Image Fetcher (parallel, 3s timeout)
   └─→ 3. Audio Agent (depends on script, 4s timeout)
```

**Failure Handling:**
- Per-agent timeout with exponential backoff (1 retry)
- Fallback to cached/generic content if agent fails
- Graceful degradation: Skip images if fetcher times out

---

### 4. Agent: Curriculum Planner

**Responsibility:**  
Generate structured syllabus (modules, lessons, learning objectives) tailored to user prompt and difficulty level.

**Tech Stack:**
- LLM: GPT-4-Turbo / Claude 3.5 Sonnet (via LangChain)
- Prompt Template: Few-shot examples with YAML output format
- Caching: Redis for common topics (TTL: 7 days)

**I/O Contracts:**
- **Input:** `{prompt, difficulty, duration_minutes}`
- **Output:** JSON/YAML curriculum structure:
  ```json
  {
    "title": "Quantum Computing for Beginners",
    "modules": [
      {"id": 1, "title": "Introduction", "duration": "5min", "objectives": [...]}
    ]
  }
  ```

**Failure Handling:**
- Retry once with simplified prompt
- Fallback to template-based curriculum if LLM unavailable

---

### 5. Agent: Script Writer

**Responsibility:**  
Generate engaging, concise narration text for each lesson/module, optimized for TTS conversion (clear pronunciation, pacing markers).

**Tech Stack:**
- LLM: GPT-4-Turbo with custom system prompt
- Temperature: 0.7 for creativity, max tokens: 1500/module
- Post-processing: Remove markdown artifacts, add SSML tags

**I/O Contracts:**
- **Input:** Curriculum structure + module details
- **Output:** Array of script objects:
  ```json
  [
    {"module_id": 1, "script": "Welcome to quantum computing...", "word_count": 250}
  ]
  ```

**Failure Handling:**
- Retry with reduced token limit
- Fallback to extractive summarization from Wikipedia

---

### 6. Agent: Fact-Checker

**Responsibility:**  
Validate claims in script against trusted knowledge sources, flag unsupported statements, suggest corrections.

**Tech Stack:**
- RAG Pipeline: LangChain + FAISS vector store
- Knowledge Sources:
  - Wikipedia API (real-time)
  - PubMed Central (for scientific topics)
  - Official documentation (scraped + indexed)
- Claim Extraction: spaCy NER + GPT-4 for key assertions
- Verification: Semantic similarity search (threshold: 0.85)

**I/O Contracts:**
- **Input:** Script text + domain hints
- **Output:** Validation report:
  ```json
  {
    "pass_rate": 0.92,
    "flagged_claims": [
      {"text": "Schrödinger's cat experiment", "confidence": 0.6, "source": null}
    ]
  }
  ```

**Failure Handling:**
- Skip verification if knowledge base unreachable (log warning)
- Manual review queue for low-confidence claims (<0.7)

---

### 7. Agent: Image Fetcher

**Responsibility:**  
Retrieve authentic, copyright-compliant images matching lesson topics (no AI-generated content).

**Tech Stack:**
- Primary: Unsplash API (free tier: 50 req/hr)
- Secondary: Pexels API, Pixabay API
- Search Query Generation: GPT-3.5 extracts keywords from script
- Filtering: Metadata check for license compliance, de-duplication

**I/O Contracts:**
- **Input:** Module topics + keywords
- **Output:** Image manifest:
  ```json
  [
    {
      "module_id": 1,
      "url": "https://images.unsplash.com/...",
      "attribution": "Photo by X on Unsplash",
      "license": "free"
    }
  ]
  ```

**Failure Handling:**
- Fallback chain: Unsplash → Pexels → Placeholder image
- Cache images in S3 for 30 days to reduce API calls

---

### 8. Agent: Audio Agent

**Responsibility:**  
Convert script text to natural-sounding speech with expressive prosody, support multi-language and voice selection.

**Tech Stack:**
- TTS Engine: ElevenLabs API (quality) / Azure Neural TTS (cost-efficiency)
- Fallback: Coqui TTS (open-source, self-hosted)
- Voice Selection: Map user preference to voice ID
- Output Format: MP3, 128kbps, normalized volume

**I/O Contracts:**
- **Input:** Script text + voice settings (language, gender, speed)
- **Output:** Audio file URLs:
  ```json
  [
    {"module_id": 1, "audio_url": "https://cdn.../module1.mp3", "duration_sec": 185}
  ]
  ```

**Failure Handling:**
- Retry with reduced quality settings
- Fallback to browser Web Speech API (client-side)

---

### 9. Aggregator & Validator Service

**Responsibility:**  
Assemble all agent outputs into unified course package, run quality gates (fact-check pass rate >85%, image count >50% target), generate responsive HTML with embedded audio/images.

**Tech Stack:**
- FastAPI async service
- HTML Generation: Jinja2 templates + Tailwind CSS
- Quality Checks: JSON Schema validation, content safety scan (Azure Content Moderator)
- Storage: Upload to S3 bucket with pre-signed URLs

**I/O Contracts:**
- **Input:** Agent outputs + task metadata
- **Output:** Course object:
  ```json
  {
    "course_id": "uuid",
    "html_url": "https://cdn.../course.html",
    "metadata": {"word_count": 2500, "modules": 5, "duration_min": 18},
    "quality_score": 0.89
  }
  ```

**Failure Handling:**
- Retry assembly if validation fails
- Reject course if quality score <0.75 (notify user)

---

## Agent Coordination Protocol

### Execution Model
- **Pattern:** Directed Acyclic Graph (DAG) with parallel branches
- **Queue:** Redis for lightweight tasks, RabbitMQ for complex workflows
- **Orchestration:** Celery workers (one worker pool per agent type for resource isolation)

### Synchronization
1. Orchestrator publishes task group to Redis
2. Each agent subscribes to its dedicated queue
3. Agents publish results to `results:{task_id}` key (atomic HSET)
4. Orchestrator polls Redis every 500ms for completion
5. Aggregator triggered when all required agents report success

### Timeout Strategy
- **Per-Agent Timeouts:** 2-4s (configured per agent type)
- **Global Timeout:** 10s hard limit from request submission
- **Soft Deadline:** 8s (start fallback procedures)
- **Celery Task Revocation:** Kill tasks exceeding timeout

### Fallback Chain
```
Agent Fails → Retry Once (1s delay) → Fallback Content → Skip (non-critical agents only)
```

### Monitoring
- **Health Checks:** HTTP `/health` endpoint per agent (5s interval)
- **Metrics:** Prometheus + Grafana
  - Task success rate per agent
  - p50/p95/p99 latency
  - Queue depth
- **Alerts:** PagerDuty if >10% agent failure rate or >5s avg latency

---

## Data & Content Policies

### Image Sourcing Rules
1. **Primary Sources:** Unsplash, Pexels, Pixabay (license-verified APIs only)
2. **Prohibited:** AI-generated images, stock photos without clear licenses
3. **Verification:** Automated license metadata check + monthly manual audit
4. **Attribution:** Always display photographer credit in course footer

### Fact-Checking Sources (Priority Order)
1. Official documentation (e.g., Python.org, MDN, AWS docs)
2. Wikipedia (English, stability rating >0.8)
3. PubMed Central (peer-reviewed papers)
4. University course materials (MIT OpenCourseWare, Khan Academy)
5. Industry whitepapers (with manual approval)

### Content Safety
- **Pre-Generation:** Block prompts containing hate speech, violence (OpenAI Moderation API)
- **Post-Generation:** Scan script for unsafe content (Azure Content Moderator)
- **User Reporting:** Flagging system with 24h review SLA

### Data Retention
- User prompts: 90 days (anonymized after 30 days)
- Generated courses: 1 year in S3 (transition to Glacier after 90 days)
- Agent logs: 30 days in CloudWatch

---

## Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| **End-to-End Latency (p95)** | <10s | CloudWatch + Custom Timer |
| **Curriculum Planner** | <2s | Agent-level timing |
| **Script Writer** | <3s | LLM API response time |
| **Fact-Checker** | <2s | RAG pipeline latency |
| **Image Fetcher** | <3s | API round-trip + download |
| **Audio Agent** | <4s | TTS generation time |
| **Throughput** | 1,000 RPM | API Gateway metrics |
| **Concurrent Requests** | 500 | Load test with Locust |
| **Cache Hit Rate** | >40% | Redis stats (common topics) |
| **Agent Failure Rate** | <5% | Celery task state |
| **Fact-Check Pass Rate** | >85% | Validation report aggregation |

### Caching Strategy
- **L1 (Redis):** Common topics/prompts (5min TTL, LRU eviction)
- **L2 (S3):** Generated courses (30 days)
- **L3 (CDN):** Static HTML/images (max-age=7d)
- **Invalidation:** Manual purge via admin API

---

## Phased Rollout Plan

### Phase 1: MVP (Months 1-3)
**Goal:** Launch core platform with web and mobile web support

**Deliverables:**
- Responsive web UI (React + PWA)
- All 5 agents operational
- Orchestration engine with basic DAG
- S3 + CloudFront delivery
- Single language (English), 3 voice options
- 100 RPM capacity

**Success Criteria:**
- 50 beta users generating 500 courses
- p95 latency <12s (10s stretch goal)
- Fact-check pass rate >80%

---

### Phase 2: Scale & Mobile Native (Months 4-6)
**Goal:** Native apps, multi-language, personalization

**Deliverables:**
- iOS/Android native apps (React Native)
- 10 language support + auto-detection
- User preference learning (difficulty adjustment)
- Advanced voice cloning (ElevenLabs Voice Lab)
- 500 RPM capacity
- A/B testing framework

**Success Criteria:**
- 5,000 MAU across platforms
- 70% course completion rate
- CSAT >4.2/5

---

### Phase 3: Intelligence & Analytics (Months 7-9)
**Goal:** Adaptive learning, analytics, community features

**Deliverables:**
- Real-time learning path adaptation (based on quiz performance)
- Analytics dashboard (course popularity, drop-off points)
- User feedback loop (thumbs up/down, text comments)
- Community-contributed content moderation
- Instructor mode (manual course creation + AI assist)
- 2,000 RPM capacity

**Success Criteria:**
- 20,000 MAU
- 40% repeat course generation rate
- NPS >50

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **LLM Hallucinations** | High | Medium | Multi-layered fact-checking; manual review queue; user reporting |
| **Image Copyright Violation** | High | Low | API-only sourcing; license metadata validation; legal review |
| **TTS Voice Quality Issues** | Medium | Medium | Voice quality scoring; A/B test providers; fallback to browser TTS |
| **Agent Timeout Cascades** | High | Medium | Aggressive per-agent timeouts; circuit breakers; fallback content |
| **API Cost Overruns** | Medium | High | Rate limiting; caching; switch to self-hosted TTS after 10K users |
| **Knowledge Base Stale Data** | Medium | Low | Weekly re-indexing; real-time Wikipedia API; source freshness checks |
| **Scalability Bottlenecks** | High | Medium | Horizontal agent scaling; Redis Cluster; CDN for static content |
| **Prompt Injection Attacks** | High | Low | Input sanitization; LLM guardrails; rate limiting per user |

---

## Success Metrics

### Primary KPIs (Monthly)
1. **Course Completion Rate:** >60% (users finish 80%+ of generated course)
2. **Generation Success Rate:** >95% (courses pass quality gates)
3. **User Satisfaction (CSAT):** >4.0/5 (post-course survey)
4. **Fact-Check Pass Rate:** >85% (automated validation)
5. **p95 Generation Latency:** <10s

### Secondary Metrics
- Monthly Active Users (MAU)
- Courses Generated per User (avg)
- Revenue per Course (if monetized)
- Agent Error Rate by Type
- CDN Cache Hit Ratio

### Operational Metrics
- Infrastructure Cost per Course (<$0.50 target)
- Support Ticket Volume (<2% of courses)
- Uptime (99.5% SLA)

---

## Appendix: Technology Stack Summary

| Layer | Technology | Justification |
|-------|------------|---------------|
| **Frontend** | React 18 + TypeScript | Component reusability, strong typing |
| **Mobile Web** | PWA (Workbox) | Offline support, app-like UX without stores |
| **API Gateway** | Kong / AWS API Gateway | Rate limiting, auth, monitoring |
| **Orchestrator** | FastAPI + Celery | Async Python, mature task queue |
| **Message Queue** | Redis Streams / RabbitMQ | Low-latency pub/sub, persistence |
| **LLM** | GPT-4 / Claude 3.5 | Best-in-class reasoning, JSON mode |
| **Vector Store** | FAISS / Pinecone | Fast semantic search for RAG |
| **TTS** | ElevenLabs / Azure Neural | Natural prosody, multi-voice |
| **Image API** | Unsplash + Pexels | Free tier, quality, license compliance |
| **Storage** | AWS S3 + CloudFront | Scalable object storage, global CDN |
| **Monitoring** | Prometheus + Grafana | Open-source, Kubernetes-native |
| **Logging** | ELK Stack / CloudWatch | Centralized logs, trace correlation |

---

**Document Version:** 1.0  
**Last Updated:** October 29, 2025  
**Next Review:** Post-Phase 1 Launch (Q1 2026)