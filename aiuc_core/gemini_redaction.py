import os
import logging
import asyncio
from typing import List, Dict, Any, TypedDict
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Configure logging for security auditing
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GeminiRedactionAgent")

# =====================================================================
# 1. Functional Requirements: Pydantic Output Schema
# =====================================================================
class GeminiRedactionEvaluation(BaseModel):
    model_config = {"extra": "allow"}
    """
    Schema for the structured output from Gemini.
    Enforces strict risk assessment and identification of soft leaks.
    """
    risk_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Risk score from 0.0 (safe) to 1.0 (critical leak)."
    )
    identified_soft_leaks: List[Dict[str, str]] = Field(
        ..., 
        description="List of identified leaks. Each dict must contain 'original_text', 'entity_type', and 'suggested_placeholder'."
    )
    reasoning: str = Field(
        ..., 
        description="Brief explanation for the audit log justifying the risk score and leaks."
    )

# Define SecurityState for LangGraph integration
class SecurityState(TypedDict):
    employee_prompt: str
    # Extendable for other state variables

# =====================================================================
# 3. The Masking Function
# =====================================================================
def apply_redaction(original_prompt: str, leaks: List[Dict[str, str]]) -> str:
    """
    Deterministically replaces sensitive substrings with placeholders.
    Sorts by length descending to prevent partial replacement corruption.
    """
    if not original_prompt:
        return ""
        
    sanitized_string = original_prompt
    
    # Sort leaks by the length of 'original_text' descending to avoid overlapping replacement issues
    # e.g., replacing "Project Quantum" before replacing "Project"
    sorted_leaks = sorted(
        leaks, 
        key=lambda x: len(x.get('original_text', '')), 
        reverse=True
    )
    
    for leak in sorted_leaks:
        original_text = leak.get('original_text')
        placeholder = leak.get('suggested_placeholder')
        
        if original_text and placeholder:
            # Secure replacement of all occurrences
            sanitized_string = sanitized_string.replace(original_text, placeholder)
            
    return sanitized_string

# =====================================================================
# 2 & 4. Gemini Integration & LangGraph Node
# =====================================================================
async def gemini_redactor_node(state: SecurityState) -> Dict[str, Any]:
    """
    LangGraph node that intercepts the employee prompt, evaluates it for 
    IP leaks via Gemini-1.5-Pro, and applies redaction.
    
    Fail-secure: Any failure defaults to risk_score 1.0.
    """
    employee_prompt = state.get("employee_prompt", "")
    
    if not employee_prompt:
        return {
            'risk_score': 0.0,
            'redaction_map': {},
            'final_payload': ""
        }

    # Initialize the Google GenAI SDK (expects GEMINI_API_KEY in env)
    client = genai.Client()
    
    system_prompt = (
        "You are an Enterprise AI Firewall. Analyze the employee prompt for sensitive corporate IP, "
        "undisclosed innovation projects, or internal architecture details. Do NOT flag public information. "
        "Return the exact substrings that must be masked.\n"
        "You must respond with a JSON object matching this schema:\n"
        "{\n"
        "  \"risk_score\": float (0.0 to 1.0),\n"
        "  \"identified_soft_leaks\": [\n"
        "    {\n"
        "      \"original_text\": \"substring to mask\",\n"
        "      \"entity_type\": \"IP_PROJECT\" | \"SECRET\" | \"OTHER\",\n"
        "      \"suggested_placeholder\": \"[REDACTED_...]\"\n"
        "    }\n"
        "  ],\n"
        "  \"reasoning\": \"explanation\"\n"
        "}"
    )
    
    try:
        # Fallback to pure JSON mode without response_schema due to API limitations
        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=employee_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                temperature=0.1,  # Low temperature for deterministic evaluation
            )
        )
        
        # Parse the structured response
        import json
        result_data = json.loads(response.text)
        
        risk_score = result_data.get("risk_score", 0.0)
        leaks = result_data.get("identified_soft_leaks", [])
        reasoning = result_data.get("reasoning", "")
        
        logger.info(f"Gemini evaluation completed. Risk Score: {risk_score}. Reasoning: {reasoning}")
        
        # Apply deterministic redaction
        sanitized_string = apply_redaction(employee_prompt, leaks)
        
        # Build the redaction map for tracking
        mapping = {
            leak.get('original_text'): leak.get('suggested_placeholder') 
            for leak in leaks if leak.get('original_text')
        }
        
        return {
            'risk_score': risk_score,
            'redaction_map': mapping,
            'final_payload': sanitized_string
        }
        
    except Exception as e:
        logger.error(f"CRITICAL: Gemini Redaction Agent failure. Activating fail-secure mode. Error: {e}")
        # Fail-secure architecture: Default to high risk score on system failure
        return {
            'risk_score': 1.0,
            'redaction_map': {},
            'final_payload': employee_prompt, # Keep original but risk is 1.0 (system should block based on score)
            'error': str(e)
        }
