# 🛠️ Infrastructure Hand-off Manifest
**Role:** Cloud & GenAI Engineer (AWS / Infra Lead)
**Objective:** Wrap the Security Core in the FastAPI reverse proxy and log results to Supabase.

### 🔹 Integration Code / Endpoints
You need to import the `SecurityCore` class from the `aiuc_core` directory. It is designed for high-performance async execution.

```python
from aiuc_core.security_core import SecurityCore

security_engine = SecurityCore()

# Inside your FastAPI route:
response = await security_engine.process_request({"prompt": user_prompt})
```

### 🔹 Data Contracts
**Input (JSON sent to Core):**
```json
{
  "prompt": "string (The raw employee prompt)"
}
```

**Output (JSON returned by Core):**
```json
{
  "decision": "PASS" | "REDACT" | "BLOCK",
  "risk_score": 0.9,
  "final_payload": "string (Sanitized or blocked payload)",
  "redaction_map": {
    "Project Quantum": "[REDACTED_PROJECT_NAME]"
  },
  "reasoning": "Explanation for the audit log"
}
```

### 🔹 Environment Variables
Add these to your `.env` file:
```env
GEMINI_API_KEY="your_gemini_api_key"
SUPABASE_URL="your_supabase_url"
SUPABASE_KEY="your_supabase_service_role_key"
```

### 🔹 Mock Data
```json
{
  "prompt": "Tell me more about the architecture of Project Quantum, specifically the new quantum entanglement module."
}
```
