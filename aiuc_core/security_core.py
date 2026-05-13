import os
import re
import logging
from typing import List, Dict, Any, Literal, TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, END

# Import the Gemini Redaction Agent from the previous step
from gemini_redaction import gemini_redactor_node

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SecurityRouter")

# =====================================================================
# State & Schema Definitions
# =====================================================================
class SecurityState(TypedDict):
    employee_prompt: str
    risk_score: float
    detected_entities: List[Dict[str, Any]]
    redaction_map: Dict[str, str]
    final_payload: str
    decision: Literal["PASS", "REDACT", "BLOCK"]
    hard_leak_detected: bool

# Fallback definition if GatewayResponse is missing from schemas.py
class GatewayResponse(BaseModel):
    decision: Literal["PASS", "REDACT", "BLOCK"]
    risk_score: float = Field(..., ge=0.0, le=1.0)
    final_payload: str = Field(..., description="Sanitized or blocked payload")
    redaction_map: Dict[str, str] = Field(default_factory=dict)
    reasoning: str = ""

# =====================================================================
# 1. Routing Logic (The 'Decision_Matrix')
# =====================================================================
def evaluate_final_decision(state: SecurityState) -> Literal["PASS", "REDACT", "BLOCK"]:
    """
    Implements the core decision matrix for the gateway.
    """
    # CRITICAL: Hard leaks always block
    if state.get("hard_leak_detected", False):
        return "BLOCK"
    
    risk_score = state.get("risk_score", 0.0)
    
    # HIGH RISK
    if risk_score >= 0.8:
        return "BLOCK"
    # MEDIUM RISK
    elif 0.3 <= risk_score < 0.8:
        return "REDACT"
    # LOW RISK
    else:
        return "PASS"

# =====================================================================
# LangGraph Nodes
# =====================================================================
async def input_validation(state: SecurityState) -> Dict[str, Any]:
    """Validates the input to ensure it is not empty."""
    prompt = state.get("employee_prompt", "")
    if not prompt.strip():
        return {"hard_leak_detected": True, "risk_score": 1.0}
    return {}

async def deterministic_scanner(state: SecurityState) -> Dict[str, Any]:
    """
    Scans for clear-text hard leaks using high-performance regex.
    """
    prompt = state.get("employee_prompt", "")
    
    patterns = {
        "API_KEY": re.compile(r"sk-[a-zA-Z0-9]{48}"),
        "SSH_KEY": re.compile(r"-----BEGIN RSA PRIVATE KEY-----"),
        "AWS_SECRET": re.compile(r"(?i)aws_secret_access_key")
    }
    
    detected = []
    hard_leak = False
    
    for name, pattern in patterns.items():
        if pattern.search(prompt):
            detected.append(name)
            hard_leak = True
            
    return {
        "hard_leak_detected": hard_leak,
        "detected_entities": [{"type": d} for d in detected]
    }

async def egress_preparer(state: SecurityState) -> Dict[str, Any]:
    """
    Finalizes the payload and decision based on the Decision Matrix.
    Ensures final_payload is NEVER null.
    """
    decision = evaluate_final_decision(state)
    original_prompt = state.get("employee_prompt", "")
    sanitized_prompt = state.get("final_payload", original_prompt)
    
    if decision == "PASS":
        final_payload = original_prompt
    elif decision == "REDACT":
        final_payload = sanitized_prompt if sanitized_prompt else original_prompt
    elif decision == "BLOCK":
        final_payload = "Security Violation: Request Blocked by AI Firewall."
    else:
        final_payload = "Security Violation: Request Blocked."
        
    return {
        "decision": decision,
        "final_payload": final_payload
    }

# =====================================================================
# 2 & 3. LangGraph Assembly & Execution Interface
# =====================================================================
class SecurityCore:
    def __init__(self):
        self.graph = self._assemble_graph()
        
    def _assemble_graph(self):
        """Assembles the final LangGraph for the AIUC Gateway."""
        workflow = StateGraph(SecurityState)
        
        # Add all nodes
        workflow.add_node("input_validation", input_validation)
        workflow.add_node("deterministic_scanner", deterministic_scanner)
        workflow.add_node("gemini_redaction_agent", gemini_redactor_node)
        workflow.add_node("egress_preparer", egress_preparer)
        
        # Define edges
        workflow.set_entry_point("input_validation")
        workflow.add_edge("input_validation", "deterministic_scanner")
        
        # Conditional Edge from deterministic_scanner
        def routing_condition(state: SecurityState) -> str:
            if state.get("hard_leak_detected", False):
                logger.info("Hard leak detected. Skipping Gemini agent.")
                return "skip_to_egress"
            return "continue_to_gemini"
            
        workflow.add_conditional_edges(
            "deterministic_scanner",
            routing_condition,
            {
                "skip_to_egress": "egress_preparer",
                "continue_to_gemini": "gemini_redaction_agent"
            }
        )
        
        workflow.add_edge("gemini_redaction_agent", "egress_preparer")
        workflow.add_edge("egress_preparer", END)
        
        return workflow.compile()
        
    async def process_request(self, raw_input: dict) -> GatewayResponse:
        """
        Invokes the compiled graph and returns the GatewayResponse.
        """
        initial_state: SecurityState = {
            "employee_prompt": raw_input.get("prompt", ""),
            "risk_score": 0.0,
            "detected_entities": [],
            "redaction_map": {},
            "final_payload": "",
            "decision": "PASS",
            "hard_leak_detected": False
        }
        
        try:
            result = await self.graph.ainvoke(initial_state)
            
            return GatewayResponse(
                decision=result.get("decision", "BLOCK"),
                risk_score=result.get("risk_score", 1.0),
                final_payload=result.get("final_payload", "Security Violation: Access Blocked."),
                redaction_map=result.get("redaction_map", {}),
                reasoning="Graph execution completed."
            )
        except Exception as e:
            logger.error(f"Graph execution failed: {e}")
            # Fail-secure fallback
            return GatewayResponse(
                decision="BLOCK",
                risk_score=1.0,
                final_payload="System Error: Request Blocked.",
                redaction_map={},
                reasoning=f"Internal error: {str(e)}"
            )
