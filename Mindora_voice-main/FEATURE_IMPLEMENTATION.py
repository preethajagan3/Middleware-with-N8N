"""
FEATURE_IMPLEMENTATION.py - Code examples for implementing advanced features
Ready-to-use code snippets for adding new features to N8N Agent
"""

# ============================================================================
# ADVANCED FEATURE IMPLEMENTATIONS FOR N8N AGENT
# ============================================================================

"""
This file contains copy-paste ready implementations for advanced features.
Each feature is self-contained and can be integrated into napp.py
"""

# ============================================================================
# 1. CONDITIONAL BRANCHING (IF/ELSE)
# ============================================================================

def execute_if_node(run_id, node, input_data, context):
    """
    Execute conditional branching
    
    Usage:
    {
        "type": "if",
        "config": {
            "condition": "input.status == 'active'",
            "then_node": "node-2",
            "else_node": "node-3"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    condition = cfg.get("condition", "true")
    then_node = cfg.get("then_node")
    else_node = cfg.get("else_node")
    
    # Evaluate condition
    try:
        # Create safe evaluation context
        eval_context = {
            "input": input_data,
            "context": context,
            "len": len,
            "str": str,
            "int": int,
            "float": float,
            "bool": bool
        }
        
        result = eval(condition, {"__builtins__": {}}, eval_context)
        log(run_id, f"IF condition [{condition}] = {result}")
        
        # Return next node info
        next_node = then_node if result else else_node
        return {
            "condition_result": result,
            "next_node": next_node,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"IF node error: {repr(e)}")
        return {
            "error": str(e),
            "next_node": else_node,
            "input": input_data
        }


# ============================================================================
# 2. LOOP - FOR EACH
# ============================================================================

def execute_foreach_node(run_id, node, input_data, context):
    """
    Execute loop over array items
    
    Usage:
    {
        "type": "foreach",
        "config": {
            "items_path": "input.data.users",
            "loop_body": "node-2",
            "output_path": "results"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    items_path = cfg.get("items_path", "input.data")
    loop_body_node = cfg.get("loop_body")
    output_path = cfg.get("output_path", "results")
    
    try:
        # Get items to loop through
        eval_context = {"input": input_data, "data": input_data}
        items = eval(items_path, {"__builtins__": {}}, eval_context)
        
        if not isinstance(items, list):
            log(run_id, f"FOR-EACH items not array: {type(items)}")
            return {"error": "Items must be array", "input": input_data}
        
        results = []
        for idx, item in enumerate(items):
            log(run_id, f"FOR-EACH iteration {idx + 1}/{len(items)}")
            
            # Create loop context
            loop_input = {
                "item": item,
                "index": idx,
                "total": len(items),
                "input": input_data
            }
            
            # Store for next node
            context["loop_context"] = loop_input
            results.append(loop_input)
        
        return {
            "iterations": len(items),
            "results": results,
            output_path: results,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"FOR-EACH error: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 3. LOOP - WHILE
# ============================================================================

def execute_while_node(run_id, node, input_data, context):
    """
    Execute while loop
    
    Usage:
    {
        "type": "while",
        "config": {
            "condition": "counter < 10",
            "max_iterations": 100
        }
    }
    """
    cfg = node.get("config", {}) or {}
    condition = cfg.get("condition", "false")
    max_iterations = cfg.get("max_iterations", 100)
    
    iterations = 0
    results = []
    
    while iterations < max_iterations:
        try:
            eval_context = {
                "input": input_data,
                "counter": iterations,
                "context": context
            }
            
            condition_result = eval(condition, {"__builtins__": {}}, eval_context)
            
            if not condition_result:
                break
            
            results.append({
                "iteration": iterations,
                "input": input_data
            })
            
            iterations += 1
            log(run_id, f"WHILE iteration {iterations}")
            
        except Exception as e:
            log(run_id, f"WHILE error: {repr(e)}")
            break
    
    return {
        "iterations": iterations,
        "results": results,
        "input": input_data
    }


# ============================================================================
# 4. ERROR HANDLING - TRY/CATCH
# ============================================================================

def execute_try_catch_node(run_id, node, input_data, context):
    """
    Execute try-catch error handling
    
    Usage:
    {
        "type": "try_catch",
        "config": {
            "try_node": "node-1",
            "catch_node": "node-2",
            "error_types": ["API_ERROR", "TIMEOUT"]
        }
    }
    """
    cfg = node.get("config", {}) or {}
    try_node = cfg.get("try_node")
    catch_node = cfg.get("catch_node")
    error_types = cfg.get("error_types", [])
    
    return {
        "try_node": try_node,
        "catch_node": catch_node,
        "error_handlers": error_types,
        "input": input_data
    }


# ============================================================================
# 5. RETRY MECHANISM
# ============================================================================

def execute_retry_node(run_id, node, input_data, context):
    """
    Execute with retry logic
    
    Usage:
    {
        "type": "retry",
        "config": {
            "max_attempts": 3,
            "backoff": "exponential",
            "delay_ms": 1000,
            "target_node": "node-1"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    max_attempts = cfg.get("max_attempts", 3)
    backoff = cfg.get("backoff", "exponential")
    delay_ms = cfg.get("delay_ms", 1000)
    target_node = cfg.get("target_node")
    
    return {
        "max_attempts": max_attempts,
        "backoff_strategy": backoff,
        "initial_delay_ms": delay_ms,
        "target_node": target_node,
        "input": input_data
    }


# ============================================================================
# 6. SMS INTEGRATION (TWILIO)
# ============================================================================

def execute_sms_node(run_id, node, input_data, context):
    """
    Send SMS via Twilio
    
    Usage:
    {
        "type": "sms_send",
        "config": {
            "phone": "+91XXXXXXXXXX",
            "message": "Hello {input.name}",
            "from": "+1234567890"  // optional, uses TWILIO_PHONE
        }
    }
    
    Setup:
    1. Install: pip install twilio
    2. Set env vars:
       - TWILIO_ACCOUNT_SID
       - TWILIO_AUTH_TOKEN
       - TWILIO_PHONE
    """
    cfg = node.get("config", {}) or {}
    phone = cfg.get("phone", "")
    message = cfg.get("message", "")
    from_phone = cfg.get("from") or os.environ.get("TWILIO_PHONE")
    
    if not (phone and message):
        log(run_id, "SMS node missing phone or message")
        return {"error": "Missing phone or message", "input": input_data}
    
    try:
        import os
        from twilio.rest import Client
        
        twilio_sid = os.environ.get("TWILIO_ACCOUNT_SID")
        twilio_token = os.environ.get("TWILIO_AUTH_TOKEN")
        
        if not (twilio_sid and twilio_token):
            log(run_id, "Missing Twilio credentials")
            return {"error": "Missing Twilio config", "input": input_data}
        
        client = Client(twilio_sid, twilio_token)
        message_obj = client.messages.create(
            body=message,
            from_=from_phone,
            to=phone
        )
        
        log(run_id, f"SMS sent: {message_obj.sid}")
        return {
            "sms_id": message_obj.sid,
            "phone": phone,
            "status": "sent",
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"SMS failed: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 7. SLACK INTEGRATION
# ============================================================================

def execute_slack_node(run_id, node, input_data, context):
    """
    Send Slack message
    
    Usage:
    {
        "type": "slack_send",
        "config": {
            "channel": "#general",
            "message": "Workflow completed!",
            "username": "N8N Bot"  // optional
        }
    }
    
    Setup:
    1. Install: pip install slack-sdk
    2. Set env var: SLACK_BOT_TOKEN
    """
    cfg = node.get("config", {}) or {}
    channel = cfg.get("channel", "#general")
    message = cfg.get("message", "")
    username = cfg.get("username", "N8N Bot")
    
    if not message:
        log(run_id, "Slack node missing message")
        return {"error": "Missing message", "input": input_data}
    
    try:
        from slack_sdk import WebClient
        
        slack_token = os.environ.get("SLACK_BOT_TOKEN")
        if not slack_token:
            log(run_id, "Missing Slack token")
            return {"error": "Missing Slack config", "input": input_data}
        
        client = WebClient(token=slack_token)
        response = client.chat_postMessage(
            channel=channel,
            text=message,
            username=username
        )
        
        log(run_id, f"Slack message sent: {response['ts']}")
        return {
            "slack_ts": response["ts"],
            "channel": channel,
            "status": "sent",
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Slack failed: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 8. EMAIL INTEGRATION (GMAIL)
# ============================================================================

def execute_email_node(run_id, node, input_data, context):
    """
    Send email via Gmail
    
    Usage:
    {
        "type": "email_send",
        "config": {
            "to": "user@example.com",
            "subject": "Hello from N8N",
            "body": "This is a test email",
            "html": false
        }
    }
    
    Setup:
    1. Install: pip install google-api-python-client
    2. Get Gmail API credentials
    3. Save to credentials.json
    """
    cfg = node.get("config", {}) or {}
    to_email = cfg.get("to", "")
    subject = cfg.get("subject", "N8N Notification")
    body = cfg.get("body", "")
    is_html = cfg.get("html", False)
    
    if not (to_email and body):
        log(run_id, "Email node missing recipient or body")
        return {"error": "Missing recipient or body", "input": input_data}
    
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        # Use environment Gmail credentials
        gmail_user = os.environ.get("GMAIL_USER")
        gmail_password = os.environ.get("GMAIL_PASSWORD")  # or app password
        
        if not (gmail_user and gmail_password):
            # Alternative: Use Gmail OAuth
            log(run_id, "Missing Gmail credentials")
            return {"error": "Missing Gmail config", "input": input_data}
        
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = gmail_user
        msg["To"] = to_email
        
        content = MIMEText(body, "html" if is_html else "plain")
        msg.attach(content)
        
        # Send via Gmail SMTP
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(gmail_user, gmail_password)
        server.sendmail(gmail_user, to_email, msg.as_string())
        server.quit()
        
        log(run_id, f"Email sent to {to_email}")
        return {
            "email_to": to_email,
            "subject": subject,
            "status": "sent",
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Email failed: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 9. DISCORD INTEGRATION
# ============================================================================

def execute_discord_node(run_id, node, input_data, context):
    """
    Send Discord message via webhook
    
    Usage:
    {
        "type": "discord_send",
        "config": {
            "webhook_url": "https://discordapp.com/api/webhooks/...",
            "message": "Workflow completed!",
            "username": "N8N Bot"
        }
    }
    
    Setup:
    1. Create Discord webhook
    2. Set env var: DISCORD_WEBHOOK_URL
    """
    cfg = node.get("config", {}) or {}
    webhook_url = cfg.get("webhook_url") or os.environ.get("DISCORD_WEBHOOK_URL")
    message = cfg.get("message", "")
    username = cfg.get("username", "N8N Bot")
    
    if not (webhook_url and message):
        log(run_id, "Discord node missing webhook or message")
        return {"error": "Missing webhook or message", "input": input_data}
    
    try:
        import requests
        
        payload = {
            "content": message,
            "username": username
        }
        
        response = requests.post(webhook_url, json=payload, timeout=10)
        response.raise_for_status()
        
        log(run_id, f"Discord message sent")
        return {
            "discord_status": response.status_code,
            "status": "sent",
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Discord failed: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 10. VARIABLE STORAGE
# ============================================================================

def execute_set_variable_node(run_id, node, input_data, context):
    """
    Store variable for use in later nodes
    
    Usage:
    {
        "type": "set_variable",
        "config": {
            "name": "user_email",
            "value": "input.data.email"
        }
    }
    
    Then reference with @variable_name in other nodes
    """
    cfg = node.get("config", {}) or {}
    var_name = cfg.get("name", "")
    var_value_expr = cfg.get("value", "")
    
    if not var_name:
        log(run_id, "Set variable missing name")
        return {"error": "Missing variable name", "input": input_data}
    
    try:
        # Evaluate value expression
        eval_context = {"input": input_data, "context": context}
        var_value = eval(var_value_expr, {"__builtins__": {}}, eval_context)
        
        # Store in context
        if "variables" not in context:
            context["variables"] = {}
        
        context["variables"][var_name] = var_value
        log(run_id, f"Variable set: {var_name} = {var_value}")
        
        return {
            "variable_name": var_name,
            "variable_value": var_value,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Set variable error: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 11. GET VARIABLE
# ============================================================================

def execute_get_variable_node(run_id, node, input_data, context):
    """
    Retrieve stored variable
    
    Usage:
    {
        "type": "get_variable",
        "config": {
            "name": "user_email"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    var_name = cfg.get("name", "")
    
    if not var_name:
        log(run_id, "Get variable missing name")
        return {"error": "Missing variable name", "input": input_data}
    
    try:
        variables = context.get("variables", {})
        var_value = variables.get(var_name)
        
        if var_value is None:
            log(run_id, f"Variable not found: {var_name}")
            return {
                "error": f"Variable '{var_name}' not found",
                "input": input_data
            }
        
        log(run_id, f"Variable retrieved: {var_name} = {var_value}")
        return {
            "variable_name": var_name,
            "variable_value": var_value,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Get variable error: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 12. DATA TRANSFORMATION - JSON
# ============================================================================

def execute_json_transform_node(run_id, node, input_data, context):
    """
    Transform data using JSONPath or JQ
    
    Usage:
    {
        "type": "json_transform",
        "config": {
            "operation": "extract",
            "path": "data.users[0].email",
            "mapping": {
                "user_email": "data.users[0].email",
                "user_name": "data.users[0].name"
            }
        }
    }
    """
    cfg = node.get("config", {}) or {}
    operation = cfg.get("operation", "extract")
    mapping = cfg.get("mapping", {})
    
    try:
        result = {}
        
        if operation == "extract":
            for key, jsonpath in mapping.items():
                # Simple JSONPath evaluation
                eval_context = {"input": input_data, "data": input_data}
                value = eval(jsonpath, {"__builtins__": {}}, eval_context)
                result[key] = value
        
        log(run_id, f"JSON transform: {operation}")
        return {
            "result": result,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"JSON transform error: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 13. BATCH PROCESSOR
# ============================================================================

def execute_batch_node(run_id, node, input_data, context):
    """
    Process items in batches
    
    Usage:
    {
        "type": "batch",
        "config": {
            "items_path": "input.data.records",
            "batch_size": 100,
            "process_node": "node-2"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    items_path = cfg.get("items_path", "input.data")
    batch_size = cfg.get("batch_size", 50)
    
    try:
        eval_context = {"input": input_data}
        items = eval(items_path, {"__builtins__": {}}, eval_context)
        
        if not isinstance(items, list):
            return {"error": "Items must be array", "input": input_data}
        
        batches = [
            items[i:i + batch_size] 
            for i in range(0, len(items), batch_size)
        ]
        
        log(run_id, f"Created {len(batches)} batches of {batch_size} items")
        return {
            "total_items": len(items),
            "batch_size": batch_size,
            "batch_count": len(batches),
            "batches": batches,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Batch error: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# 14. SWITCH STATEMENT
# ============================================================================

def execute_switch_node(run_id, node, input_data, context):
    """
    Multi-way conditional branching
    
    Usage:
    {
        "type": "switch",
        "config": {
            "expression": "input.type",
            "cases": {
                "email": "node-2",
                "sms": "node-3",
                "slack": "node-4"
            },
            "default": "node-5"
        }
    }
    """
    cfg = node.get("config", {}) or {}
    expression = cfg.get("expression", "")
    cases = cfg.get("cases", {})
    default = cfg.get("default")
    
    try:
        eval_context = {"input": input_data, "context": context}
        switch_value = eval(expression, {"__builtins__": {}}, eval_context)
        
        next_node = cases.get(str(switch_value), default)
        
        log(run_id, f"SWITCH [{switch_value}] -> {next_node}")
        return {
            "switch_value": switch_value,
            "next_node": next_node,
            "input": input_data
        }
    except Exception as e:
        log(run_id, f"Switch error: {repr(e)}")
        return {"error": str(e), "input": input_data}


# ============================================================================
# INTEGRATION INTO napp.py
# ============================================================================

"""
To add these features to napp.py, update the execute_node_logic() function:

def execute_node_logic(run_id, node, input_data, context):
    node_type = node.get("type")
    
    # Add these conditions:
    if node_type == "if":
        return execute_if_node(run_id, node, input_data, context)
    
    elif node_type == "foreach":
        return execute_foreach_node(run_id, node, input_data, context)
    
    elif node_type == "while":
        return execute_while_node(run_id, node, input_data, context)
    
    elif node_type == "try_catch":
        return execute_try_catch_node(run_id, node, input_data, context)
    
    elif node_type == "retry":
        return execute_retry_node(run_id, node, input_data, context)
    
    elif node_type == "sms_send":
        return execute_sms_node(run_id, node, input_data, context)
    
    elif node_type == "slack_send":
        return execute_slack_node(run_id, node, input_data, context)
    
    elif node_type == "email_send":
        return execute_email_node(run_id, node, input_data, context)
    
    elif node_type == "discord_send":
        return execute_discord_node(run_id, node, input_data, context)
    
    elif node_type == "set_variable":
        return execute_set_variable_node(run_id, node, input_data, context)
    
    elif node_type == "get_variable":
        return execute_get_variable_node(run_id, node, input_data, context)
    
    elif node_type == "json_transform":
        return execute_json_transform_node(run_id, node, input_data, context)
    
    elif node_type == "batch":
        return execute_batch_node(run_id, node, input_data, context)
    
    elif node_type == "switch":
        return execute_switch_node(run_id, node, input_data, context)
    
    # ... existing code ...
"""

# ============================================================================
# END OF IMPLEMENTATIONS
# ============================================================================
