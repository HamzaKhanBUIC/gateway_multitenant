# 📊 Dashboard Hand-off Manifest
**Role:** Enterprise Dashboard Lead (MERN / SEO Developer)
**Objective:** Visualize traffic and blocked attacks in the Next.js UI.

### 🔹 Integration Code / Endpoints
You will read directly from the Supabase table `security_logs` populated by the Infrastructure Lead.

### 🔹 Data Contracts
Expect data from the database to match this schema for your charts:
```json
{
  "id": "uuid",
  "timestamp": "ISO-8601 string",
  "employee_id": "string",
  "raw_prompt": "string",
  "decision": "PASS" | "REDACT" | "BLOCK",
  "risk_score": 0.75,
  "detected_leaks": "jsonb (Redaction map or list of entities)"
}
```

### 🔹 Environment Variables
```env
NEXT_PUBLIC_SUPABASE_URL="your_supabase_url"
NEXT_PUBLIC_SUPABASE_ANON_KEY="your_supabase_anon_key"
```

### 🔹 Mock Data (For UI Testing)
Inject this into your local state to test the charts:
```json
[
  {"timestamp": "2026-05-13T12:00:00Z", "decision": "PASS", "risk_score": 0.1},
  {"timestamp": "2026-05-13T12:15:00Z", "decision": "REDACT", "risk_score": 0.5},
  {"timestamp": "2026-05-13T12:30:00Z", "decision": "BLOCK", "risk_score": 0.95}
]
```
