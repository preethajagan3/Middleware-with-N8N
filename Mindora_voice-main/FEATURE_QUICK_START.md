# 🚀 FEATURE QUICK START GUIDE

## What You Want to Do Next?

Pick one and follow the steps:

---

## 1️⃣ **Add IF/ELSE Branching** (15 mins)

### What it does:
Run different nodes based on conditions

```
IF status == 'active' THEN send email ELSE log message
```

### Steps:

1. **Copy function** from `FEATURE_IMPLEMENTATION.py`:
   ```python
   def execute_if_node(run_id, node, input_data, context):
       # ... copy entire function
   ```

2. **Add to napp.py** in `execute_node_logic()`:
   ```python
   if node_type == "if":
       return execute_if_node(run_id, node, input_data, context)
   ```

3. **Test via voice**:
   ```powershell
   $body = @{command = "create workflow with if statement"} | ConvertTo-Json
   Invoke-WebRequest 'http://localhost:5000/api/voice-command' `
     -Method POST -Body $body -Headers $headers -UseBasicParsing
   ```

4. **Or test via API**:
   ```powershell
   $workflow = @{
       "name" = "Test IF"
       "nodes" = @(
           @{"id" = "1"; "type" = "start"},
           @{"id" = "2"; "type" = "if"; "config" = @{"condition" = "input.count > 5"; "then_node" = "3"; "else_node" = "4"}},
           @{"id" = "3"; "type" = "log"; "config" = @{"message" = "Count is high"}},
           @{"id" = "4"; "type" = "log"; "config" = @{"message" = "Count is low"}}
       )
       "edges" = @(
           @{"from" = "1"; "to" = "2"},
           @{"from" = "2"; "to" = "3"},
           @{"from" = "2"; "to" = "4"}
       )
   }
   
   Invoke-WebRequest 'http://localhost:5000/api/workflow' `
     -Method POST `
     -Headers $headers `
     -Body ($workflow | ConvertTo-Json -Depth 10) `
     -UseBasicParsing
   ```

---

## 2️⃣ **Add FOR-EACH Loop** (15 mins)

### What it does:
Repeat a process for each item in a list

```
FOR EACH user IN users_list: send them an email
```

### Steps:

1. **Copy** `execute_foreach_node()` from `FEATURE_IMPLEMENTATION.py`

2. **Add to napp.py**:
   ```python
   elif node_type == "foreach":
       return execute_foreach_node(run_id, node, input_data, context)
   ```

3. **Test**:
   ```powershell
   # Voice
   $body = @{command = "create workflow with foreach loop over users"} | ConvertTo-Json
   Invoke-WebRequest 'http://localhost:5000/api/voice-command' -Method POST -Body $body -Headers $headers
   
   # Or API
   $workflow = @{
       "nodes" = @(
           @{"id" = "1"; "type" = "start"},
           @{"id" = "2"; "type" = "foreach"; "config" = @{"items_path" = "input.users"; "loop_body" = "3"}},
           @{"id" = "3"; "type" = "log"; "config" = @{"message" = "Processing: input.item.name"}}
       )
       "edges" = @(@{"from" = "1"; "to" = "2"})
   }
   ```

---

## 3️⃣ **Add SMS Integration** (20 mins)

### What it does:
Send SMS messages via Twilio

```
Send SMS to +91XXXXXXXXXX: "Hello {name}!"
```

### Setup:

1. **Install Twilio SDK**:
   ```powershell
   pip install twilio
   ```

2. **Get Twilio credentials**:
   - Go to https://www.twilio.com
   - Sign up for free trial
   - Get Account SID, Auth Token, Phone Number

3. **Set environment variables**:
   ```powershell
   # PowerShell
   $env:TWILIO_ACCOUNT_SID = "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   $env:TWILIO_AUTH_TOKEN = "your_auth_token"
   $env:TWILIO_PHONE = "+1234567890"
   
   # Or in .env file
   TWILIO_ACCOUNT_SID=...
   TWILIO_AUTH_TOKEN=...
   TWILIO_PHONE=...
   ```

4. **Copy** `execute_sms_node()` from `FEATURE_IMPLEMENTATION.py`

5. **Add to napp.py**:
   ```python
   elif node_type == "sms_send":
       return execute_sms_node(run_id, node, input_data, context)
   ```

6. **Test**:
   ```powershell
   # Voice
   $body = @{command = "send sms to +919876543210 saying hello"} | ConvertTo-Json
   
   # API
   $workflow = @{
       "nodes" = @(
           @{"id" = "1"; "type" = "start"},
           @{"id" = "2"; "type" = "sms_send"; "config" = @{"phone" = "+919876543210"; "message" = "Hello from N8N!"}}
       )
       "edges" = @(@{"from" = "1"; "to" = "2"})
   }
   ```

---

## 4️⃣ **Add Slack Integration** (15 mins)

### What it does:
Send messages to Slack channels

```
Send to #general: "Workflow completed!"
```

### Setup:

1. **Install SDK**:
   ```powershell
   pip install slack-sdk
   ```

2. **Create Slack Bot**:
   - Go to https://api.slack.com
   - Create new app
   - Add "chat:write" scope
   - Install app to workspace
   - Copy Bot Token

3. **Set environment variable**:
   ```powershell
   $env:SLACK_BOT_TOKEN = "xoxb-your-token"
   ```

4. **Copy** `execute_slack_node()` from `FEATURE_IMPLEMENTATION.py`

5. **Add to napp.py**:
   ```python
   elif node_type == "slack_send":
       return execute_slack_node(run_id, node, input_data, context)
   ```

6. **Test**:
   ```powershell
   # Voice
   $body = @{command = "send message to slack channel general: workflow done"} | ConvertTo-Json
   ```

---

## 5️⃣ **Add Email Integration** (20 mins)

### What it does:
Send emails via Gmail

```
Send email to user@example.com: "Welcome!"
```

### Setup:

1. **Install SDK**:
   ```powershell
   pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client
   ```

2. **Set credentials**:
   ```powershell
   # Method 1: App Password (simpler)
   $env:GMAIL_USER = "your.email@gmail.com"
   $env:GMAIL_PASSWORD = "app-specific-password"
   
   # Method 2: OAuth (more secure, more complex)
   # Follow Google API docs
   ```

3. **Copy** `execute_email_node()` from `FEATURE_IMPLEMENTATION.py`

4. **Add to napp.py**:
   ```python
   elif node_type == "email_send":
       return execute_email_node(run_id, node, input_data, context)
   ```

5. **Test**:
   ```powershell
   # Voice
   $body = @{command = "send email to user@example.com with subject hello"} | ConvertTo-Json
   ```

---

## 6️⃣ **Add Discord Integration** (10 mins)

### What it does:
Send messages to Discord via webhooks

```
Send to Discord: "Workflow executed!"
```

### Setup:

1. **Create Discord Webhook**:
   - Open Discord server settings
   - Go to Integrations > Webhooks
   - Create webhook
   - Copy webhook URL

2. **Set environment variable**:
   ```powershell
   $env:DISCORD_WEBHOOK_URL = "https://discordapp.com/api/webhooks/..."
   ```

3. **Copy** `execute_discord_node()` from `FEATURE_IMPLEMENTATION.py`

4. **Add to napp.py**:
   ```python
   elif node_type == "discord_send":
       return execute_discord_node(run_id, node, input_data, context)
   ```

5. **Test**:
   ```powershell
   # Voice
   $body = @{command = "send message to discord"} | ConvertTo-Json
   ```

---

## 7️⃣ **Add Variable Storage** (10 mins)

### What it does:
Store and retrieve values between workflow steps

```
Step 1: Set user_email = input.email
Step 2: Send email to @user_email
```

### Steps:

1. **Copy** `execute_set_variable_node()` and `execute_get_variable_node()`

2. **Add to napp.py**:
   ```python
   elif node_type == "set_variable":
       return execute_set_variable_node(run_id, node, input_data, context)
   elif node_type == "get_variable":
       return execute_get_variable_node(run_id, node, input_data, context)
   ```

3. **Test**:
   ```python
   # Create workflow:
   # Step 1: set_variable (name="user_email", value="input.email")
   # Step 2: get_variable (name="user_email")
   # Step 3: send_email (to="@user_email")
   ```

---

## 🎯 **Pick Your First Feature**

### If you have 15 minutes:
- ✅ Add **IF/ELSE** - most useful, quick to implement
- ✅ Add **FOR-EACH** - very common use case
- ✅ Add **Variables** - foundational feature

### If you have 30 minutes:
- ✅ Add SMS + Slack + Email (all similar, just copy 3 functions)

### If you're a pro:
- ✅ Add all 14 features (copy-paste, should work first time)

---

## 🧪 **Testing Your Implementation**

### Test 1: Via Voice Command
```powershell
$token = "your_jwt_token"
$headers = @{"Authorization" = "Bearer $token"}

$body = @{
    "command" = "create workflow with if statement: if user is active then send email else log error"
} | ConvertTo-Json

$response = Invoke-WebRequest 'http://localhost:5000/api/voice-command' `
    -Method POST `
    -Headers $headers `
    -Body $body `
    -UseBasicParsing

$response.Content
```

### Test 2: Via Python
```python
import requests
import json

token = "your_jwt_token"
headers = {"Authorization": f"Bearer {token}"}

workflow = {
    "name": "Test Feature",
    "nodes": [
        {"id": "1", "type": "start"},
        {"id": "2", "type": "if", "config": {
            "condition": "input.status == 'active'",
            "then_node": "3",
            "else_node": "4"
        }},
        {"id": "3", "type": "log", "config": {"message": "Active!"}},
        {"id": "4", "type": "log", "config": {"message": "Inactive!"}}
    ],
    "edges": [
        {"from": "1", "to": "2"},
        {"from": "2", "to": "3"},
        {"from": "2", "to": "4"}
    ]
}

response = requests.post(
    'http://localhost:5000/api/workflow',
    headers=headers,
    json=workflow
)

print(response.json())
```

### Test 3: Via Automated Test Script
```python
# Create test_my_feature.py

import requests
import json

class TestMyFeature:
    def __init__(self, token):
        self.token = token
        self.headers = {"Authorization": f"Bearer {token}"}
    
    def test_if_statement(self):
        workflow = {...}  # from FEATURE_IMPLEMENTATION.py
        response = requests.post(
            'http://localhost:5000/api/workflow',
            headers=self.headers,
            json=workflow
        )
        assert response.status_code == 200
        print("✅ IF statement test passed")
    
    def test_foreach(self):
        # similar...
        pass
    
    def test_sms(self):
        # similar...
        pass

if __name__ == "__main__":
    # Get token first
    token = "jwt_token_here"
    tester = TestMyFeature(token)
    tester.test_if_statement()
    tester.test_foreach()
    tester.test_sms()
```

---

## ❓ **FAQ**

**Q: Do I need to restart the server?**
A: Yes, after modifying napp.py, restart `python napp.py`

**Q: Can I add multiple features at once?**
A: Yes! Copy all functions, add all conditions to execute_node_logic()

**Q: My feature isn't working, what do I check?**
A: 
1. Environment variables set correctly
2. Dependencies installed (pip list)
3. napp.py restarted
4. Check logs for errors
5. Test via API first, then voice

**Q: Can I test without real Twilio/Slack accounts?**
A: For Twilio/Slack/Discord, you need real accounts. For IF/FOREACH/Variables, no setup needed.

**Q: What if I make a mistake in the code?**
A: Python will show error in terminal. Fix and restart. Original napp.py is still there.

---

## 🔗 **Resources**

- Twilio: https://www.twilio.com/docs/
- Slack: https://slack.dev/
- Discord: https://discord.com/developers
- Google Gmail API: https://developers.google.com/gmail

---

## ✨ **You're Ready!**

Pick a feature, follow the steps, and add it to your N8N Agent today!

Need help? Check the error logs or review `FEATURE_IMPLEMENTATION.py` for the complete code.

**Happy coding! 🚀**
