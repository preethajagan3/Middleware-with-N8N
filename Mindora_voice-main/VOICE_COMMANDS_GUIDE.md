"""
VOICE_COMMANDS_GUIDE.md - N8N Agent Voice Testing Guide
Test all voice command capabilities with examples
"""

# N8N Agent Voice Commands Guide

## 🎙️ **Voice Command Endpoint**

**URL:** `POST http://localhost:5000/api/voice-command`

Voice commands are processed using Google Gemini AI, which interprets natural language and converts them to workflow actions.

---

## 📋 **Available Voice Commands**

### **1. Create Workflow Commands**

#### "Create a workflow to send email"
```powershell
$token = "YOUR_TOKEN"
$headers = @{
    'Authorization' = "Bearer $token"
    'Content-Type' = 'application/json'
}

$body = @{
    command = "create a workflow to send email"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "command": "create a workflow to send email",
  "action": "CREATE_WORKFLOW",
  "message": "Creating email workflow",
  "intent": {
    "action": "CREATE_WORKFLOW",
    "workflow_prompt": "send email",
    "message": "Creating email workflow"
  }
}
```

---

#### "Generate workflow for API call to weather data"
```powershell
$body = @{
    command = "generate workflow for API call to weather data"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Response:** Creates workflow to fetch weather data

---

#### "Create workflow that waits 5 seconds then logs a message"
```powershell
$body = @{
    command = "create workflow that waits 5 seconds then logs a message"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Response:** Creates workflow with delay + log nodes

---

### **2. Run/Execute Workflow Commands**

#### "Run it" / "Run the workflow" / "Execute workflow"
```powershell
$body = @{
    command = "run it"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "action": "RUN_WORKFLOW",
  "message": "Running your workflow now"
}
```

---

#### "Execute the current workflow"
```powershell
$body = @{command = "execute the current workflow"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

#### "Trigger execution"
```powershell
$body = @{command = "trigger execution"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

### **3. Clear/Delete Workflow Commands**

#### "Clear the workflow" / "Delete everything" / "Remove workflow"
```powershell
$body = @{
    command = "clear the workflow"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "action": "CLEAR_WORKFLOW",
  "message": "Clearing the workflow"
}
```

---

#### "Delete current workflow"
```powershell
$body = @{command = "delete current workflow"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

#### "Reset everything"
```powershell
$body = @{command = "reset everything"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

### **4. Save Workflow Commands**

#### "Save the workflow"
```powershell
$body = @{
    command = "save the workflow"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "action": "SAVE_WORKFLOW",
  "message": "Saving your workflow"
}
```

---

#### "Store my workflow"
```powershell
$body = @{command = "store my workflow"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

### **5. Add Node Commands**

#### "Add a delay of 5 seconds"
```powershell
$body = @{
    command = "add a delay of 5 seconds"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "action": "ADD_NODE",
  "message": "Adding 5 second delay",
  "intent": {
    "action": "ADD_NODE",
    "parameters": {
      "type": "delay",
      "seconds": 5
    }
  }
}
```

---

#### "Add HTTP node"
```powershell
$body = @{command = "add HTTP node to get data"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

#### "Add email node"
```powershell
$body = @{command = "add email node"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

#### "Insert a log node"
```powershell
$body = @{command = "insert a log node"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

### **6. Status/Help Commands**

#### "What's the status?"
```powershell
$body = @{
    command = "what's the status?"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "action": "STATUS",
  "message": "Your workflow is ready to execute"
}
```

---

#### "Tell me about my workflow" / "What nodes do I have?"
```powershell
$body = @{command = "tell me about my workflow"} | ConvertTo-Json
Invoke-WebRequest -Uri 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
```

---

#### "Help me"
```powershell
$body = @{
    command = "help me"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

**Expected Response:**
```json
{
  "status": "success",
  "action": "HELP",
  "message": "Here are common commands: create workflow, run workflow, add node, etc."
}
```

---

## 🔧 **AI Workflow Generation Endpoint**

**URL:** `POST http://localhost:5000/api/ai/generate-workflow`

Generate complete workflows from natural language descriptions.

### **Example: Generate Email Workflow**
```powershell
$body = @{
    prompt = "Create a workflow that sends an email to user@example.com with subject 'Hello' and body 'Welcome to automation'"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/ai/generate-workflow' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | Format-List
```

**Response:** Complete workflow JSON with nodes and edges

---

### **Example: Generate API Workflow**
```powershell
$body = @{
    prompt = "Create workflow to fetch JSON from https://jsonplaceholder.typicode.com/users, log the response, then wait 2 seconds"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/ai/generate-workflow' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

---

### **Example: Generate Database Workflow**
```powershell
$body = @{
    prompt = "Create workflow to read SQL database, process data, and send email with results"
} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/ai/generate-workflow' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

---

## 📝 **Available Node Types for Auto-Generation**

These are all the node types that can be auto-generated:

| Node Type | Purpose | Use Case |
|-----------|---------|----------|
| `start` | Manual trigger | Begin workflow |
| `cron` | Schedule trigger | Run on interval |
| `webhook` | HTTP trigger | External API call |
| `http` | Make HTTP request | Call APIs |
| `delay` | Wait/pause | Throttle execution |
| `log` | Log message | Debug/track |
| `gmail_send` | Send email | Email notifications |
| `set` | Set variables | Store data |
| `if` | Conditional logic | Branching |
| `switch` | Route logic | Multi-path flow |
| `function` | Custom code | Run Python |
| `merge` | Combine data | Join datasets |
| `split_in_batches` | Split lists | Batch processing |
| `file_read` | Read file | Load data |
| `file_write` | Write file | Save data |
| `db_sqlite` | SQL query | Database operations |
| `ai_gemini` | Ask Gemini AI | Process with AI |
| `ai_openai` | Ask OpenAI | Process with GPT |

---

## 🎯 **Advanced Voice Command Examples**

### **Complex Workflow Creation**
```powershell
$prompt = "Create a workflow that: 1) Starts when triggered, 2) Makes HTTP GET request to https://api.example.com/data, 3) Waits 3 seconds, 4) Logs the response, 5) Sends email to admin@example.com with the data"

$body = @{prompt = $prompt} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/ai/generate-workflow' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

---

### **Conditional Logic Workflow**
```powershell
$prompt = "Create workflow that: fetches user data from API, checks if status is active, if yes send email, if no log error"

$body = @{prompt = $prompt} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/ai/generate-workflow' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

---

### **Batch Processing Workflow**
```powershell
$prompt = "Process a list of 1000 records in batches of 10, send each batch to an API, and log the results"

$body = @{prompt = $prompt} | ConvertTo-Json

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/ai/generate-workflow' `
    -Method POST `
    -Body $body `
    -Headers $headers `
    -UseBasicParsing
```

---

## 🧪 **Complete Test Script (PowerShell)**

```powershell
# Save as voice_test.ps1

function Test-VoiceCommand {
    param(
        [string]$Command,
        [string]$Token = "YOUR_TOKEN"
    )
    
    $headers = @{
        'Authorization' = "Bearer $token"
        'Content-Type' = 'application/json'
    }
    
    $body = @{command = $Command} | ConvertTo-Json
    
    Write-Host "🎙️ Testing: $Command" -ForegroundColor Cyan
    
    try {
        $response = Invoke-WebRequest `
            -Uri 'http://localhost:5000/api/voice-command' `
            -Method POST `
            -Body $body `
            -Headers $headers `
            -UseBasicParsing
        
        $json = $response.Content | ConvertFrom-Json
        Write-Host "✅ Status: $($json.status)" -ForegroundColor Green
        Write-Host "   Action: $($json.action)" -ForegroundColor Green
        Write-Host "   Message: $($json.message)" -ForegroundColor Green
        Write-Host ""
    } catch {
        Write-Host "❌ Error: $_" -ForegroundColor Red
        Write-Host ""
    }
}

# Run tests
Write-Host "=== Voice Commands Test Suite ===" -ForegroundColor Magenta
Write-Host ""

Test-VoiceCommand "create a workflow to send email"
Test-VoiceCommand "run it"
Test-VoiceCommand "add a delay of 5 seconds"
Test-VoiceCommand "what's the status?"
Test-VoiceCommand "help me"
Test-VoiceCommand "clear the workflow"

Write-Host "=== Test Complete ===" -ForegroundColor Magenta
```

---

## 🎓 **Voice Command Processing Flow**

```
User speaks/types command
    ↓
POST /api/voice-command with {command: "..."}
    ↓
Gemini AI interprets intent
    ↓
Returns action (CREATE_WORKFLOW, RUN_WORKFLOW, ADD_NODE, etc.)
    ↓
Web UI or API processes action
    ↓
Workflow is created/modified/executed
    ↓
Response returned to user
```

---

## 🔐 **Authentication for Voice Commands**

Voice commands require a valid JWT token. First login:

```powershell
$loginBody = @{username='admin'; password='admin'} | ConvertTo-Json

$response = Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/v1/auth/login' `
    -Method POST `
    -Body $loginBody `
    -ContentType 'application/json' `
    -UseBasicParsing

$token = ($response.Content | ConvertFrom-Json).access_token
Write-Host "Token: $token"
```

Then use token in headers:
```powershell
$headers = @{
    'Authorization' = "Bearer $token"
    'Content-Type' = 'application/json'
}
```

---

## ⚠️ **Error Handling**

### **Missing API Key**
```json
{
  "status": "error",
  "message": "AI Assistant is disabled. Please configure GEMINI_API_KEY.",
  "command": "create workflow"
}
```

**Solution:** Set `GEMINI_API_KEY` in `.env` file

---

### **Invalid JSON Response**
```json
{
  "status": "error",
  "message": "Could not understand command",
  "command": "your command here"
}
```

**Solution:** Rephrase command more clearly

---

### **Unauthorized**
```json
{
  "error": "Unauthorized",
  "message": "Token required or invalid"
}
```

**Solution:** Include valid Bearer token in Authorization header

---

## 🚀 **Quick Start**

1. **Get Token:**
   ```powershell
   # Login to get token
   $loginBody = @{username='admin'; password='admin'} | ConvertTo-Json
   $response = Invoke-WebRequest 'http://localhost:5000/api/v1/auth/login' -Method POST -Body $loginBody -ContentType 'application/json' -UseBasicParsing
   $token = ($response.Content | ConvertFrom-Json).access_token
   ```

2. **Send Voice Command:**
   ```powershell
   $headers = @{'Authorization' = "Bearer $token"; 'Content-Type' = 'application/json'}
   $body = @{command = "create a workflow to send email"} | ConvertTo-Json
   Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers -UseBasicParsing
   ```

3. **Check Response:**
   ```
   Returns action intent from Gemini AI
   ```

---

**All voice commands are intelligent and context-aware thanks to Gemini AI!** 🤖
