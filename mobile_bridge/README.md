# 📱 Mobile App Hand-off Manifest
**Role:** Admin Alert App Lead (Mobile / PHP Developer)
**Objective:** Trigger push notifications when a "BLOCK" occurs.

### 🔹 Integration Code / Endpoints
Subscribe to Supabase Realtime on the `security_logs` table, filtering for rows where `decision = 'BLOCK'`.

### 🔹 Data Contracts
Payload received on Realtime Event:
```json
{
  "schema": "public",
  "table": "security_logs",
  "record": {
    "employee_id": "EMP_123",
    "decision": "BLOCK",
    "risk_score": 0.95,
    "reasoning": "Detected mention of unreleased Project Quantum."
  }
}
```

### 🔹 Environment Variables
```env
SUPABASE_URL="your_supabase_url"
SUPABASE_ANON_KEY="your_supabase_anon_key"
```

### 🔹 Mock Data
Simulate a push notification trigger with this payload:
```json
{
  "title": "🚨 Security Violation Detected",
  "body": "Employee EMP_123 blocked. Risk Score: 0.95. Reason: IP Leak attempt.",
  "data": { "log_id": "uuid-here" }
}
```
