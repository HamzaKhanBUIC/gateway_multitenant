# AIUC Multi-Tenant Security Gateway (`gateway_multitenant`)

Multi-layer AI security firewall built with Python, LangGraph, Pydantic, and the Google GenAI SDK (`gemini-2.5-flash`) to inspect outgoing LLM prompts and enforce `PASS` / `REDACT` / `BLOCK` egress decisions.

## Implemented Engine (`aiuc_core/`)

The core inspection graph is implemented in [`aiuc_core/security_core.py`](aiuc_core/security_core.py) and [`aiuc_core/gemini_redaction.py`](aiuc_core/gemini_redaction.py):

```text
input_validation ─▶ deterministic_scanner ─┬─[hard leak]─▶ egress_preparer (BLOCK)
                                           └─[clean]─────▶ gemini_redaction_agent ─▶ egress_preparer (PASS / REDACT / BLOCK)
```

- **Input validation (`input_validation`)**: Rejects empty or whitespace-only prompts (`hard_leak_detected=True`, `risk_score=1.0`).
- **Deterministic regex gate (`deterministic_scanner`)**: Scans for clear-text credential patterns (`sk-[a-zA-Z0-9]{48}`, `-----BEGIN RSA PRIVATE KEY-----`, and `aws_secret_access_key`). On match, short-circuits directly to `BLOCK` without calling the LLM.
- **Semantic IP & leak evaluation (`gemini_redactor_node`)**: Uses `google.genai.Client().aio.models.generate_content` (`gemini-2.5-flash`, JSON mode, `temperature=0.1`) to score risk (`0.0`–`1.0`) and flag sensitive corporate IP, undisclosed projects, or secrets (`IP_PROJECT`, `SECRET`, `OTHER`).
- **Deterministic longest-first masking (`apply_redaction`)**: Replaces flagged substrings in descending length order to prevent partial-replacement corruption and builds `redaction_map`.
- **Fail-secure policy gating (`evaluate_final_decision`)**:
  - `BLOCK`: `hard_leak_detected` is `True`, `risk_score >= 0.8`, or on Gemini/graph errors (fail-secure defaults `risk_score=1.0`).
  - `REDACT`: `0.3 <= risk_score < 0.8`.
  - `PASS`: `risk_score < 0.3`.
- **Structured output**: `SecurityCore.process_request({"prompt": ...})` returns a Pydantic `GatewayResponse` (`decision`, `risk_score`, `final_payload`, `redaction_map`, `reasoning`).

## Repository Status

| Directory | Status | Contents |
|---|---|---|
| `aiuc_core/` | **Implemented** | `security_core.py`, `gemini_redaction.py`, `test_core.py`, `.env.example` |
| `shared/` | **Scaffold** | `schemas.py` placeholder (`GatewayResponse` currently lives in `aiuc_core/security_core.py`) |
| `infrastructure/` | **Spec / Manifest** | FastAPI reverse-proxy & Supabase `security_logs` integration contract (`README.md`) |
| `dashboard/` | **Spec / Manifest** | Next.js/React admin analytics integration contract (`README.md`) |
| `mobile_bridge/` | **Spec / Manifest** | Mobile Realtime `BLOCK` alert integration contract (`README.md`) |
| `security_lab/` | **Spec / Manifest** | Adversarial test prompt contract (`README.md`) |

## Running the Async Verification Script

`aiuc_core/test_core.py` is an `asyncio` integration test script (not a `pytest` suite) that requires a `GEMINI_API_KEY` and tests three prompts: a safe coding question, a synthetic `sk-...` hard-leak prompt, and a soft-leak corporate IP prompt.

```bash
cd aiuc_core
cp .env.example .env   # add your GEMINI_API_KEY
pip install langgraph pydantic google-genai
python test_core.py
```

See [TEAM_GUIDE.md](TEAM_GUIDE.md) for module contracts and integration details.
