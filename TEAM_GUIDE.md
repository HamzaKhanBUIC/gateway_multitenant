# 🚀 AIUC Gateway - Team Onboarding & Integration Guide

Welcome team! I (Hamza Imran) have built the **Agentic Security Core** (the "Brain" or "AI Firewall") for our project. This guide will explain how it works in simple words and exactly what each of you needs to do to connect your parts.

---

## 🧠 How the "AI Firewall" Works (In Simple Words)
Imagine a security guard sitting between an employee and a public LLM (like ChatGPT).
1. The employee asks a question.
2. **Step 1 (Fast Check)**: The engine checks for hard-coded secrets (like API keys or passwords). If found, it **BLOCKS** immediately.
3. **Step 2 (AI Check)**: If no hard secrets are found, it sends the prompt to Gemini. Gemini checks if the employee is leaking company secrets (like "Project Quantum").
4. **The Decision**: 
   - If safe -> **PASS** (Send it to the LLM).
   - If suspicious -> **REDACT** (Mask the secrets and send).
   - If high risk -> **BLOCK** (Stop the request).

---

## 🛠️ Task List for Each Teammate

### 1. For the Infrastructure Lead (AWS / GenAI Engineer)
**Your Goal:** Put a "door" (API) on Hamza's engine so the dashboard and mobile app can talk to it.

*   **What to do**: 
    1. Open the `/infrastructure` folder.
    2. Create a **FastAPI** server.
    3. Import Hamza's engine from `/aiuc_core`.
    4. Create an endpoint (e.g., `/api/v1/scan`) that accepts a prompt, runs it through Hamza's engine, and returns the result.
    5. **Save the logs** (who asked what, and the decision) into a **Supabase** database table called `security_logs`.

---

### 2. For the Enterprise Dashboard Lead (MERN Developer)
**Your Goal:** Build a beautiful website to show admins how many attacks we blocked.

*   **What to do**:
    1. Open the `/dashboard` folder.
    2. Build a **Next.js** or **React** app.
    3. Connect it to the **Supabase** database where the Infra Lead is saving the logs.
    4. Create charts showing:
       - Total requests processed.
       - Number of BLOCKS vs PASSES.
       - A live feed of the latest blocked prompts.

---

### 3. For the Admin Alert App Lead (Mobile / Flutter Developer)
**Your Goal:** Send a real-time notification to the admin's phone when a high-risk leak is blocked.

*   **What to do**:
    1. Open the `/mobile_bridge` folder.
    2. Build a small **Flutterflow** or Flutter app for mobile.
    3. Listen to the **Supabase** database in real-time (Supabase has a "Realtime" feature).
    4. Whenever a new row appears in `security_logs` where the decision is **BLOCK**, trigger a push notification on the phone saying: *"🚨 High Risk Leak Blocked!"*.

---

### 4. For the Security Testing Lead (Red Team & Demo)
**Your Goal:** Try to break the system and record the winning pitch video!

*   **What to do**:
    1. Open the `/security_lab` folder.
    2. Think like a hacker. Try to write prompts that "trick" the AI into revealing secrets or passing bad data (Prompt Injections).
    3. Run the tests by sending these prompts to the API the Infra Lead builds.
    4. Help Hamza record the final video showing a safe prompt passing and a bad prompt getting blocked!

---

## 🧪 How to Test Locally
If you want to test the engine locally on your machine:
1. Go to the `aiuc_core` folder.
2. Find the file `.env.example`, make a copy of it, and rename the copy to `.env`.
3. You will need a `GEMINI_API_KEY` to run it. **Please ask me (Hamza Imran) directly for the API key** so you can put it in your `.env` file.
4. Run the `test_core.py` script to make sure it works!

---

## 📊 Execution Order (Who Goes First?)
To make integration smooth, here is the order of work:

### 1️⃣ Step 1: The Bridge (AWS / GenAI Lead) -> **CRITICAL NEXT STEP**
*   **Work**: Wrap Hamza's core in a **FastAPI** server and set up the **Supabase** database.
*   **Why**: Dashboard and Mobile leads need the database and API to connect their work!

### 2️⃣ Step 2: The Interfaces (MERN Lead & Mobile Lead) -> **In Parallel**
*   **Work**: Build the Dashboard (Next.js) and Mobile App (Flutter).
*   **Dependency**: Needs Step 1 to be completed to read real data.

### 3️⃣ Step 3: The Attack & Demo (Red Team Lead) -> **Last Step**
*   **Work**: Run adversarial tests and record the demo video showing the full system working.

---

## 🏁 How to Start
1. Run `git pull` to get the latest code.
2. Go to your specific folder and read the specific Readme there for code examples.

Let's win this Track 1 of Lablab hackathon! 🏆
