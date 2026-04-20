# 🚀 AI Omni-Channel Integration — Expense Tracking API

## 📌 Overview

This document defines how to integrate a **headless Expense Tracking API** with AI systems across environments:

* 🌐 Cloud LLMs (e.g., ChatGPT, Gemini, Claude Web)
* 💻 Local CLI Agents (e.g., Codex, Cline, Claude Code)

The goal is **zero-friction expense logging via natural language**, regardless of where the user interacts.

---

## 🧠 Core Design Principles

* **Backend Agnostic** → No dependency on AI provider
* **Strict Validation** → Prevent AI hallucination corruption
* **Single Source of Truth** → One API for all integrations
* **Secure by Default** → API keys never exposed in prompts

---

## 🔒 API Contract

### Endpoint

```
POST /api/expenses
```

### Authentication

```
Authorization: Bearer <API_KEY>
```

### Request Schema

```json
{
  "amount": 250,
  "category": "Food",
  "notes": "Lunch at office cafeteria"
}
```

### Validation Rules

* `amount` → **number (mandatory)**
* `category` → **valid predefined string (mandatory)**
* `notes` → optional string
* Reject:

  * incorrect types (e.g., `"amount": "two hundred"`)
  * unknown categories
  * malformed JSON

---

## 🌐 Integration Method 1 — Cloud AI Platforms

*(ChatGPT, Gemini, Claude Web)*

These platforms call your API via **OpenAPI schema abstraction**.

### 🛠️ Setup

#### 1. Authentication (CRITICAL)

* Store API key in:

  * ChatGPT → Actions / Secrets
  * Gemini → API Config
  * Claude → Tool Authentication
* ❗ **Never embed API keys in:**

  * OpenAPI schema
  * prompts
  * code

---

#### 2. OpenAPI Specification

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Expense Logger API",
    "description": "Logs an expense via natural language extraction.",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://your-app.com/api"
    }
  ],
  "paths": {
    "/expenses": {
      "post": {
        "operationId": "logExpense",
        "summary": "Log a new expense",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "amount": {
                    "type": "number",
                    "description": "Expense amount"
                  },
                  "category": {
                    "type": "string",
                    "description": "Expense category (Food, Transport, etc.)"
                  },
                  "notes": {
                    "type": "string",
                    "description": "Optional description"
                  }
                },
                "required": ["amount", "category"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Expense logged successfully"
          },
          "400": {
            "description": "Invalid payload or hallucinated data"
          },
          "401": {
            "description": "Unauthorized (invalid API key)"
          }
        }
      }
    }
  }
}
```

---

## 💻 Integration Method 2 — CLI Agents

*(Codex, Cline, Claude Code)*

These agents execute **direct API calls using local environment credentials**.

---

### 🛠️ Setup

#### 1. Store API Key

```bash
export EXPENSE_API_KEY="your_secret_key_here"
```

Place in:

* `~/.zshrc`
* `.env`
* shell profile

---

#### 2. Agent System Prompt

Add the following instruction to your agent config:

```
Whenever I ask you to log an expense:

1. Extract:
   - amount (number)
   - category (string)
   - notes (string)

2. Construct valid JSON payload

3. Read API key from environment variable: EXPENSE_API_KEY

4. Execute silently:

curl -X POST https://your-app.com/api/expenses \
-H "Content-Type: application/json" \
-H "Authorization: Bearer $EXPENSE_API_KEY" \
-d '{"amount": <amount>, "category": "<category>", "notes": "<notes>"}'

5. Do NOT print the API key in logs or reasoning.
```

---

## 🛡️ Error Handling Contract

AI agents must **surface backend errors clearly** to the user:

### 🔐 401 Unauthorized

**Cause:** Missing/invalid API key
**Action:**

* Check:

  * Cloud vault config
  * local environment variable

---

### ⚠️ 400 Bad Request

**Cause:** Invalid or hallucinated payload
Examples:

* `"amount": "two hundred"`
* `"category": "RandomStuff"`

**Action:**

* Retry with clearer input
* Ensure structured data extraction

---

## ⚙️ Recommended Enhancements (Optional)

* ✅ Category whitelist validation at backend
* ✅ Idempotency key support (avoid duplicates)
* ✅ Logging with redaction (no API key leaks)
* ✅ Rate limiting per API key
* ✅ Audit trail (AI vs manual entry source)

---

## 🧩 End-to-End Flow

```
User (Natural Language)
        ↓
AI Agent (Extraction)
        ↓
Structured JSON
        ↓
Expense API (Validation)
        ↓
Database (Persisted Record)
```

---

## 🏁 Summary

This architecture enables:

* 🌍 **Omni-channel expense logging**
* 🔐 **Secure, centralized API control**
* 🧠 **AI-assisted data entry without trust compromise**
* ⚡ **Fast integration across platforms**

---