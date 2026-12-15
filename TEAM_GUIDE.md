# AIUC Gateway — Integration & Architecture Guide

This guide outlines the two-layer security pipeline implemented in `aiuc_core/` and the interface contracts planned for the surrounding gateway modules.

## How the Security Core Works

1. **Input Validation (`input_validation`)**  
   Rejects empty or whitespace-only prompts (`hard_leak_detected=True`, `risk_score=1.0`).
2. **Deterministic Secret Scanner (`deterministic_scanner`)**  
   Runs regex checks for clear-text credentials (`API_KEY` matching `sk-[a-zA-Z0-9]{48}`, `SSH_KEY` matching `-----BEGIN RSA PRIVATE KEY-----`, and `AWS_SECRET` matching `aws_secret_access_key`). Matches immediately route to `egress_preparer` with `BLOCK`, bypassing the LLM call.
3. **Semantic Risk & Redaction (`gemini_redaction_agent`)**  
   Evaluates prompts asynchronously via `google-genai` (`gemini-2.5-flash`) in JSON mode to score risk (`0.0`–`1.0`) and detect soft leaks (`IP_PROJECT`, `SECRET`, `OTHER`). Identified substrings are masked longest-first via `apply_redaction()`. Exceptions default fail-secure to `risk_score=1.0`.
4. **Decision Matrix (`egress_preparer`)**
   - `PASS`: `risk_score < 0.3` and no hard leak detected — forwards the original prompt.
   - `REDACT`: `0.3 <= risk_score < 0.8` — forwards the masked `final_payload` and `redaction_map`.
   - `BLOCK`: `hard_leak_detected` or `risk_score >= 0.8` — blocks egress with a violation message.

## Module Layout & Planned Contracts

- `aiuc_core/`: Implemented LangGraph engine (`security_core.py`), Gemini redaction node (`gemini_redaction.py`), and async integration script (`test_core.py`).
- `shared/`: Reserved for shared Pydantic interface contracts (`schemas.py` currently contains a placeholder; `GatewayResponse` is defined in `aiuc_core/security_core.py`).
- `infrastructure/`: Contract manifest for wrapping `SecurityCore().process_request({"prompt": ...})` behind a FastAPI endpoint and persisting logs to `security_logs` (Supabase).
- `dashboard/`: Contract manifest for a Next.js/React admin UI reading `security_logs`.
- `mobile_bridge/`: Contract manifest for subscribing to `BLOCK` events on `security_logs` via Supabase Realtime.
- `security_lab/`: Contract manifest and sample adversarial prompts for testing the gateway.

## Running `aiuc_core` Locally

1. Copy `aiuc_core/.env.example` to `aiuc_core/.env` and set your own `GEMINI_API_KEY`.
2. Install the Python dependencies used by `aiuc_core/` (`langgraph`, `pydantic`, `google-genai`) in a Python 3.12+ environment.
3. Run the async test script from inside `aiuc_core/`:
   ```bash
   cd aiuc_core
   python test_core.py
   ```
