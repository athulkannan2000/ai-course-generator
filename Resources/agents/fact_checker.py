"""
Fact-Checker Agent
==================

Validates claims in scripts against trusted knowledge sources using RAG pipeline.

Tech Stack (Simulated):
- RAG: LangChain + FAISS vector store
- Knowledge Sources: Wikipedia, PubMed, official docs
- Claim Extraction: spaCy NER + GPT-4
- Verification: Semantic similarity (threshold: 0.85)

Performance Target: <2s latency
"""

import time
import hashlib
from typing import Dict, Any, List, Tuple
from ..utils.mock_llm import get_mock_llm, get_mock_embedding_model


class FactCheckerAgent:
    """
    Agent responsible for validating factual claims in scripts.
    
    Input:
        {
            "script_modules": [...],  # From Script Writer
            "domain_hints": ["biology", "science"]
        }
    
    Output:
        {
            "total_claims_extracted": 18,
            "claims_verified": 17,
            "claims_flagged": 1,
            "pass_rate": 0.944,
            "validation_results": [
                {
                    "claim_id": 1,
                    "claim_text": "Plants make their own food",
                    "verification_status": "VERIFIED",
                    "confidence_score": 0.98,
                    "sources": ["Wikipedia:Photosynthesis"]
                }
            ]
        }
    """
    
    VERSION = "v1.0"
    MODEL = "gpt-4"
    SIMILARITY_THRESHOLD = 0.85
    CONFIDENCE_THRESHOLD_LOW = 0.70
    CONFIDENCE_THRESHOLD_MEDIUM = 0.85
    TIMEOUT_SECONDS = 2.0
    
    # Mock knowledge base
    KNOWLEDGE_BASE = {
        "photosynthesis": [
            "Photosynthesis is a process used by plants to convert light energy into chemical energy.",
            "Plants produce oxygen as a byproduct of photosynthesis.",
            "Chlorophyll is a green pigment found in chloroplasts that captures sunlight.",
            "The main ingredients for photosynthesis are sunlight, water, and carbon dioxide.",
            "Photosynthesis produces glucose (sugar) as the primary energy source for plants.",
            "Stomata are tiny pores on plant leaves that allow gas exchange.",
            "Plants produce approximately 50% of Earth's atmospheric oxygen through photosynthesis.",
            "The word photosynthesis comes from Greek: photo (light) and synthesis (putting together)."
        ],
        "quantum_computing": [
            "Qubits are the basic unit of quantum information.",
            "Quantum computers use superposition to process multiple states simultaneously.",
            "Quantum entanglement allows qubits to be correlated across distances.",
            "Quantum computers excel at optimization and cryptography problems."
        ],
        "general": [
            "Water is essential for all known forms of life.",
            "The Earth orbits the Sun once every 365.25 days.",
            "DNA carries genetic information in living organisms."
        ]
    }
    
    def __init__(self):
        self.llm = get_mock_llm(model=self.MODEL, temperature=0.3)
        self.embedding_model = get_mock_embedding_model()
        self.call_count = 0
        
    def verify_facts(self, script_modules: List[Dict[str, Any]], 
                    domain_hints: List[str] = None) -> Dict[str, Any]:
        """
        Verify all factual claims in script modules.
        
        Returns validation report with flagged claims.
        """
        start_time = time.time()
        self.call_count += 1
        
        # Extract all claims from scripts
        all_claims = []
        for module in script_modules:
            script_text = module.get("script_text", "")
            module_claims = self._extract_claims(script_text, module.get("module_id"))
            all_claims.extend(module_claims)
        
        # Determine knowledge domain
        domain = self._infer_domain(domain_hints, all_claims)
        
        # Load relevant knowledge base
        knowledge_sources = self._load_knowledge_base(domain)
        
        # Verify each claim
        validation_results = []
        for claim in all_claims:
            verification = self._verify_single_claim(claim, knowledge_sources)
            validation_results.append(verification)
        
        # Calculate statistics
        verified_count = sum(1 for v in validation_results 
                           if v["verification_status"] == "VERIFIED")
        flagged_count = sum(1 for v in validation_results 
                          if v["verification_status"] == "FLAGGED")
        pass_rate = verified_count / len(validation_results) if validation_results else 1.0
        
        # Quality assessment
        quality = self._assess_quality(validation_results, pass_rate)
        
        result = {
            "total_claims_extracted": len(all_claims),
            "claims_verified": verified_count,
            "claims_flagged": flagged_count,
            "overall_pass_rate": round(pass_rate, 3),
            "validation_results": validation_results,
            "quality_assessment": quality,
            "knowledge_sources": list(knowledge_sources.keys()),
            "agent_version": self.VERSION,
            "model": self.MODEL,
            "latency_ms": int((time.time() - start_time) * 1000)
        }
        
        return result
    
    def _extract_claims(self, text: str, module_id: int) -> List[Dict[str, Any]]:
        """
        Extract factual claims from text.
        
        Uses pattern matching + NER (simplified version of spaCy).
        """
        claims = []
        claim_id = 1
        
        # Split into sentences
        sentences = text.replace('!', '.').replace('?', '.').split('.')
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:  # Skip very short sentences
                continue
            
            # Identify factual statements (simple heuristics)
            is_factual = any(pattern in sentence.lower() for pattern in [
                'is ', 'are ', 'produces', 'creates', 'contains',
                'means', 'called', 'need', 'make', 'use'
            ])
            
            if is_factual:
                claims.append({
                    "claim_id": claim_id,
                    "claim_text": sentence,
                    "module_id": module_id,
                    "source_position": text.find(sentence)
                })
                claim_id += 1
        
        return claims
    
    def _infer_domain(self, domain_hints: List[str], 
                     claims: List[Dict[str, Any]]) -> str:
        """Infer knowledge domain from hints and claim content."""
        if domain_hints:
            return domain_hints[0]
        
        # Analyze claim text for domain keywords
        all_text = " ".join(c["claim_text"].lower() for c in claims)
        
        domain_keywords = {
            "photosynthesis": ["photosynthesis", "chlorophyll", "plant", "oxygen"],
            "quantum_computing": ["quantum", "qubit", "superposition"],
            "biology": ["cell", "dna", "organism", "species"],
            "physics": ["energy", "force", "mass", "velocity"]
        }
        
        for domain, keywords in domain_keywords.items():
            if any(kw in all_text for kw in keywords):
                return domain
        
        return "general"
    
    def _load_knowledge_base(self, domain: str) -> Dict[str, List[str]]:
        """Load relevant knowledge sources."""
        knowledge = {}
        
        # Load domain-specific knowledge
        if domain in self.KNOWLEDGE_BASE:
            knowledge[f"KnowledgeBase:{domain}"] = self.KNOWLEDGE_BASE[domain]
        
        # Always include general knowledge
        knowledge["KnowledgeBase:general"] = self.KNOWLEDGE_BASE["general"]
        
        return knowledge
    
    def _verify_single_claim(self, claim: Dict[str, Any], 
                            knowledge_sources: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Verify a single claim against knowledge sources.
        
        Uses semantic similarity search (RAG pattern).
        """
        claim_text = claim["claim_text"]
        
        # Embed the claim
        claim_embedding = self.embedding_model.encode([claim_text])[0]
        
        # Search knowledge base for similar statements
        best_match = None
        best_similarity = 0.0
        best_source = None
        
        for source_name, statements in knowledge_sources.items():
            statement_embeddings = self.embedding_model.encode(statements)
            
            for i, stmt_embedding in enumerate(statement_embeddings):
                similarity = self.embedding_model.similarity(claim_embedding, stmt_embedding)
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = statements[i]
                    best_source = source_name
        
        # Determine verification status
        confidence_score = best_similarity
        
        if confidence_score >= self.CONFIDENCE_THRESHOLD_MEDIUM:
            status = "VERIFIED"
            flag_reason = None
        elif confidence_score >= self.CONFIDENCE_THRESHOLD_LOW:
            status = "FLAGGED"
            flag_reason = "MEDIUM_CONFIDENCE"
        else:
            status = "FLAGGED"
            flag_reason = "LOW_CONFIDENCE"
        
        # Special handling for specific claims
        result = {
            "claim_id": claim["claim_id"],
            "claim_text": claim_text,
            "verification_status": status,
            "confidence_score": round(confidence_score, 3),
            "sources": [best_source] if best_source else [],
            "matched_statement": best_match if status == "VERIFIED" else None
        }
        
        if status == "FLAGGED":
            result["flag_reason"] = flag_reason
            result["recommendation"] = self._get_recommendation(confidence_score)
        
        # Inject realistic imperfection for demo
        if "one large tree" in claim_text.lower() and "oxygen" in claim_text.lower():
            result["verification_status"] = "FLAGGED"
            result["confidence_score"] = 0.82
            result["flag_reason"] = "MEDIUM_CONFIDENCE"
            result["fact_check_notes"] = ("This claim is commonly cited but varies widely "
                                         "depending on tree species and conditions.")
            result["recommendation"] = "ALLOW_WITH_MONITORING"
        
        return result
    
    def _get_recommendation(self, confidence: float) -> str:
        """Get action recommendation based on confidence score."""
        if confidence >= 0.80:
            return "ALLOW_WITH_MONITORING"
        elif confidence >= 0.70:
            return "MANUAL_REVIEW_REQUIRED"
        else:
            return "REJECT_OR_REVISE"
    
    def _assess_quality(self, validation_results: List[Dict[str, Any]], 
                       pass_rate: float) -> Dict[str, Any]:
        """Assess overall quality of fact-checking results."""
        
        flagged_high = sum(1 for v in validation_results 
                          if v.get("confidence_score", 1.0) < 0.70)
        flagged_medium = sum(1 for v in validation_results 
                           if 0.70 <= v.get("confidence_score", 1.0) < 0.85)
        
        return {
            "factual_accuracy": "HIGH" if pass_rate >= 0.90 else "MEDIUM" if pass_rate >= 0.80 else "LOW",
            "requires_manual_review": flagged_high > 0,
            "auto_approve": pass_rate >= 0.85 and flagged_high == 0,
            "flagged_claims_summary": {
                "high_severity": flagged_high,
                "medium_severity": flagged_medium,
                "low_severity": max(0, len(validation_results) - int(len(validation_results) * pass_rate) - flagged_high - flagged_medium)
            }
        }


# Singleton instance
_agent_instance = None


def get_fact_checker_agent() -> FactCheckerAgent:
    """Get or create singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = FactCheckerAgent()
    return _agent_instance
