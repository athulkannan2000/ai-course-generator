# Modification.md: Edit Credits System Integration

**Document Version:** 1.0  
**Date:** October 30, 2025  
**Author:** AI Course Generator Team  
**Status:** Implementation Planning

---

## Executive Summary

This document outlines the comprehensive modification plan to integrate an **Edit Credits** monetization system into the existing AI-powered course generation platform. The system addresses the critical friction point where power users (coaches, corporate trainers, educators) derive 80% of their perceived value from **course editing and refinement**, not initial generation. By implementing a micro-transaction model ($0.50-$1 per edit action), we unlock a new revenue stream while maintaining free-tier accessibility.

**Key Value Proposition:**  
Transform the platform from a one-time course generator into a **content factory** where editing = monetization, mirroring proven models from Canva's Magic Studio, Notion AI, and Figma's AI features.

---

## 1. Current System Analysis

### 1.1 Existing Architecture Overview

**Core Components (From Plan.md & Implementation):**

```
┌────────────────────────────────────────────────────────────┐
│                    CURRENT SYSTEM                           │
├────────────────────────────────────────────────────────────┤
│  User Input → Orchestrator → [5 Agents] → Course Output   │
│                                                             │
│  Agents:                                                    │
│    1. Curriculum Planner (GPT-4) - Syllabus generation    │
│    2. Script Writer (GPT-4) - Narration text              │
│    3. Fact Checker (RAG) - Claim verification             │
│    4. Image Fetcher (APIs) - Visual content               │
│    5. Audio Agent (TTS) - Voice synthesis                 │
│                                                             │
│  Output: Static course (HTML + JSON)                       │
│  Monetization: Free tier (5 courses/month)                │
│                Pro tier ($4.99, 20 courses/month)          │
└────────────────────────────────────────────────────────────┘
```

**Current Monetization (From Execution.md):**

| Tier | Price | Limit | Reality |
|------|-------|-------|---------|
| Free | $0 | 3 courses/month | Casual learners |
| Pro | $4.99/mo | 20 courses/month | Power users hit limit, manually rework courses outside platform |
| Premium | $14.99/mo | Unlimited generation | Planned (Phase 2), doesn't address editing friction |

**Critical Gap Identified:**  
- Users generate 1 course, then spend **10-40 hours** manually editing in external tools (Google Docs, Canva)
- Platform captures $0 from refinement phase despite it being **highest-value activity**
- Power users churn after hitting monthly generation limit, even though they want **editing**, not more base courses

---

### 1.2 Current Data Flow & Touch Points

**File Structure (From workspace):**
```
Resources/
├── agents/                  # ← MODIFICATION ZONE 1
│   ├── curriculum_planner.py   # Add edit_curriculum() method
│   ├── script_writer.py        # Add rephrase_script() method
│   ├── fact_checker.py         # No changes (edit reuses existing validation)
│   ├── image_fetcher.py        # Add regenerate_images() method
│   └── audio_agent.py          # Add regenerate_audio_segment() method
│
├── orchestration/           # ← MODIFICATION ZONE 2
│   └── mock_orchestrator.py    # Add EditOrchestrator class
│
├── frontend/                # ← MODIFICATION ZONE 3
│   └── mock_web_interface.py   # Add edit_course() endpoint
│
└── utils/                   # ← MODIFICATION ZONE 4
    └── mock_llm.py             # Add token counting for cost tracking
```

**Current Agent Methods (To Be Extended):**

| Agent | Current Method | New Edit Method | Credit Cost | Token Estimate |
|-------|----------------|-----------------|-------------|----------------|
| Curriculum Planner | `generate_curriculum()` | `edit_curriculum()` | 1 credit | ~800 tokens |
| Script Writer | `generate_scripts()` | `rephrase_paragraph()` | 1 credit | ~500 tokens |
| Script Writer | - | `change_tone()` | 1 credit | ~600 tokens |
| Script Writer | - | `restructure_module()` | 2 credits | ~1200 tokens |
| Image Fetcher | `fetch_images()` | `regenerate_image()` | 1 credit | N/A (API call) |
| Audio Agent | `generate_audio()` | `regenerate_segment()` | 2 credits | N/A (TTS API) |

---

## 2. Proposed Edit Credits System Architecture

### 2.1 New Components to Add

```
┌──────────────────────────────────────────────────────────────────┐
│                   MODIFIED SYSTEM (+ EDIT CREDITS)               │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────┐      ┌──────────────────┐                  │
│  │  User Input     │      │  Course Storage  │                  │
│  │  (Generate)     │──────▶  (PostgreSQL)    │                  │
│  └─────────────────┘      └────────┬─────────┘                  │
│                                     │                             │
│                                     ▼                             │
│  ┌─────────────────┐      ┌──────────────────┐                  │
│  │  User Edit      │      │ Edit Orchestrator│                  │
│  │  Request        │──────▶ (New Service)    │                  │
│  └─────────────────┘      └────────┬─────────┘                  │
│                                     │                             │
│                    ┌────────────────┼────────────────┐           │
│                    ▼                ▼                ▼           │
│           ┌─────────────┐  ┌──────────────┐  ┌────────────┐    │
│           │Credit Ledger│  │Agent Dispatch│  │Version Ctrl│    │
│           │  (Redis)    │  │(Selective Run)│  │  (Git-like)│    │
│           └──────┬──────┘  └──────┬───────┘  └─────┬──────┘    │
│                  │                │                 │            │
│                  ▼                ▼                 ▼            │
│           ┌──────────────────────────────────────────────┐      │
│           │    Payment Gateway (Stripe)                  │      │
│           │    - Credit pack purchase                    │      │
│           │    - Consumption tracking                    │      │
│           │    - Low balance notifications               │      │
│           └──────────────────────────────────────────────┘      │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

### 2.2 Database Schema Extensions

**New Tables to Add:**

```sql
-- User Credit Ledger
CREATE TABLE user_credits (
    user_id UUID PRIMARY KEY,
    balance INT NOT NULL DEFAULT 3,  -- Free tier: 3 credits/month
    total_purchased INT DEFAULT 0,
    total_consumed INT DEFAULT 0,
    last_reset_date TIMESTAMP,  -- For monthly free credit reset
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Credit Transactions
CREATE TABLE credit_transactions (
    transaction_id UUID PRIMARY KEY,
    user_id UUID REFERENCES user_credits(user_id),
    transaction_type ENUM('PURCHASE', 'CONSUMPTION', 'REFUND', 'MONTHLY_RESET'),
    amount INT NOT NULL,  -- Positive for purchase, negative for consumption
    balance_after INT NOT NULL,
    metadata JSONB,  -- {"edit_type": "rephrase_paragraph", "course_id": "..."}
    created_at TIMESTAMP DEFAULT NOW()
);

-- Edit Actions Log
CREATE TABLE edit_actions (
    edit_id UUID PRIMARY KEY,
    user_id UUID,
    course_id UUID REFERENCES courses(course_id),
    edit_type VARCHAR(50) NOT NULL,  -- e.g., 'rephrase_paragraph', 'regenerate_quiz'
    credits_consumed INT NOT NULL,
    agent_used VARCHAR(50),  -- e.g., 'script_writer', 'audio_agent'
    tokens_used INT,  -- For cost analysis
    latency_ms INT,
    success BOOLEAN,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Credit Packs (for purchase options)
CREATE TABLE credit_packs (
    pack_id VARCHAR(20) PRIMARY KEY,  -- e.g., 'PACK_10', 'PACK_50'
    credits INT NOT NULL,
    price_usd DECIMAL(6,2) NOT NULL,
    bonus_credits INT DEFAULT 0,  -- Promotional bonus
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Course Versions (Git-like version control)
CREATE TABLE course_versions (
    version_id UUID PRIMARY KEY,
    course_id UUID REFERENCES courses(course_id),
    version_number INT NOT NULL,
    parent_version_id UUID REFERENCES course_versions(version_id),
    edit_action_id UUID REFERENCES edit_actions(edit_id),
    course_data JSONB NOT NULL,  -- Full course snapshot
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_user_credits_balance ON user_credits(user_id, balance);
CREATE INDEX idx_credit_transactions_user ON credit_transactions(user_id, created_at DESC);
CREATE INDEX idx_edit_actions_course ON edit_actions(course_id, created_at DESC);
CREATE INDEX idx_course_versions_course ON course_versions(course_id, version_number DESC);
```

### 2.3 Credit Pack Pricing Strategy

**Based on Market Research (Canva, Notion AI, Figma):**

| Pack ID | Credits | Price (USD) | Cost per Credit | Bonus | Target Audience |
|---------|---------|-------------|-----------------|-------|-----------------|
| **PACK_10** | 10 | $5.00 | $0.50 | - | Trial users, hobbyists |
| **PACK_50** | 50 | $18.00 | $0.36 | +5 credits | Power users, students |
| **PACK_200** | 200 | $60.00 | $0.30 | +20 credits | Professionals, educators |
| **ENTERPRISE** | Unlimited | $299/mo | $0.00 | White-label export | Corporate trainers |

**Psychological Pricing Levers:**
1. **Micro-transaction dopamine:** $0.50 edits feel "snackable" vs. $29/mo subscription wall
2. **Scarcity & control:** Users see exact balance → reduces churn vs. opaque limits
3. **Value anchoring:** First 3 edits free → users experience ROI → 15%+ conversion
4. **Bonus credits:** Encourage bulk purchases (50-pack = 10% bonus, 200-pack = 10% bonus)

---

## 3. Implementation Plan by Component

### 3.1 Backend: Edit Orchestrator Service

**File: `Resources/orchestration/edit_orchestrator.py` (NEW)**

```python
"""
Edit Orchestrator
==================

Handles all course editing operations with credit validation and tracking.

Workflow:
1. Validate user has sufficient credits
2. Deduct credits (pre-authorization)
3. Route to appropriate agent(s)
4. Create course version snapshot
5. Commit transaction (success) or refund credits (failure)
"""

import time
import uuid
from typing import Dict, Any, Optional
from enum import Enum

class EditType(Enum):
    # Curriculum edits
    REORDER_MODULES = ("reorder_modules", 1, "curriculum_planner")
    ADD_MODULE = ("add_module", 2, "curriculum_planner")
    REMOVE_MODULE = ("remove_module", 1, "curriculum_planner")
    
    # Script edits
    REPHRASE_PARAGRAPH = ("rephrase_paragraph", 1, "script_writer")
    CHANGE_TONE = ("change_tone", 1, "script_writer")
    SIMPLIFY_LANGUAGE = ("simplify_language", 1, "script_writer")
    RESTRUCTURE_MODULE = ("restructure_module", 2, "script_writer")
    ADD_QUIZ = ("add_quiz", 2, "script_writer")
    
    # Image edits
    REGENERATE_IMAGE = ("regenerate_image", 1, "image_fetcher")
    CHANGE_IMAGE_STYLE = ("change_image_style", 1, "image_fetcher")
    
    # Audio edits
    REGENERATE_AUDIO_SEGMENT = ("regenerate_audio_segment", 2, "audio_agent")
    CHANGE_VOICE = ("change_voice", 2, "audio_agent")
    ADJUST_SPEED = ("adjust_speed", 1, "audio_agent")
    
    def __init__(self, action_name: str, credit_cost: int, agent: str):
        self.action_name = action_name
        self.credit_cost = credit_cost
        self.agent = agent


class EditOrchestrator:
    """
    Orchestrates course editing with credit management.
    """
    
    VERSION = "v1.0.0"
    EDIT_TIMEOUT_SECONDS = 5.0
    
    def __init__(self, credit_manager, agent_registry):
        self.credit_manager = credit_manager
        self.agent_registry = agent_registry
        self.edit_count = 0
        
    def execute_edit(self, user_id: str, course_id: str, 
                    edit_type: EditType, edit_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single edit action with credit validation.
        
        Returns:
            {
                "status": "SUCCESS" | "INSUFFICIENT_CREDITS" | "FAILED",
                "edit_id": "edit_...",
                "credits_consumed": 1,
                "balance_remaining": 47,
                "version_number": 3,
                "updated_content": {...},
                "latency_ms": 1234
            }
        """
        start_time = time.time()
        self.edit_count += 1
        
        edit_id = f"edit_{uuid.uuid4().hex[:16]}"
        
        # === STEP 1: Credit Pre-Authorization ===
        credit_check = self.credit_manager.pre_authorize(
            user_id=user_id,
            credits_required=edit_type.credit_cost
        )
        
        if not credit_check["sufficient"]:
            return {
                "status": "INSUFFICIENT_CREDITS",
                "edit_id": edit_id,
                "credits_required": edit_type.credit_cost,
                "balance": credit_check["balance"],
                "recommended_pack": self._recommend_pack(credit_check["balance"]),
                "latency_ms": int((time.time() - start_time) * 1000)
            }
        
        # === STEP 2: Deduct Credits (Hold) ===
        transaction = self.credit_manager.deduct_credits(
            user_id=user_id,
            amount=edit_type.credit_cost,
            metadata={
                "edit_id": edit_id,
                "edit_type": edit_type.action_name,
                "course_id": course_id,
                "status": "PENDING"
            }
        )
        
        try:
            # === STEP 3: Load Current Course Version ===
            course_data = self._load_course(course_id)
            current_version = course_data["version_number"]
            
            # === STEP 4: Route to Appropriate Agent ===
            agent = self.agent_registry.get_agent(edit_type.agent)
            
            agent_result = self._execute_agent_edit(
                agent=agent,
                edit_type=edit_type,
                course_data=course_data,
                edit_params=edit_params
            )
            
            if agent_result["status"] != "SUCCESS":
                # Refund credits on failure
                self.credit_manager.refund_credits(transaction["transaction_id"])
                return {
                    "status": "FAILED",
                    "edit_id": edit_id,
                    "error": agent_result["error"],
                    "credits_refunded": edit_type.credit_cost,
                    "latency_ms": int((time.time() - start_time) * 1000)
                }
            
            # === STEP 5: Create Version Snapshot ===
            updated_course = self._apply_edit_to_course(
                course_data=course_data,
                edit_result=agent_result,
                edit_type=edit_type
            )
            
            new_version = self._save_course_version(
                course_id=course_id,
                parent_version=current_version,
                edit_action_id=edit_id,
                course_data=updated_course
            )
            
            # === STEP 6: Commit Transaction ===
            self.credit_manager.commit_transaction(
                transaction_id=transaction["transaction_id"],
                metadata={
                    "status": "SUCCESS",
                    "version_number": new_version["version_number"],
                    "tokens_used": agent_result.get("tokens_used", 0)
                }
            )
            
            # === STEP 7: Log Edit Action ===
            self._log_edit_action(
                edit_id=edit_id,
                user_id=user_id,
                course_id=course_id,
                edit_type=edit_type,
                agent_result=agent_result,
                success=True
            )
            
            return {
                "status": "SUCCESS",
                "edit_id": edit_id,
                "credits_consumed": edit_type.credit_cost,
                "balance_remaining": transaction["balance_after"],
                "version_number": new_version["version_number"],
                "updated_content": agent_result["updated_content"],
                "tokens_used": agent_result.get("tokens_used", 0),
                "latency_ms": int((time.time() - start_time) * 1000)
            }
            
        except Exception as e:
            # Refund on any exception
            self.credit_manager.refund_credits(transaction["transaction_id"])
            return {
                "status": "FAILED",
                "edit_id": edit_id,
                "error": str(e),
                "credits_refunded": edit_type.credit_cost,
                "latency_ms": int((time.time() - start_time) * 1000)
            }
    
    def _execute_agent_edit(self, agent, edit_type: EditType, 
                           course_data: Dict, edit_params: Dict) -> Dict[str, Any]:
        """Route edit to specific agent method."""
        method_name = edit_type.action_name
        
        if hasattr(agent, method_name):
            method = getattr(agent, method_name)
            return method(course_data=course_data, **edit_params)
        else:
            return {
                "status": "FAILED",
                "error": f"Agent {edit_type.agent} does not support {method_name}"
            }
    
    def _recommend_pack(self, current_balance: int) -> Dict[str, Any]:
        """Recommend credit pack based on current balance."""
        if current_balance == 0:
            return {"pack_id": "PACK_10", "credits": 10, "price": 5.00}
        elif current_balance < 5:
            return {"pack_id": "PACK_50", "credits": 50, "price": 18.00}
        else:
            return {"pack_id": "PACK_200", "credits": 200, "price": 60.00}
```

**Key Design Decisions:**

1. **Pre-authorization + Deduction:** Credits deducted before agent execution to prevent race conditions
2. **Automatic Refund:** Failed edits automatically refund credits (builds trust)
3. **Version Control:** Git-like snapshots allow undo/redo (future feature)
4. **Token Tracking:** Log LLM tokens for cost analysis and future dynamic pricing
5. **Timeout Protection:** 5-second edit timeout (vs. 10s for full generation)

---

### 3.2 Agent Extensions

**Modification: `Resources/agents/script_writer.py`**

```python
# === ADD TO EXISTING ScriptWriterAgent CLASS ===

def rephrase_paragraph(self, course_data: Dict[str, Any], 
                      module_id: int, paragraph_index: int,
                      new_style: str = "simpler") -> Dict[str, Any]:
    """
    Rephrase a specific paragraph within a module.
    
    Cost: 1 credit (~500 tokens)
    
    Args:
        course_data: Full course JSON
        module_id: Target module (1, 2, 3...)
        paragraph_index: Paragraph position (0-indexed)
        new_style: "simpler", "more_formal", "more_engaging", "shorter"
    
    Returns:
        {
            "status": "SUCCESS",
            "updated_content": {
                "module_id": 2,
                "paragraph_index": 0,
                "old_text": "...",
                "new_text": "...",
                "readability_before": 7.2,
                "readability_after": 5.8
            },
            "tokens_used": 523
        }
    """
    start_time = time.time()
    
    # Extract target paragraph
    modules = course_data.get("script", {}).get("modules", [])
    target_module = next((m for m in modules if m["module_id"] == module_id), None)
    
    if not target_module:
        return {"status": "FAILED", "error": f"Module {module_id} not found"}
    
    script_text = target_module.get("script_text", "")
    paragraphs = script_text.split("\n\n")
    
    if paragraph_index >= len(paragraphs):
        return {"status": "FAILED", "error": f"Paragraph {paragraph_index} out of range"}
    
    old_text = paragraphs[paragraph_index]
    
    # Construct edit prompt
    style_instructions = {
        "simpler": "Use shorter sentences and common words. Target 6th-grade reading level.",
        "more_formal": "Use academic tone and precise terminology.",
        "more_engaging": "Add rhetorical questions, vivid examples, and conversational tone.",
        "shorter": "Condense to half the length while preserving key information."
    }
    
    prompt = f"""Rewrite the following paragraph to make it {new_style}.

Style Goal: {style_instructions.get(new_style, "Improve clarity")}

Original Paragraph:
{old_text}

Rewritten Paragraph:"""
    
    # Call LLM
    llm_response = self.llm.generate(
        prompt=prompt,
        max_tokens=300,
        response_format="text"
    )
    
    new_text = llm_response["content"].strip()
    
    # Calculate readability scores
    old_readability = self._calculate_readability(old_text)
    new_readability = self._calculate_readability(new_text)
    
    # Update course data (return modified section, not full course)
    return {
        "status": "SUCCESS",
        "updated_content": {
            "module_id": module_id,
            "paragraph_index": paragraph_index,
            "old_text": old_text,
            "new_text": new_text,
            "readability_before": old_readability,
            "readability_after": new_readability,
            "word_count_before": len(old_text.split()),
            "word_count_after": len(new_text.split())
        },
        "tokens_used": llm_response["tokens_used"],
        "latency_ms": int((time.time() - start_time) * 1000)
    }


def change_tone(self, course_data: Dict[str, Any], 
                module_id: int, new_tone: str) -> Dict[str, Any]:
    """
    Change the tone of an entire module.
    
    Cost: 1 credit (~600 tokens)
    
    Args:
        new_tone: "formal", "casual", "humorous", "motivational"
    """
    # Similar implementation to rephrase_paragraph but operates on full module
    pass


def restructure_module(self, course_data: Dict[str, Any],
                      module_id: int, new_structure: str) -> Dict[str, Any]:
    """
    Restructure module content (e.g., add intro/conclusion, reorder points).
    
    Cost: 2 credits (~1200 tokens, more complex)
    """
    pass


def add_quiz(self, course_data: Dict[str, Any],
            module_id: int, num_questions: int = 3) -> Dict[str, Any]:
    """
    Generate quiz questions for a module.
    
    Cost: 2 credits (~1000 tokens + validation)
    """
    pass
```

**Similar Extensions for Other Agents:**

| Agent File | New Method | Credit Cost | Implementation Notes |
|------------|------------|-------------|---------------------|
| `curriculum_planner.py` | `edit_curriculum()` | 1 | Reorder/add/remove modules |
| `image_fetcher.py` | `regenerate_image()` | 1 | New keyword search, track API costs |
| `audio_agent.py` | `regenerate_audio_segment()` | 2 | TTS expensive, track ElevenLabs usage |
| `audio_agent.py` | `change_voice()` | 2 | Regenerate with different voice_id |

---

### 3.3 Frontend: UI/UX Integration

**Modification: `Resources/frontend/mock_web_interface.py`**

```python
# === ADD TO MockWebInterface CLASS ===

def edit_course(self, user_id: str, course_id: str, 
               edit_type: str, edit_params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute course edit with credit validation.
    
    New endpoint: POST /api/v1/course/{course_id}/edit
    """
    # Route to EditOrchestrator
    edit_orchestrator = self.orchestrator.get_edit_orchestrator()
    
    result = edit_orchestrator.execute_edit(
        user_id=user_id,
        course_id=course_id,
        edit_type=EditType[edit_type.upper()],
        edit_params=edit_params
    )
    
    return result


def get_user_credits(self, user_id: str) -> Dict[str, Any]:
    """
    Get user's current credit balance.
    
    New endpoint: GET /api/v1/user/{user_id}/credits
    """
    return {
        "balance": 47,
        "monthly_free": 3,
        "next_reset": "2025-11-01",
        "total_consumed_this_month": 12,
        "lifetime_purchased": 250
    }


def purchase_credit_pack(self, user_id: str, pack_id: str,
                        payment_method_id: str) -> Dict[str, Any]:
    """
    Purchase credit pack via Stripe.
    
    New endpoint: POST /api/v1/credits/purchase
    """
    # Stripe integration (mocked here)
    pack_details = {
        "PACK_10": {"credits": 10, "price": 5.00},
        "PACK_50": {"credits": 55, "price": 18.00},  # +5 bonus
        "PACK_200": {"credits": 220, "price": 60.00}  # +20 bonus
    }
    
    pack = pack_details.get(pack_id)
    
    # Mock Stripe charge
    charge_result = {
        "status": "SUCCESS",
        "transaction_id": f"txn_{uuid.uuid4().hex[:16]}",
        "credits_added": pack["credits"],
        "amount_charged_usd": pack["price"],
        "new_balance": 57  # 47 + 10
    }
    
    return charge_result
```

**UI Mockup for Edit Interface:**

```html
<!-- Course Editor View -->
<div class="course-editor">
    <!-- Credit Balance Indicator (Top Navbar) -->
    <div class="credit-balance">
        🪙 Credits: <strong>47</strong>
        <button onclick="showCreditShop()">Buy More</button>
        <span class="low-balance-warning" *ngIf="balance < 10">
            ⚠️ Running low! <a href="/credits/shop">Top up now</a>
        </span>
    </div>
    
    <!-- Course Content with Edit Actions -->
    <div class="module">
        <h2>Module 1: What is Photosynthesis?</h2>
        <p id="para-1-0">
            Photosynthesis is nature's ultimate solar power system...
        </p>
        
        <!-- Edit Toolbar (appears on hover/selection) -->
        <div class="edit-toolbar">
            <button onclick="rephraseText('para-1-0', 'simpler')" 
                    data-credits="1">
                🪄 Simplify (1 credit)
            </button>
            <button onclick="rephraseText('para-1-0', 'more_engaging')" 
                    data-credits="1">
                ✨ Make Engaging (1 credit)
            </button>
            <button onclick="changeTone(1, 'humorous')" 
                    data-credits="1">
                😄 Add Humor (1 credit)
            </button>
        </div>
    </div>
    
    <!-- Audio Regeneration -->
    <div class="audio-section">
        <audio controls src="module_1.mp3"></audio>
        <button onclick="regenerateAudio(1, 'adam')" data-credits="2">
            🎙️ Change to Male Voice (2 credits)
        </button>
        <button onclick="adjustSpeed(1, 1.2)" data-credits="1">
            ⚡ Speed Up (1 credit)
        </button>
    </div>
</div>

<!-- Credit Purchase Modal -->
<div class="credit-shop-modal">
    <h2>Buy Edit Credits</h2>
    
    <div class="pack-option recommended">
        <h3>50 Credits + 5 Bonus</h3>
        <p class="price">$18.00 <span class="unit-price">($0.36 per credit)</span></p>
        <p class="value">✨ Best Value - Save 28%</p>
        <button onclick="purchasePack('PACK_50')">Buy Now</button>
    </div>
    
    <div class="pack-option">
        <h3>10 Credits</h3>
        <p class="price">$5.00 <span class="unit-price">($0.50 per credit)</span></p>
        <button onclick="purchasePack('PACK_10')">Buy Now</button>
    </div>
    
    <div class="pack-option enterprise">
        <h3>Unlimited Edits</h3>
        <p class="price">$299/month</p>
        <p class="features">+ White-label export + API access</p>
        <button onclick="contactSales()">Contact Sales</button>
    </div>
</div>
```

---

### 3.4 Instrumentation & Analytics

**New Tracking Events:**

```python
# Add to Resources/utils/analytics.py (NEW FILE)

class EditAnalytics:
    """Track edit actions for optimization."""
    
    EVENTS = {
        # User actions
        "EDIT_BUTTON_CLICKED": "User clicked edit button",
        "EDIT_SUBMITTED": "Edit request sent to backend",
        "EDIT_COMPLETED": "Edit successfully applied",
        "EDIT_FAILED": "Edit failed (refund issued)",
        "INSUFFICIENT_CREDITS": "User blocked by credit limit",
        
        # Credit lifecycle
        "CREDIT_SHOP_VIEWED": "User viewed credit purchase page",
        "PACK_SELECTED": "User selected credit pack",
        "PURCHASE_COMPLETED": "Credit purchase successful",
        "PURCHASE_FAILED": "Payment failed",
        "LOW_BALANCE_WARNING": "Balance < 10 warning shown",
        
        # Engagement
        "VERSION_REVERTED": "User undid an edit (future feature)",
        "COURSE_EXPORTED": "User exported edited course",
        "EDIT_PREVIEW": "User previewed edit before applying"
    }
    
    @staticmethod
    def track_edit_action(user_id: str, edit_type: str, 
                         credits_consumed: int, success: bool):
        """Send to analytics pipeline (Mixpanel, Amplitude, etc.)"""
        event_data = {
            "user_id": user_id,
            "event": "EDIT_COMPLETED" if success else "EDIT_FAILED",
            "properties": {
                "edit_type": edit_type,
                "credits_consumed": credits_consumed,
                "success": success,
                "timestamp": time.time()
            }
        }
        # Send to analytics service
        print(f"[ANALYTICS] {event_data}")
```

**Dashboard Metrics to Monitor:**

| Metric | Description | Target | Tracking Method |
|--------|-------------|--------|-----------------|
| **Edit Conversion Rate** | % of users who make ≥1 edit after first course | ≥40% | User cohort analysis |
| **Credits Per User (Avg)** | Average credits consumed per active user | 15-20/month | Transaction logs |
| **Pack Purchase Rate** | % of edit users who buy credits | ≥15% | Conversion funnel |
| **Edit-to-Generate Ratio** | Edits per generated course | 3-5x | Action logs |
| **Most Popular Edits** | Top 5 edit types by volume | - | Edit action frequency |
| **Failed Edit Rate** | % of edits that error and refund | <3% | Error logs |
| **Low Balance CTR** | % who click "Buy More" when balance < 10 | ≥30% | UI click tracking |
| **Credit Expiration** | % of purchased credits never used | <20% | Transaction + expiry logs |

---

## 4. Phased Rollout Strategy

### 4.1 Phase 1: Core Infrastructure (Weeks 1-2)

**Deliverables:**
- ✅ Database schema deployed (5 new tables)
- ✅ `EditOrchestrator` class implemented
- ✅ Credit ledger system with pre-auth/deduct/refund logic
- ✅ Token counting added to `MockLLM` for cost tracking
- ✅ Unit tests for credit transactions (100 test cases)

**Success Criteria:**
- Zero-downtime schema migration
- Credit transactions pass ACID compliance tests
- Refund logic tested under race conditions

---

### 4.2 Phase 2: Agent Extensions (Weeks 3-4)

**Deliverables:**
- ✅ `ScriptWriterAgent` extended with 4 edit methods:
  - `rephrase_paragraph()` (1 credit)
  - `change_tone()` (1 credit)
  - `restructure_module()` (2 credits)
  - `add_quiz()` (2 credits)
- ✅ `AudioAgent` extended:
  - `regenerate_audio_segment()` (2 credits)
  - `change_voice()` (2 credits)
- ✅ `ImageFetcher` extended:
  - `regenerate_image()` (1 credit)
- ✅ Integration tests: Edit → Version snapshot → Undo

**Success Criteria:**
- All edit methods execute in <5s (p95)
- Token usage matches estimates (±20%)
- Edit quality validated by human raters (CSAT ≥4.0)

---

### 4.3 Phase 3: Frontend & UX (Weeks 5-6)

**Deliverables:**
- ✅ Credit balance indicator in navbar (live WebSocket updates)
- ✅ Inline edit toolbar for text selections
- ✅ Credit shop modal with 3 pack options
- ✅ Stripe integration for payment processing
- ✅ Low balance warning (< 10 credits) with 1-click top-up
- ✅ Edit preview before committing (future enhancement)

**Success Criteria:**
- Edit button → completion flow <10 seconds
- Payment success rate ≥98%
- Mobile-responsive edit interface

---

### 4.4 Phase 4: Pilot Launch (Week 7-8)

**Cohort Selection:**
- **Size:** 100 users (top 20% by engagement from existing user base)
- **Criteria:** Generated ≥5 courses, spent >10 min per course
- **Invitation:** Email + in-app banner
- **Free Credits:** 10 bonus credits to trial system

**A/B Testing Groups:**
| Group | Pack Pricing | Edit UI | Goal |
|-------|--------------|---------|------|
| **A (Control)** | $5 / $18 / $60 | Standard toolbar | Baseline conversion |
| **B (Variant 1)** | $4 / $15 / $50 | Simplified 3-button UI | Test price sensitivity |
| **C (Variant 2)** | $5 / $18 / $60 | Preview before commit | Test confidence impact |

**Monitoring:**
- Real-time dashboard tracking all Phase 3 metrics
- Daily reviews for critical issues (payment failures, refund spikes)
- User interviews (10 users/week) for qualitative feedback

**Week 8 Go/No-Go Decision:**
- ✅ **GO** if:
  - Edit conversion rate ≥30%
  - Pack purchase rate ≥12%
  - Failed edit rate <5%
  - CSAT ≥3.8/5.0
- ⚠️ **HOLD** if purchase rate <10% → revisit pricing
- 🛑 **ROLLBACK** if failed edit rate >10% or payment issues

---

### 4.5 Phase 5: Full Rollout (Week 9+)

**Gradual Rollout:**
- **Week 9:** 10% of user base (cohort: high engagement)
- **Week 10:** 50% of user base
- **Week 11:** 100% of users + public announcement

**Marketing Campaign:**
- Blog post: "Introducing Edit Credits: Refine Your Courses Like a Pro"
- Email sequence:
  - Day 0: Feature announcement + 5 free bonus credits
  - Day 3: Tutorial video (2-min YouTube short)
  - Day 7: Case study (user who improved course quality by 40%)
- Social proof: Display edit count badges ("🏆 Power Editor: 50+ edits")

**Support Playbook:**
- FAQ page: "How do Edit Credits work?"
- In-app tooltips on first edit action
- 24-hour support SLA for payment issues
- Refund policy: Full refund if unused credits within 30 days

---

## 5. Risk Mitigation & Contingencies

### 5.1 Technical Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **Credit Race Conditions** | Users charged 2x for same edit | Medium | Idempotency keys on all transactions; Redis distributed locks |
| **LLM Token Cost Overruns** | Edit costs 3x estimate → poor margins | High | Pre-calculate token budgets; hard limits at 2000 tokens/edit |
| **Agent Timeout Failures** | Edits take >5s, poor UX | Medium | Aggressive timeouts; cache common edits (e.g., "simplify") |
| **Version Storage Explosion** | 1M edits = 10GB/course | Low | Compress JSON; only store diffs after 10 versions |
| **Payment Gateway Downtime** | Stripe outage blocks purchases | Low | Graceful degradation: allow edits on credit, settle later |

**Monitoring Alerts:**
- 🔴 **P0 Alert:** Failed edit rate >5% OR payment success <95%
- 🟡 **P1 Alert:** Avg edit latency >3s OR refund rate >2%
- 🟢 **P2 Alert:** Credit purchase conversion <10% (weekly review)

---

### 5.2 Business Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| **Low Adoption (<10% use edits)** | Revenue goal missed | Medium | Reduce friction: 1-click edits, tutorial overlays, influencer demos |
| **Credit Hoarding (unused credits)** | Cash flow issue, regulatory concern | Medium | 12-month expiry policy; monthly "use it or lose it" nudges |
| **Cannibalization of Pro Tier** | Users buy credits instead of subscription | High | Bundle: Pro tier includes 50 credits/month + unlimited generation |
| **Pricing Backlash ("Nickel-and-diming")** | Negative reviews, churn | Medium | Transparent pricing; generous free tier (3 edits/month); refund policy |
| **Power Users Exploit Loopholes** | Batch edits, automation scripts | Low | Rate limiting (10 edits/hour); detect bot patterns; CAPTCHA for bulk |

**Contingency Plans:**
- **Scenario A:** If purchase rate <8% by Week 10 → Launch "Starter Pack" ($2 for 5 credits)
- **Scenario B:** If churn spikes >5% → Increase free monthly credits to 5
- **Scenario C:** If ARPU drops → Introduce premium edits (e.g., "AI Tutor Mode" = 5 credits)

---

## 6. Success Metrics & KPIs

### 6.1 Financial Targets (6-Month Horizon)

| Metric | Baseline (Pre-Edit Credits) | Target (6 Months Post-Launch) | Stretch Goal |
|--------|---------------------------|------------------------------|--------------|
| **ARPU (Avg Revenue Per User)** | $0.80/month (Pro tier only) | $2.50/month | $4.00/month |
| **Edit Credits Revenue** | $0 | 40% of total revenue | 60% of total revenue |
| **Conversion Rate (Free → Paid)** | 5% (Pro tier) | 20% (Pro + Credits) | 30% |
| **Monthly Credit Sales** | $0 | $5,000 | $15,000 |
| **LTV (6-month)** | $4.80 | $15.00 | $24.00 |
| **CAC Payback Period** | 6 months | 3 months | 2 months |

**Break-Even Analysis:**
```
Cost per Edit:
- LLM tokens (avg 700): $0.014
- TTS (for audio edits): $0.06
- Infrastructure overhead: $0.02
- Payment processing (2.9% + $0.30): ~$0.17 (for $5 pack)
────────────────────────
Total cost per edit: ~$0.08

Revenue per credit: $0.50 (10-pack) to $0.30 (200-pack)
Gross margin: 84% (10-pack) to 73% (200-pack) ✅

Break-even: 500 credit purchases/month = $2,500 revenue
Target: 2,000 credit purchases/month = $10,000 revenue by Month 6
```

---

### 6.2 User Engagement Metrics

| Metric | Baseline | Target (3 Months) | Measurement |
|--------|----------|-------------------|-------------|
| **Edit Adoption Rate** | 0% | 45% of active users | % who make ≥1 edit |
| **Edits Per Course** | 0 | 3.5 edits | Avg edits per generated course |
| **Edit Session Duration** | N/A | 8 minutes | Avg time spent in editor |
| **Edit-to-Export Ratio** | N/A | 70% | % of edited courses that get exported |
| **Repeat Edit Users (Monthly)** | N/A | 60% | % who edit in 2+ consecutive months |
| **Net Promoter Score (Edit Users)** | N/A | ≥50 | Post-edit survey |

---

### 6.3 Operational Metrics

| Metric | Target | Alert Threshold | Dashboard |
|--------|--------|-----------------|-----------|
| **Edit Success Rate** | ≥97% | <95% | Real-time |
| **Avg Edit Latency (p95)** | <3s | >5s | Real-time |
| **Credit Refund Rate** | <2% | >5% | Daily |
| **Payment Success Rate** | ≥98% | <96% | Real-time |
| **Support Tickets (Edit-Related)** | <5% of edits | >10% | Weekly |
| **False Positive (Double Charge)** | <0.1% | >0.5% | Daily |

---

## 7. Documentation & Developer Handoff

### 7.1 API Documentation (OpenAPI Spec)

```yaml
# OpenAPI 3.0 Spec for Edit Credits API

/api/v1/course/{course_id}/edit:
  post:
    summary: Execute course edit action
    parameters:
      - name: course_id
        in: path
        required: true
        schema:
          type: string
    requestBody:
      content:
        application/json:
          schema:
            type: object
            properties:
              edit_type:
                type: string
                enum: [rephrase_paragraph, change_tone, regenerate_audio_segment, ...]
              edit_params:
                type: object
                properties:
                  module_id:
                    type: integer
                  paragraph_index:
                    type: integer
                  new_style:
                    type: string
    responses:
      200:
        description: Edit completed successfully
        content:
          application/json:
            schema:
              type: object
              properties:
                status:
                  type: string
                  enum: [SUCCESS, INSUFFICIENT_CREDITS, FAILED]
                credits_consumed:
                  type: integer
                balance_remaining:
                  type: integer
      402:
        description: Insufficient credits
      500:
        description: Edit failed (credits refunded)

/api/v1/credits/purchase:
  post:
    summary: Purchase credit pack
    requestBody:
      content:
        application/json:
          schema:
            type: object
            properties:
              pack_id:
                type: string
                enum: [PACK_10, PACK_50, PACK_200]
              payment_method_id:
                type: string
    responses:
      200:
        description: Purchase successful
```

---

### 7.2 Testing Checklist

**Unit Tests (100+ tests):**
- ✅ Credit pre-authorization logic
- ✅ Deduct/refund transaction integrity
- ✅ Concurrent edit requests (race conditions)
- ✅ Token counting accuracy (±10%)
- ✅ Agent method routing
- ✅ Version snapshot creation

**Integration Tests (50+ tests):**
- ✅ End-to-end edit flow: API → Agent → DB → Response
- ✅ Stripe payment webhook handling
- ✅ Refund triggers on agent failure
- ✅ Low balance warning display
- ✅ Monthly free credit reset

**Load Tests:**
- ✅ 100 concurrent edits/second
- ✅ 1,000 credit purchases/hour
- ✅ Database connection pool under stress

**User Acceptance Tests (UAT):**
- ✅ 10 beta testers complete 5 edits each
- ✅ Payment flow on mobile Safari
- ✅ Edit preview renders correctly
- ✅ Error messages are user-friendly

---

## 8. Post-Launch Optimization Roadmap

### 8.1 Quick Wins (Months 1-2)

1. **Edit Templates Library**
   - Pre-built edit actions: "Make this funnier", "Add real-world example"
   - 1-click application (still costs credits)
   - Reduces decision fatigue

2. **Bulk Edit Discounts**
   - "Edit 5 paragraphs for 4 credits" (20% discount)
   - Encourages deeper engagement

3. **Edit Leaderboard**
   - Gamification: "Top Editor of the Month" badge
   - Social proof drives adoption

4. **Undo/Redo (Version Control)**
   - Git-like interface: revert to any past version
   - No credit cost for reverting (builds trust)

---

### 8.2 Strategic Features (Months 3-6)

1. **AI Edit Suggestions**
   - Platform analyzes course, suggests edits: "This paragraph is too complex for 12-year-olds"
   - Upsell opportunity: "Accept suggestion (1 credit)"

2. **Collaborative Editing**
   - Team workspaces share credit pool
   - Enterprise feature ($299/mo unlimited)

3. **Dynamic Pricing (Surge Credits)**
   - Off-peak edits cost 0.5 credits (nights/weekends)
   - Balances server load

4. **Edit Analytics Dashboard**
   - Show users: "You improved readability by 30%"
   - Justifies credit spend with data

5. **Premium Edit Types**
   - "Expert Review" (5 credits): Human fact-checker validates content
   - "Voice Cloning" (10 credits): Custom TTS voice

---

## 9. Conclusion & Next Steps

### 9.1 Implementation Summary

**Total Engineering Effort:** 6-8 weeks (2 backend engineers, 1 frontend engineer)

**Dependencies:**
- Stripe account setup (1 week legal/finance approval)
- Database schema migration (coordinate with DevOps)
- Agent refactoring (parallel work with existing roadmap)

**Go-Live Date:** Week 9 (target: December 15, 2025)

---

### 9.2 Immediate Action Items

| Action | Owner | Deadline | Status |
|--------|-------|----------|--------|
| **Database Schema Review** | Backend Lead | Nov 5 | 🟡 In Progress |
| **EditOrchestrator Implementation** | Backend Eng 1 | Nov 12 | ⚪ Not Started |
| **Agent Extensions (Script Writer)** | Backend Eng 2 | Nov 15 | ⚪ Not Started |
| **Credit UI Mockups** | Design Team | Nov 8 | ⚪ Not Started |
| **Stripe Integration** | Backend Eng 1 | Nov 20 | ⚪ Not Started |
| **Unit Test Suite** | QA Team | Nov 22 | ⚪ Not Started |
| **Pilot Cohort Selection** | Product Manager | Nov 25 | ⚪ Not Started |
| **Launch Marketing Materials** | Marketing | Dec 1 | ⚪ Not Started |

---

### 9.3 Approval & Sign-Off

**Stakeholders:**
- [ ] Engineering Lead (Technical Feasibility)
- [ ] Product Manager (Business Case)
- [ ] Finance (Pricing Model)
- [ ] Legal (Payment Compliance)
- [ ] Customer Success (Support Readiness)

**Approval Date:** ___________________

**Signed:** ___________________

---

## Appendix A: Real-World Analogies (Expanded)

| Product | Free Tier | Paid Mechanic | Revenue Model | Key Insight |
|---------|-----------|---------------|---------------|-------------|
| **Canva** | 5 designs/month | "Magic Studio" AI edits cost Pro credits | $12.99/mo Pro or $1/edit | Users pay for polish, not creation |
| **Notion AI** | 50 AI responses | Additional responses via add-on | $10/month unlimited | Metered usage converts better than hard caps |
| **Figma** | 3 editors | "FigJam AI" features gated by org credits | Enterprise pricing | B2B loves consumption-based billing |
| **Descript Overdub** | 10 free minutes | Pay-per-minute voice cloning | $0.08/minute | Outcome pricing (voice quality) > time-based |
| **Midjourney** | 25 images | Fast mode costs credits | $10/mo for 200 images | Scarcity (limited credits) drives urgency |

**Takeaway for Our Platform:**  
Users will pay $0.50-$1 per edit because they've already invested time in the base course. Editing = **commitment**, and committed users convert.

---

## Appendix B: Sample User Journey

**Persona:** Sarah, Corporate Trainer  
**Goal:** Create compliance training course for 200 employees

### Journey Without Edit Credits:
1. Generates course in 5 seconds ✅
2. Realizes tone is too formal for her audience ❌
3. Copies content to Google Docs
4. Manually rewrites 20 paragraphs (3 hours)
5. Loses formatting, images, audio sync
6. **Outcome:** Frustrated, considers canceling subscription

### Journey With Edit Credits:
1. Generates course in 5 seconds ✅
2. Clicks "Make More Casual" on 15 paragraphs (15 credits, 5 minutes) ✅
3. Regenerates 2 audio segments with different voice (4 credits, 2 minutes) ✅
4. Adds 3 quiz questions (6 credits, 3 minutes) ✅
5. Exports polished course directly from platform ✅
6. **Outcome:** Saves 2.5 hours, buys 200-credit pack ($60), refers 5 colleagues

**Revenue Captured:** $60 (vs. $0 in old model)  
**User Satisfaction:** 9/10 (vs. 5/10)

---

**END OF DOCUMENT**
