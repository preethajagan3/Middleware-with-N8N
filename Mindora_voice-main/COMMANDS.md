"""
COMMANDS.md - Quick Command Reference for N8N Industrial Agent
Copy & paste ready commands for testing and managing your application
"""

# N8N Industrial Agent - Quick Command Reference

## 🚀 **Startup Commands**

### Start the Application
```powershell
python napp.py
```

### Start in Background (Keep Terminal Free)
```powershell
$job = Start-Job -ScriptBlock { python napp.py } -WorkingDirectory "d:\N8N -kamalesh\n8n\Mindora_voice"
Write-Host "Application started in background. Job ID: $($job.Id)"
```

### Check if Server is Running
```powershell
Invoke-WebRequest 'http://localhost:5000/' -UseBasicParsing | Select-Object StatusCode, StatusDescription
```

---

## 🧪 **Testing Commands**

### Run Automated Test Suite (Python)
```powershell
python test_all.py
```

### Quick Health Check
```powershell
Invoke-WebRequest 'http://localhost:5000/health/status' -UseBasicParsing | Select-Object -ExpandProperty Content
```

### View Metrics
```powershell
Invoke-WebRequest 'http://localhost:5000/health/metrics' -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | Format-List
```

---

## 🔐 **Authentication Commands**

### Login & Get Token
```powershell
$loginBody = @{
    username = "admin"
    password = "admin"
} | ConvertTo-Json

$response = Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/v1/auth/login' `
    -Method POST `
    -Body $loginBody `
    -ContentType 'application/json' `
    -UseBasicParsing

$token = ($response.Content | ConvertFrom-Json).access_token
Write-Host "✅ Token: $token"
$token | Set-Clipboard
Write-Host "Clone: Token copied to clipboard"
```

### Save Token to Variable
```powershell
$token = "YOUR_TOKEN_HERE"
$headers = @{
    'Authorization' = "Bearer $token"
    'Content-Type' = 'application/json'
}
```

---

## 📊 **Workflow Management Commands**

### List All Workflows
```powershell
$token = "YOUR_TOKEN_HERE"
$headers = @{'Authorization' = "Bearer $token"; 'Content-Type' = 'application/json'}

Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/v1/workflows' `
    -Headers $headers `
    -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | Format-List
```

### Create Workflow
```powershell
$token = "YOUR_TOKEN_HERE"
$headers = @{'Authorization' = "Bearer $token"; 'Content-Type' = 'application/json'}

$workflow = @{
    name = "My Test Workflow"
    description = "Test workflow for automation"
    nodes = @(@{id='1'; type='start'; label='Start'})
    edges = @()
    trigger_type = "manual"
} | ConvertTo-Json

$response = Invoke-WebRequest `
    -Uri 'http://localhost:5000/api/v1/workflows' `
    -Method POST `
    -Body $workflow `
    -Headers $headers `
    -UseBasicParsing

$response.Content | ConvertFrom-Json | Format-List
```

### Execute Workflow
```powershell
$workflowId = 1  # Replace with your workflow ID
$token = "YOUR_TOKEN_HERE"
$headers = @{'Authorization' = "Bearer $token"; 'Content-Type' = 'application/json'}

$execution = @{ input = "test data" } | ConvertTo-Json

$response = Invoke-WebRequest `
    -Uri "http://localhost:5000/api/v1/workflows/$workflowId/execute" `
    -Method POST `
    -Body $execution `
    -Headers $headers `
    -UseBasicParsing

$response.Content | ConvertFrom-Json | Format-List
```

### Get Workflow Details
```powershell
$workflowId = 1  # Replace with your workflow ID
$token = "YOUR_TOKEN_HERE"
$headers = @{'Authorization' = "Bearer $token"; 'Content-Type' = 'application/json'}

Invoke-WebRequest `
    -Uri "http://localhost:5000/api/v1/workflows/$workflowId" `
    -Headers $headers `
    -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | Format-List
```

---

## ⚙️ **Configuration Commands**

### View Logs
```powershell
# Live tail logs
Get-Content -Path "logs/n8n_agent.log" -Wait
```

### View Last 50 Log Lines
```powershell
Get-Content -Path "logs/n8n_agent.log" -Tail 50
```

### Clear Logs
```powershell
Clear-Content -Path "logs/n8n_agent.log"
Write-Host "✅ Logs cleared"
```

### View .env Configuration
```powershell
Get-Content .env
```

### Update .env Setting
```powershell
$envContent = Get-Content .env
$envContent -replace "SETTING_NAME=.*", "SETTING_NAME=new_value" | Set-Content .env
Write-Host "✅ Configuration updated"
```

---

## 🐍 **Python Direct Testing**

### Test Database Connection
```powershell
python -c "
from database import SessionLocal, Workflow
db = SessionLocal()
count = db.query(Workflow).count()
print(f'✅ Database connected. Workflows: {count}')
db.close()
"
```

### Test Caching
```powershell
python -c "
from cache import cache_manager
cache_manager.set('test', 'value', timeout=60)
val = cache_manager.get('test')
print(f'✅ Cache working: {val}')
"
```

### Test Job Queue
```powershell
python -c "
from worker_queue import job_queue, Job
job = Job(job_id='test1', task_name='test', payload={})
job_queue.enqueue(job)
print(f'✅ Queue size: {job_queue.size()}')
"
```

### Test Authentication
```powershell
python -c "
from auth import TokenManager, password_manager
token = TokenManager.create_access_token({'user_id': 1, 'username': 'test'})
print(f'✅ Token created: {token[:30]}...')
payload = TokenManager.verify_token(token)
print(f'✅ Token verified: {payload}')
"
```

### Test Data Validation
```powershell
python -c "
from utils import DataValidator
print(f'Email valid: {DataValidator.validate_email(\"test@example.com\")}')
print(f'URL valid: {DataValidator.validate_url(\"https://example.com\")}')
print(f'Phone valid: {DataValidator.validate_phone(\"+1234567890\")}')
"
```

---

## 📈 **Monitoring Commands**

### Check System Health in Real-Time
```powershell
while ($true) {
    Clear-Host
    Write-Host "=== N8N Agent Health ===" -ForegroundColor Cyan
    
    $health = Invoke-WebRequest 'http://localhost:5000/health/status' -UseBasicParsing -ErrorAction SilentlyContinue
    if ($health) {
        $health.Content | ConvertFrom-Json | Format-List
    } else {
        Write-Host "❌ Health endpoint not responding"
    }
    
    Start-Sleep -Seconds 5
}
```

### Monitor Metrics
```powershell
while ($true) {
    Clear-Host
    Write-Host "=== N8N Agent Metrics ===" -ForegroundColor Cyan
    
    $metrics = Invoke-WebRequest 'http://localhost:5000/health/metrics' -UseBasicParsing -ErrorAction SilentlyContinue
    if ($metrics) {
        $metrics.Content | ConvertFrom-Json | Select-Object workflow_executions, successful_executions, failed_executions, api_calls | Format-List
    } else {
        Write-Host "❌ Metrics endpoint not responding"
    }
    
    Start-Sleep -Seconds 5
}
```

### View API Requests
```powershell
# Shows last 20 API requests
Get-Content "logs/n8n_agent.log" -Tail 20 | Select-String "GET|POST|PUT|DELETE" | Format-List
```

---

## 🛠️ **Management Commands**

### Restart Application
```powershell
# Stop all Python processes
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# Start again
cd "d:\N8N -kamalesh\n8n\Mindora_voice"
python napp.py
```

### Kill Background Job
```powershell
$job = Get-Job | Where-Object { $_.Command -like "*napp.py*" }
if ($job) {
    Stop-Job -Job $job
    Remove-Job -Job $job
    Write-Host "✅ Job stopped"
}
```

### Check Port Usage
```powershell
# Check if port 5000 is in use
netstat -ano | Select-String ":5000"
```

### Kill Process on Port 5000
```powershell
# If port 5000 is stuck
$process = Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue
if ($process) {
    Stop-Process -Id $process.OwningProcess -Force
    Write-Host "✅ Process on port 5000 terminated"
}
```

---

## 📝 **Database Commands**

### Backup Database
```powershell
Copy-Item "n8n_agent.db" "n8n_agent.backup.db"
Write-Host "✅ Database backed up"
```

### Reset Database
```powershell
Remove-Item "n8n_agent.db" -ErrorAction SilentlyContinue
Write-Host "✅ Database reset. Restart app to reinitialize"
```

### Check Database Size
```powershell
$file = Get-Item "n8n_agent.db" -ErrorAction SilentlyContinue
if ($file) {
    Write-Host "Database size: $([math]::Round($file.Length/1MB, 2)) MB"
}
```

---

## 🌐 **API Testing (cURL / PowerShell One-Liners)

### Login
```powershell
curl -X POST http://localhost:5000/api/v1/auth/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin\"}"
```

### List Workflows
```powershell
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:5000/api/v1/workflows
```

### Create Workflow
```powershell
curl -X POST http://localhost:5000/api/v1/workflows -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" -d "{\"name\":\"Test\",\"description\":\"Test\",\"nodes\":[],\"edges\":[],\"trigger_type\":\"manual\"}"
```

### Execute Workflow
```powershell
curl -X POST http://localhost:5000/api/v1/workflows/1/execute -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" -d "{\"input\":\"test\"}"
```

### Health Status
```powershell
curl http://localhost:5000/health/status
```

### Metrics
```powershell
curl http://localhost:5000/health/metrics
```

---

## 🔍 **Debugging Commands**

### Check Python Version
```powershell
python --version
```

### Check Installed Packages
```powershell
pip list | Select-String flask,requests,sqlalchemy,jwt
```

### Run with Debug Output
```powershell
$env:FLASK_ENV = "development"
$env:FLASK_DEBUG = 1
python napp.py
```

### Test Import
```powershell
python -c "from napp import app; print('✅ App imports successfully')"
```

### List All Routes
```powershell
python -c "
from napp import app
for rule in app.url_map.iter_rules():
    print(f'{rule.endpoint}: {rule.rule} [{rule.methods}]')
"
```

---

## 📚 **Documentation Commands**

### View README
```powershell
Get-Content README.md | more
```

### View Features
```powershell
Get-Content FEATURES.md | more
```

### View Quick Reference
```powershell
Get-Content QUICK_REFERENCE.md | more
```

### View Integration Guide
```powershell
Get-Content INTEGRATION_GUIDE.md | more
```

---

## ⚡ **Useful Shortcuts**

### Set Token as Persistent Variable
```powershell
# Run once to get token
$global:TOKEN = (Invoke-WebRequest 'http://localhost:5000/api/v1/auth/login' -Method POST -Body '{"username":"admin","password":"admin"}' -ContentType 'application/json' -UseBasicParsing).Content | ConvertFrom-Json | Select-Object -ExpandProperty access_token

# Use in any command
$headers = @{'Authorization' = "Bearer $global:TOKEN"; 'Content-Type' = 'application/json'}
```

### Create Workflow Quickly
```powershell
function New-Workflow {
    param([string]$Name, [string]$Description)
    
    $workflow = @{
        name = $Name
        description = $Description
        nodes = @(@{id='1'; type='start'})
        edges = @()
        trigger_type = "manual"
    } | ConvertTo-Json
    
    Invoke-WebRequest `
        -Uri 'http://localhost:5000/api/v1/workflows' `
        -Method POST `
        -Body $workflow `
        -Headers @{'Authorization' = "Bearer $global:TOKEN"; 'Content-Type' = 'application/json'} `
        -UseBasicParsing | Select-Object -ExpandProperty Content
}

# Usage
New-Workflow -Name "Test" -Description "My test workflow"
```

### Quick Health Check Function
```powershell
function Test-N8NAgent {
    Write-Host "Testing N8N Agent..." -ForegroundColor Cyan
    
    try {
        $response = Invoke-WebRequest 'http://localhost:5000/health/status' -UseBasicParsing
        Write-Host "✅ Agent is healthy" -ForegroundColor Green
    } catch {
        Write-Host "❌ Agent is not responding" -ForegroundColor Red
    }
}

# Usage
Test-N8NAgent
```

---

## 💡 **Tips & Tricks**

### Copy Token to Clipboard
```powershell
(Invoke-WebRequest 'http://localhost:5000/api/v1/auth/login' -Method POST -Body '{"username":"admin","password":"admin"}' -ContentType 'application/json' -UseBasicParsing).Content | ConvertFrom-Json | Select-Object -ExpandProperty access_token | Set-Clipboard
Write-Host "✅ Token copied to clipboard"
```

### Pretty Print JSON
```powershell
$response | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

### Count Workflows
```powershell
$workflows = (Invoke-WebRequest 'http://localhost:5000/api/v1/workflows' -Headers @{'Authorization' = "Bearer $token"} -UseBasicParsing).Content | ConvertFrom-Json
Write-Host "Total workflows: $(if($workflows -is [array]) { $workflows.Count } else { 1 })"
```

### Monitor CPU/Memory
```powershell
Get-Process python | Select-Object Name, @{Label="CPU(%)"; Expression={$_.CPU}}, @{Label="Memory(MB)"; Expression={[math]::Round($_.WorkingSet/1MB, 2)}}
```

---

**All commands tested and ready to use! 🚀**
