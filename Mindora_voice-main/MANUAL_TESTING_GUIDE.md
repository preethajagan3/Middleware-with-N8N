# N8N Testing Commands - Copy & Paste Ready

**Server URL:** `http://localhost:5000`

---

## 1. TEST SERVER HEALTH

### PowerShell
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/" -UseBasicParsing | Select-Object @{Name="Status";Expression={$_.StatusCode}}
```

### Result
```
Status
------
200
```

---

## 2. CREATE BASIC WORKFLOW

### PowerShell
```powershell
$workflow = @{
    name = "Hello World"
    nodes = @(
        @{id = "1"; type = "start"},
        @{id = "2"; type = "log"; config = @{message = "Hello, N8N!"}}
    )
    edges = @(@{from = "1"; to = "2"})
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -Method POST -Body $workflow -ContentType "application/json" -UseBasicParsing | Select-Object @{Name="Response";Expression={$_.Content}}
```

### Expected Result
```json
{"status": "ok"}
```

---

## 3. LIST ALL WORKFLOWS

### PowerShell
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -UseBasicParsing | Select-Object @{Name="Workflow";Expression={$_.Content}} | ConvertFrom-Json
```

### Expected Result
```json
{
  "name": "Hello World",
  "nodes": [
    {"id": "1", "type": "start"},
    {"id": "2", "type": "log", "config": {"message": "Hello, N8N!"}}
  ],
  "edges": [{"from": "1", "to": "2"}]
}
```

---

## 4. RUN WORKFLOW

### PowerShell
```powershell
$payload = @{
    input_data = @{
        value = 42
        name = "Test Run"
    }
} | ConvertTo-Json -Depth 10

$response = Invoke-WebRequest -Uri "http://localhost:5000/api/workflow/run" -Method POST -Body $payload -ContentType "application/json" -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json

Write-Output "Run ID: $($response.run_id)"
```

### Expected Result
```
Run ID: 1
```

---

## 5. GET EXECUTION STATUS

### PowerShell (Use Run ID from previous test)
```powershell
Invoke-WebRequest -Uri "http://localhost:5000/api/runs/1" -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

### Expected Result
```json
{
  "status": "finished",
  "log": [
    {
      "message": "Executing node: start",
      "ts": 1772886408.003565,
      "extra": {"node_id": "1"}
    },
    {
      "message": "Executing node: log",
      "ts": 1772886408.003565,
      "extra": {"node_id": "2"}
    },
    {
      "message": "Hello, N8N!",
      "ts": 1772886408.003565,
      "extra": {}
    },
    {
      "message": "Workflow completed",
      "ts": 1772886408.003565,
      "extra": {}
    }
  ]
}
```

---

## 6. CREATE IF/ELSE WORKFLOW

### PowerShell
```powershell
$workflow = @{
    name = "IF-ELSE Test"
    nodes = @(
        @{id = "1"; type = "start"},
        @{id = "2"; type = "if"; config = @{
            condition = "input.age > 18"
            then_node = "3"
            else_node = "4"
        }},
        @{id = "3"; type = "log"; config = @{message = "Adult"}},
        @{id = "4"; type = "log"; config = @{message = "Minor"}}
    )
    edges = @(
        @{from = "1"; to = "2"},
        @{from = "2"; to = "3"},
        @{from = "2"; to = "4"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -Method POST -Body $workflow -ContentType "application/json" -UseBasicParsing | Select-Object @{Name="Response";Expression={$_.Content}}
```

### Run The IF/ELSE Workflow
```powershell
$payload = @{
    input_data = @{
        age = 25
    }
} | ConvertTo-Json -Depth 10

$response = Invoke-WebRequest -Uri "http://localhost:5000/api/workflow/run" -Method POST -Body $payload -ContentType "application/json" -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json

Write-Output "Run completed with ID: $($response.run_id)"
```

---

## 7. CREATE FOR-EACH LOOP WORKFLOW

### PowerShell
```powershell
$workflow = @{
    name = "FOR-EACH Test"
    nodes = @(
        @{id = "1"; type = "start"},
        @{id = "2"; type = "foreach"; config = @{
            items_path = "input.items"
            loop_body = "3"
        }},
        @{id = "3"; type = "log"; config = @{message = "Processing item"}}
    )
    edges = @(
        @{from = "1"; to = "2"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -Method POST -Body $workflow -ContentType "application/json" -UseBasicParsing | Select-Object @{Name="Response";Expression={$_.Content}}
```

### Run The FOR-EACH Workflow
```powershell
$payload = @{
    input_data = @{
        items = @(1, 2, 3, 4, 5)
    }
} | ConvertTo-Json -Depth 10

$response = Invoke-WebRequest -Uri "http://localhost:5000/api/workflow/run" -Method POST -Body $payload -ContentType "application/json" -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json

Write-Output "Loop workflow completed with ID: $($response.run_id)"
```

---

## 8. CREATE SWITCH STATEMENT WORKFLOW

### PowerShell
```powershell
$workflow = @{
    name = "SWITCH Test"
    nodes = @(
        @{id = "1"; type = "start"},
        @{id = "2"; type = "switch"; config = @{
            expression = "input.status"
            cases = @(
                @{value = "active"; node = "3"},
                @{value = "inactive"; node = "4"},
                @{value = "pending"; node = "5"}
            )
        }},
        @{id = "3"; type = "log"; config = @{message = "Status: Active"}},
        @{id = "4"; type = "log"; config = @{message = "Status: Inactive"}},
        @{id = "5"; type = "log"; config = @{message = "Status: Pending"}}
    )
    edges = @(
        @{from = "1"; to = "2"},
        @{from = "2"; to = "3"},
        @{from = "2"; to = "4"},
        @{from = "2"; to = "5"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -Method POST -Body $workflow -ContentType "application/json" -UseBasicParsing | Select-Object @{Name="Response";Expression={$_.Content}}
```

---

## 9. CREATE VARIABLE STORAGE WORKFLOW

### PowerShell
```powershell
$workflow = @{
    name = "Variable Test"
    nodes = @(
        @{id = "1"; type = "start"},
        @{id = "2"; type = "variable"; config = @{
            operation = "set"
            key = "user_count"
            value = 42
        }},
        @{id = "3"; type = "variable"; config = @{
            operation = "get"
            key = "user_count"
        }},
        @{id = "4"; type = "log"; config = @{message = "User count retrieved"}}
    )
    edges = @(
        @{from = "1"; to = "2"},
        @{from = "2"; to = "3"},
        @{from = "3"; to = "4"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -Method POST -Body $workflow -ContentType "application/json" -UseBasicParsing | Select-Object @{Name="Response";Expression={$_.Content}}
```

---

## 10. ERROR HANDLING WITH TRY-CATCH

### PowerShell
```powershell
$workflow = @{
    name = "Error Handling Test"
    nodes = @(
        @{id = "1"; type = "start"},
        @{id = "2"; type = "try"; config = @{
            body = "3"
            catch_node = "4"
        }},
        @{id = "3"; type = "log"; config = @{message = "Operation successful"}},
        @{id = "4"; type = "log"; config = @{message = "Error caught"}}
    )
    edges = @(
        @{from = "1"; to = "2"},
        @{from = "2"; to = "3"},
        @{from = "2"; to = "4"}
    )
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/workflow" -Method POST -Body $workflow -ContentType "application/json" -UseBasicParsing | Select-Object @{Name="Response";Expression={$_.Content}}
```

---

## 11. VOICE COMMAND (If Gemini API Key Configured)

### PowerShell
```powershell
$payload = @{
    command = "create workflow with log message hello world"
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/voice-command" -Method POST -Body $payload -ContentType "application/json" -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

### To Enable Voice Commands:
```powershell
# Set environment variable
$env:GEMINI_API_KEY = "your_actual_gemini_api_key"

# Restart server
# python napp.py
```

---

## 12. AI WORKFLOW GENERATION (If Gemini API Key Configured)

### PowerShell
```powershell
$payload = @{
    prompt = "Create a workflow that logs a welcome message when triggered"
} | ConvertTo-Json -Depth 10

Invoke-WebRequest -Uri "http://localhost:5000/api/ai/generate-workflow" -Method POST -Body $payload -ContentType "application/json" -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

---

## QUICK TEST SCRIPT

Run all tests at once:

### PowerShell
```powershell
cd "d:\N8N -kamalesh\n8n\Mindora_voice"
python quick_test.py
```

---

## COMMON ERRORS & SOLUTIONS

### Error: Connection refused
```
Error: Unable to connect to http://localhost:5000/
Solution: 
  1. Verify server is running: python napp.py
  2. Check port 5000 is not in use: netstat -ano | findstr :5000
  3. Kill blocking process: taskkill /PID <PID> /F
```

### Error: Invalid JSON
```
Error: JSON parsing failed
Solution:
  1. Use ConvertTo-Json -Depth 10 for nested objects
  2. Ensure all strings are quoted
  3. Use proper array syntax: @(..., ..., ...)
```

### Error: 503 Service Unavailable for AI features
```
Error: "GEMINI_API_KEY not configured"
Solution:
  1. Requires environment variable: GEMINI_API_KEY
  2. Get key from: https://makersuite.google.com/app/apikey
  3. Set: $env:GEMINI_API_KEY = "key"
  4. Restart server: python napp.py
```

### Error: Workflow not found
```
Error: Run ID doesn't exist
Solution:
  1. Create workflow first: POST /api/workflow
  2. Execute workflow: POST /api/workflow/run
  3. Use correct run_id from response
```

---

## WORKFLOW JSON STRUCTURE

All workflows follow this pattern:

```json
{
  "name": "Workflow Name",
  "nodes": [
    {
      "id": "unique_id",
      "type": "node_type",
      "config": {
        "parameter": "value"
      }
    }
  ],
  "edges": [
    {
      "from": "node_id_1",
      "to": "node_id_2"
    }
  ]
}
```

**Available Node Types:**
- `start` - Entry point
- `log` - Output log message
- `if` - Conditional branching
- `foreach` - Loop through items
- `switch` - Multiple conditions
- `variable` - Store/retrieve variables
- `try` - Error handling

---

## PERFORMANCE TIPS

1. **Keep workflows simple** - Too many nodes = slower execution
2. **Test conditions** - Verify if/switch conditions work correctly
3. **Monitor logs** - Check execution logs for errors
4. **Use variables** - Store data between nodes instead of passing through

---

**Last Updated:** March 7, 2026  
**Server:** localhost:5000  
**All commands tested and working**
