# SIMPLE TESTING COMMANDS FOR N8N AGENT

## Test 1: Server is Running
```powershell
Invoke-WebRequest 'http://localhost:5000/' -UseBasicParsing | Select-Object StatusCode
# Expected: StatusCode 200
```

---

## Test 2: Create a Workflow
```powershell
$workflow = @{
    "name" = "Test Workflow"
    "nodes" = @(
        @{"id" = "1"; "type" = "start"},
        @{"id" = "2"; "type" = "log"; "config" = @{"message" = "Hello World!"}}
    )
    "edges" = @(
        @{"from" = "1"; "to" = "2"}
    )
} | ConvertTo-Json

Invoke-WebRequest 'http://localhost:5000/create' `
    -Method POST `
    -Body $workflow `
    -UseBasicParsing
```

---

## Test 3: Run a Workflow
```powershell
$data = @{"input_value" = 42} | ConvertTo-Json

Invoke-WebRequest 'http://localhost:5000/run' `
    -Method POST `
    -Body $data `
    -UseBasicParsing
```

---

## Test 4: Get Workflow Status
```powershell
Invoke-WebRequest 'http://localhost:5000/runs' -UseBasicParsing
```

---

## Test 5: List All Workflows
```powershell
Invoke-WebRequest 'http://localhost:5000/list' -UseBasicParsing
```

---

## Test 6: Voice Command Test
```powershell
python voice_test.py
# Select option: "1. Test presets"
```

---

## Test 7: Indian Language Test
```powershell
python indian_languages_test.py
# Test workflows in 22 Indian languages
```

---

## Test 8: Multilingual Test
```powershell
python multilingual_voice_test.py
# Test workflows in 50+ languages
```

---

## COMPLETE TEST SEQUENCE

Run these in order to verify everything works:

```powershell
# Terminal 1: Start server (if not running)
cd "d:\N8N -kamalesh\n8n\Mindora_voice"
python napp.py

# Terminal 2: Run tests
cd "d:\N8N -kamalesh\n8n\Mindora_voice"

# Test 1: Check server
Write-Host "Test 1: Server Status"
Invoke-WebRequest 'http://localhost:5000/' -UseBasicParsing | Select-Object StatusCode
Write-Host ""

# Test 2: Create workflow
Write-Host "Test 2: Create Workflow"
$workflow = @{
    "name" = "Test"
    "nodes" = @(@{"id" = "1"; "type" = "start"})
    "edges" = @()
} | ConvertTo-Json

Invoke-WebRequest 'http://localhost:5000/create' -Method POST -Body $workflow -UseBasicParsing
Write-Host ""

# Test 3: List workflows
Write-Host "Test 3: List Workflows"
Invoke-WebRequest 'http://localhost:5000/list' -UseBasicParsing
Write-Host ""

# Test 4: Voice commands
Write-Host "Test 4: Voice Commands"
python voice_test.py
```

---

## INDIVIDUAL FEATURE TESTS

### Test IF/ELSE
```powershell
$workflow = @{
    "name" = "Test IF/ELSE"
    "nodes" = @(
        @{"id" = "1"; "type" = "start"},
        @{"id" = "2"; "type" = "if"; "config" = @{
            "condition" = "input.value > 10"
            "then_node" = "3"
            "else_node" = "4"
        }},
        @{"id" = "3"; "type" = "log"; "config" = @{"message" = "Value is high"}},
        @{"id" = "4"; "type" = "log"; "config" = @{"message" = "Value is low"}}
    )
    "edges" = @(
        @{"from" = "1"; "to" = "2"},
        @{"from" = "2"; "to" = "3"},
        @{"from" = "2"; "to" = "4"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest 'http://localhost:5000/create' -Method POST -Body $workflow -UseBasicParsing
Write-Host "IF/ELSE workflow created"
```

### Test FOR-EACH Loop
```powershell
$workflow = @{
    "name" = "Test FOR-EACH"
    "nodes" = @(
        @{"id" = "1"; "type" = "start"},
        @{"id" = "2"; "type" = "foreach"; "config" = @{
            "items_path" = "input.items"
            "loop_body" = "3"
        }},
        @{"id" = "3"; "type" = "log"; "config" = @{"message" = "Processing item"}}
    )
    "edges" = @(
        @{"from" = "1"; "to" = "2"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest 'http://localhost:5000/create' -Method POST -Body $workflow -UseBasicParsing
Write-Host "FOR-EACH workflow created"
```

### Test Variables
```powershell
$workflow = @{
    "name" = "Test Variables"
    "nodes" = @(
        @{"id" = "1"; "type" = "start"},
        @{"id" = "2"; "type" = "set_variable"; "config" = @{
            "name" = "my_var"
            "value" = "input.email"
        }},
        @{"id" = "3"; "type" = "get_variable"; "config" = @{
            "name" = "my_var"
        }},
        @{"id" = "4"; "type" = "log"; "config" = @{"message" = "Variable: input.my_var"}}
    )
    "edges" = @(
        @{"from" = "1"; "to" = "2"},
        @{"from" = "2"; "to" = "3"},
        @{"from" = "3"; "to" = "4"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest 'http://localhost:5000/create' -Method POST -Body $workflow -UseBasicParsing
Write-Host "Variables workflow created"
```

---

## QUICK TEST (Copy & Paste)

```powershell
# 1. Check server
$resp = Invoke-WebRequest 'http://localhost:5000/' -UseBasicParsing -ErrorAction SilentlyContinue
if ($resp.StatusCode -eq 200) { Write-Host "SERVER: OK" -ForegroundColor Green } else { Write-Host "SERVER: FAIL" -ForegroundColor Red }

# 2. Create workflow
$wf = @{"name"="Test";"nodes"=@(@{"id"="1";"type"="start"});"edges"=@()} | ConvertTo-Json
$resp = Invoke-WebRequest 'http://localhost:5000/create' -Method POST -Body $wf -UseBasicParsing -ErrorAction SilentlyContinue
if ($resp.StatusCode -eq 200) { Write-Host "CREATE: OK" -ForegroundColor Green } else { Write-Host "CREATE: FAIL" -ForegroundColor Red }

# 3. List workflows
$resp = Invoke-WebRequest 'http://localhost:5000/list' -UseBasicParsing -ErrorAction SilentlyContinue
if ($resp.StatusCode -eq 200) { Write-Host "LIST: OK" -ForegroundColor Green } else { Write-Host "LIST: FAIL" -ForegroundColor Red }

# 4. Voice commands
Write-Host "Testing voice commands..." -ForegroundColor Cyan
python voice_test.py
```

---

## TROUBLESHOOTING

**If server won't respond:**
```powershell
# Check if port 5000 is in use
netstat -ano | findstr :5000

# Kill process on port 5000
taskkill /PID <PID> /F

# Restart server
cd "d:\N8N -kamalesh\n8n\Mindora_voice"
python napp.py
```

**If test fails:**
```powershell
# Check Python version
python --version

# Check dependencies
pip list | findstr flask

# Reinstall dependencies
pip install -r requirements.txt
```

---

## WHAT EACH TEST CHECKS

| Test | What it verifies | Pass if |
|------|------------------|---------|
| Server Status | Flask running | Status 200 |
| Create Workflow | Can create workflows | Returns workflow ID |
| List Workflows | Can retrieve workflows | Returns list |
| Run Workflow | Can execute workflows | Returns run ID |
| IF/ELSE | Conditional logic works | Both branches execute |
| FOR-EACH | Loop processing works | All items processed |
| Variables | Data persistence | Variables stored/retrieved |
| Voice | Voice commands work | Interactive menu responds |

---

## FULL AUTOMATION TEST

Run this to test the complete automation system:

```powershell
# E-commerce order automation
$workflow = @{
    "name" = "E-Commerce Order Processing"
    "nodes" = @(
        @{"id" = "1"; "type" = "webhook_trigger"; "config" = @{"path" = "/orders"}},
        @{"id" = "2"; "type" = "if"; "config" = @{
            "condition" = "input.total > 100"
            "then_node" = "3"
            "else_node" = "4"
        }},
        @{"id" = "3"; "type" = "email_send"; "config" = @{
            "to" = "input.customer_email"
            "subject" = "VIP Order Confirmation"
        }},
        @{"id" = "4"; "type" = "email_send"; "config" = @{
            "to" = "input.customer_email"
            "subject" = "Order Confirmation"
        }},
        @{"id" = "5"; "type" = "log"; "config" = @{"message" = "Order processed"}}
    )
    "edges" = @(
        @{"from" = "1"; "to" = "2"},
        @{"from" = "2"; "to" = "3"},
        @{"from" = "2"; "to" = "4"},
        @{"from" = "3"; "to" = "5"},
        @{"from" = "4"; "to" = "5"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest 'http://localhost:5000/create' -Method POST -Body $workflow -UseBasicParsing
Write-Host "E-Commerce automation created!"
```

---

**Ready to test? Start with the QUICK TEST above!** 
