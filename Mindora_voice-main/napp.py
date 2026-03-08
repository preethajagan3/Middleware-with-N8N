from flask import Flask, send_from_directory, request, jsonify
import threading
import time
import requests
import smtplib
from email.mime.text import MIMEText
import os
import json

# >>> NEW: extra imports
import sqlite3  # for db_sqlite node
from typing import Any, Dict
import traceback

try:
    import openai  # optional, for ai_openai node
except ImportError:
    openai = None

# --- AI imports added here ---
from groq import Groq
from dotenv import load_dotenv


app = Flask(__name__, static_folder='.', template_folder='.')

# ============== ENTERPRISE FEATURES: Initialize 35+ Professional Features ==============
enterprise_logger = None
try:
    # Import enterprise modules
    from database import init_db
    from middleware import init_middleware
    from api_v1 import register_api_blueprints
    from worker_queue import init_workers
    from logger import logger as enterprise_logger
    
    # Initialize database
    init_db()
    if enterprise_logger:
        enterprise_logger.info("✅ Database initialized")
    
    # Initialize middleware (rate limiting, CORS, error handling, security, logging)
    init_middleware(app)
    if enterprise_logger:
        enterprise_logger.info("✅ Middleware initialized")
    
    # Register API endpoints (10+ new endpoints for workflows, auth, monitoring)
    register_api_blueprints(app)
    if enterprise_logger:
        enterprise_logger.info("✅ API v1 endpoints registered")
    
    # Initialize worker pool for async job processing
    init_workers(num_workers=4)
    if enterprise_logger:
        enterprise_logger.info("✅ Worker pool initialized with 4 workers")
    
    print("\n" + "="*60)
    print("🚀 ENTERPRISE FEATURES ENABLED (35+ Professional Features)")
    print("="*60)
    print("✅ Database: SQLAlchemy ORM with 14 models")
    print("✅ Security: JWT, Encryption, Password Hashing, API Keys, RBAC")
    print("✅ API: 10+ RESTful endpoints (auth, workflows, monitoring)")
    print("✅ Cache: Memory/Redis with automatic fallback")
    print("✅ Queue: Async job processing with 4 workers")
    print("✅ Logging: Structured logging + metrics + health checks")
    print("✅ Middleware: Rate limit, CORS, Security, Error handling")
    print("="*60 + "\n")
    
except Exception as e:
    print(f"⚠️  Warning: Enterprise features not fully initialized: {e}")
    print("Your application will continue to work without them.")
    if enterprise_logger:
        enterprise_logger.error(f"Enterprise features initialization warning: {e}")

# --- AI Configuration ---
# Get Groq API key from environment ONLY (hardcoded keys are compromised!)
# To enable AI features, set the environment variable: GROQ_API_KEY
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_MODEL = 'llama-3.3-70b-versatile'  # Latest model for better performance

groq_client = None
if GROQ_API_KEY:
    try:
        groq_client = Groq(api_key=GROQ_API_KEY)
        print("✅ Groq API configured successfully from environment variable.")
    except Exception as e:
        print(f"❌ Error configuring Groq API: {e}")
        GROQ_API_KEY = None
else:
    print("⚠️ INFO: GROQ_API_KEY not set. AI features (voice commands, AI generation) will be disabled.")
    print("   To enable: set environment variable GROQ_API_KEY with your API key")
    GROQ_API_KEY = None

# In-memory "database"
workflows = {"current": {"nodes": [], "edges": []}}
runs = {}
run_counter = 1
last_cron_run = {}


# ---------- Helpers ----------

def log(run_id, message, extra=None):
    """Append a log entry for a run."""
    entry = {
        "ts": time.time(),
        "message": message,
        "extra": extra or {},
    }
    # Ensure the run exists and has a log list
    if run_id not in runs:
        runs[run_id] = {"status": "error", "log": []}
    runs[run_id]["log"].append(entry)


# >>> NEW: small helper to safely evaluate simple conditions
def safe_eval_condition(expr: str, env: Dict[str, Any]) -> bool:
    """
    Evaluate a simple boolean expression in a restricted environment.
    Example: "input.status_code == 200 and input.data.success == True"
    """
    allowed_builtins = {
        "True": True,
        "False": False,
        "None": None,
        "len": len,
        "int": int,
        "float": float,
        "str": str,
    }
    try:
        return bool(eval(expr, {"__builtins__": allowed_builtins}, env))
    except Exception:
        return False


# ---------- ENHANCED: Voice Command Processing with LLM ----------

@app.route("/api/voice-command", methods=["POST"])
def voice_command():
    """Process voice commands and convert them to workflow actions using LLM."""
    data = request.get_json(force=True)
    command = data.get("command", "").strip()

    if not command:
        return jsonify({"status": "ignored", "message": "Empty command"})

    print(f"🎙️ Mindora heard command: {command}")

    if not GROQ_API_KEY or not groq_client:
        return jsonify({
            "status": "error",
            "message": "AI Assistant is disabled. Please configure GROQ_API_KEY."
        }), 503

    try:
        # Use LLM to interpret the voice command
        
        # Enhanced system context for voice commands
        system_context = f"""
You are Mindora, a voice-controlled workflow automation assistant. Interpret natural language voice commands and determine the appropriate action.

Voice command: "{command}"

Available actions:
1. CREATE_WORKFLOW - User wants to create a new automation workflow
2. RUN_WORKFLOW - User wants to execute the current workflow
3. CLEAR_WORKFLOW - User wants to clear/delete the workflow
4. SAVE_WORKFLOW - User wants to save the workflow
5. ADD_NODE - User wants to add a specific node (gmail, http, delay, etc.)
6. HELP - User needs help or information
7. STATUS - User wants to know workflow status
8. UNKNOWN - Cannot determine intent

Respond with ONLY a JSON object in this format:
{{
  "action": "ACTION_NAME",
  "parameters": {{}},
  "message": "Friendly confirmation message to speak back to user",
  "workflow_prompt": "If CREATE_WORKFLOW, the natural language prompt to generate workflow"
}}

Examples:
- "create a workflow to send email" → {{"action": "CREATE_WORKFLOW", "workflow_prompt": "send email", "message": "Creating email workflow"}}
- "run it" → {{"action": "RUN_WORKFLOW", "message": "Running your workflow now"}}
- "clear everything" → {{"action": "CLEAR_WORKFLOW", "message": "Clearing the workflow"}}
- "add a delay of 5 seconds" → {{"action": "ADD_NODE", "parameters": {{"type": "delay", "seconds": 5}}, "message": "Adding 5 second delay"}}
"""

        response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "system", "content": system_context}],
            temperature=0.0
        )
        response_text = response.choices[0].message.content.strip()
        
        # Clean up markdown if present
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        response_text = response_text.strip()

        intent_data = json.loads(response_text)
        action = intent_data.get("action", "UNKNOWN")
        message = intent_data.get("message", "Processing your command")
        
        print(f"🧠 Mindora interpreted: {action}")
        
        result = {
            "status": "success",
            "command": command,
            "action": action,
            "message": message,
            "intent": intent_data
        }
        
        # Execute action if it's CREATE_WORKFLOW
        if action == "CREATE_WORKFLOW":
            workflow_prompt = intent_data.get("workflow_prompt", command)
            result["workflow_prompt"] = workflow_prompt
            
        return jsonify(result)

    except json.JSONDecodeError as e:
        print(f"❌ JSON parse error: {e}")
        return jsonify({
            "status": "error",
            "message": "Could not understand command",
            "command": command
        }), 400
    except Exception as e:
        print(f"❌ Voice command error: {e}")
        return jsonify({
            "status": "error",
            "message": f"Error processing command: {str(e)}",
            "command": command
        }), 500


# ---------- AI Agent (Enhanced) ----------

@app.route("/api/ai/generate-workflow", methods=["POST"])
def generate_workflow():
    """Use Gemini to interpret a natural language prompt and generate a workflow."""
    data = request.get_json(force=True)
    prompt = data.get("prompt", "")

    if not prompt:
        return jsonify({"error": "No prompt provided"}), 400

    if not GROQ_API_KEY or not groq_client:
        return jsonify({"error": "AI Assistant is disabled. Please configure GROQ_API_KEY."}), 503

    try:

        # System context defines the structure and available nodes for the AI
        system_context = f"""
You are a workflow automation assistant. Given a user's natural language description,
generate a JSON workflow with nodes and edges that accomplishes their goal.

Available node types:

- "start": Manual or initial run trigger (config: {{}})
- "cron": Periodic trigger (config: {{"interval": 60, "enabled": true}})
- "webhook": HTTP endpoint trigger (config: {{}})

- "http": Make HTTP requests (config: {{"method": "GET", "url": "", "headers": {{}}, "body": {{}}}})
- "delay": Wait for specified seconds (config: {{"seconds": 5}})
- "log": Log a message (config: {{"message": "Log input"}})

- "gmail_send": Send email via SMTP
  (config: {{"smtp_server": "smtp.gmail.com", "smtp_port": 587, "username": "", "password": "",
             "to": "", "subject": "", "body": ""}})

- "set": Set or override fields in the data
  (config: {{"fields": {{"key": "value", "another_key": 123}}}})

- "if": Conditional branching
  (config: {{"expression": "input.status_code == 200"}})

- "switch": Route based on a value
  (config: {{"property": "input.data.type"}})

- "function": Run custom Python code
  (config: {{"code": "result = input_data"}})
  The code must assign the output to a variable named 'result'.

- "merge": Merge current input with data stored in context
  (config: {{"keys": ["previous_step_key1", "previous_step_key2"]}})

- "split_in_batches": Split a list into smaller batches
  (config: {{"items_path": "input.items", "batch_size": 10}})

- "file_read": Read a file from disk
  (config: {{"path": "data/input.json", "mode": "text|json"}})

- "file_write": Write data to a file
  (config: {{"path": "data/output.json", "mode": "text|json"}})

- "db_sqlite": Run SQL on a local SQLite database
  (config: {{"db_path": "data/my.db", "query": "SELECT * FROM table", "params": []}})

- "ai_groq": Call Groq to process text
  (config: {{"prompt": "Summarize this", "input_path": "input.data.text"}})

- "ai_openai": Call OpenAI (if configured)
  (config: {{"model": "gpt-4o-mini", "prompt": "Summarize this", "input_path": "input.data.text"}})

Response format (JSON only, no markdown):
{{
  "nodes": [
    {{"id": "node-1", "type": "start", "label": "Start", "x": 100, "y": 100, "config": {{}}}},
    {{"id": "node-2", "type": "gmail_send", "label": "Send Email", "x": 300, "y": 100,
      "config": {{"smtp_server": "smtp.gmail.com", "smtp_port": 587, "username": "", "password": "",
                 "to": "user@example.com", "subject": "Hello", "body": "Message"}}}}
  ],
  "edges": [
    {{"id": "edge-1", "from": "node-1", "to": "node-2"}}
  ]
}}

Rules:
1. The start node should be "start", "cron", or "webhook" based on the prompt.
   If no trigger is specified, use "start".
2. Extract email recipient, subject, and body from the prompt when sending emails.
3. Leave authentication fields (username, password, API keys) empty for the user to fill.
4. Position nodes in a logical flow (x increases by 200-250 for each step).
5. Create edges connecting nodes in sequence.
6. Return ONLY valid JSON, no explanations or markdown.

User prompt: {prompt}
"""

        response = groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "system", "content": system_context}],
            temperature=0.0
        )
        workflow_text = response.choices[0].message.content.strip()

        # Clean up markdown code blocks if present
        if workflow_text.startswith("```"):
            workflow_text = workflow_text.split("```")[1]
            if workflow_text.startswith("json"):
                workflow_text = workflow_text[4:]
        workflow_text = workflow_text.strip()

        workflow_data = json.loads(workflow_text)

        return jsonify(workflow_data)

    except json.JSONDecodeError as e:
        return jsonify({
            "error": "Failed to parse AI response as JSON",
            "details": str(e),
            "raw_response": workflow_text if 'workflow_text' in locals() else None
        }), 500
    except Exception as e:
        return jsonify({"error": f"AI generation failed: {str(e)}"}), 500


# ---------- Routes ----------

@app.route("/")
def index():
    # Serve the combined front-end file
    return send_from_directory(".", "nindex.html")


@app.route("/api/workflow", methods=["GET", "POST"])
def workflow():
    """Get or save the single current workflow."""
    global workflows
    if request.method == "GET":
        return jsonify(workflows["current"])
    data = request.get_json(force=True)
    workflows["current"] = data
    return jsonify({"status": "ok"})


@app.route("/api/workflow/run", methods=["POST"])
def run_workflow_route():
    """Trigger execution of the current workflow from 'start' nodes."""
    wf = workflows.get("current")
    if not wf or not wf.get("nodes"):
        return jsonify({"error": "No workflow defined"}), 400

    run_id = start_run(start_from_node_id=None)
    return jsonify({"run_id": run_id})


@app.route("/api/runs/<run_id>", methods=["GET"])
def get_run(run_id):
    run = runs.get(run_id)
    if not run:
        return jsonify({"error": "Run not found"}), 404
    return jsonify(run)


@app.route("/webhook/<node_id>", methods=["GET", "POST"])
def webhook_trigger(node_id):
    """
    Webhook for 'webhook' trigger nodes.
    Starts a workflow execution from that node.
    """
    wf = workflows.get("current") or {}
    nodes_list = wf.get("nodes", [])
    nodes_dict = {n["id"]: n for n in nodes_list}

    node = nodes_dict.get(node_id)
    if not node or node.get("type") != "webhook":
        return jsonify({"error": "Webhook node not found"}), 404

    # Optional: capture payload from request
    payload = {
        "method": request.method,
        "args": request.args.to_dict(),
        "json": None,
        "form": request.form.to_dict(),
    }
    try:
        payload["json"] = request.get_json(silent=True)
    except Exception:
        payload["json"] = None

    run_id = start_run(start_from_node_id=node_id, initial_data=payload)
    return jsonify({"status": "queued", "run_id": run_id})


# ---------- Core execution engine ----------

def start_run(start_from_node_id=None, initial_data=None):
    """Create a new run and start a thread to execute the workflow."""
    global run_counter, runs
    wf = workflows.get("current")
    if not wf or not wf.get("nodes"):
        raise RuntimeError("No workflow defined")

    run_id = str(run_counter)
    run_counter += 1
    runs[run_id] = {"status": "queued", "log": []}

    t = threading.Thread(
        target=execute_workflow,
        args=(run_id, wf, start_from_node_id, initial_data or {}),
    )
    t.daemon = True
    t.start()

    return run_id


def execute_workflow(run_id, wf, start_from_node_id=None, initial_data=None):
    """Simple execution of a graph-style workflow."""
    runs[run_id]["status"] = "running"
    try:
        nodes = {n["id"]: n for n in wf.get("nodes", [])}
        edges = wf.get("edges", [])

        # Determine starting nodes
        if start_from_node_id:
            start_nodes = [nodes[start_from_node_id]] if start_from_node_id in nodes else []
        else:
            start_nodes = [n for n in nodes.values() if n.get("type") == "start"]

        if not start_nodes:
            log(run_id, "No start node found")
            runs[run_id]["status"] = "error"
            return

        context = {}

        for start in start_nodes:
            _execute_from_node(run_id, start, nodes, edges, context, initial_data or {})

        runs[run_id]["status"] = "finished"
        log(run_id, "Workflow completed")
    except Exception as e:
        runs[run_id]["status"] = "error"
        log(run_id, f"Workflow crashed: {repr(e)}")
        log(run_id, "Traceback", {"traceback": traceback.format_exc()})


def _execute_from_node(run_id, node, nodes, edges, context, input_data):
    """Execute a node and recursively follow its outgoing edges."""
    node_label = node.get("label") or node.get("type")
    log(run_id, f"Executing node: {node_label}", {"node_id": node.get("id")})

    output = execute_node_logic(run_id, node, input_data, context)

    # Follow outgoing edges
    for edge in edges:
        if edge.get("from") == node["id"]:
            next_node = nodes.get(edge.get("to"))
            if next_node:
                _execute_from_node(run_id, next_node, nodes, edges, context, output)


def execute_node_logic(run_id, node, input_data, context):
    """Core logic per node type."""
    node_type = node.get("type")
    cfg = node.get("config", {}) or {}

    # ---- Trigger-like nodes: just pass through ----
    if node_type in ("start", "cron", "webhook"):
        # Cron/webhook mainly act as triggers; we don't need extra logic here
        return input_data or {}

    # ---- HTTP Node ----
    if node_type == "http":
        method = (cfg.get("method") or "GET").upper()
        url = cfg.get("url") or ""
        headers = cfg.get("headers") or {}
        body = cfg.get("body") or {}

        if not url:
            log(run_id, "HTTP node missing URL, skipping", {"node": node.get("id")})
            return input_data

        try:
            log(run_id, f"HTTP {method} {url}", {"headers": headers, "body": body})
            if method in ("GET", "DELETE"):
                resp = requests.request(method, url, headers=headers, timeout=10)
            else:
                resp = requests.request(method, url, headers=headers, json=body, timeout=10)

            try:
                data = resp.json()
            except Exception:
                data = {"text": resp.text}
            out = {
                "status_code": resp.status_code,
                "data": data,
                "input": input_data  # Include input data for context
            }
            log(run_id, "HTTP response received", out)
            return out
        except Exception as e:
            log(run_id, f"HTTP request failed: {repr(e)}")
            return {"error": str(e), "input": input_data}

    # ---- Delay Node ----
    if node_type == "delay":
        try:
            seconds = float(cfg.get("seconds") or 0)
        except ValueError:
            seconds = 0

        log(run_id, f"Delay for {seconds} seconds")
        time.sleep(max(0, seconds))
        return input_data

    # ---- Log Node ----
    if node_type == "log":
        msg = cfg.get("message") or "LOG node"

        # Simple placeholder for dynamic data injection
        if "{{ $input" in msg:
            try:
                msg = msg.replace("{{ $input.data }}", json.dumps(input_data))
            except Exception:
                pass

        log(run_id, msg, {"input": input_data})
        return input_data

    # ---- Gmail Send Node (basic SMTP) ----
    if node_type == "gmail_send":
        """
        Very simple SMTP send using Gmail-like server.
        For Gmail, use an app password.
        """
        smtp_server = cfg.get("smtp_server") or "smtp.gmail.com"
        smtp_port = int(cfg.get("smtp_port") or 587)
        username = cfg.get("username") or ""
        password = cfg.get("password") or ""
        to_addr = cfg.get("to") or ""
        subject = cfg.get("subject") or "Automated Email"
        body = cfg.get("body") or "Hello from mini-n8n!"

        if not (username and password and to_addr):
            log(run_id, "Gmail node missing credentials or recipient, skipping")
            return input_data

        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = username
            msg["To"] = to_addr

            log(run_id, f"Sending email to {to_addr}")
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(username, password)
                server.send_message(msg)
            log(run_id, "Email sent successfully")
        except Exception as e:
            log(run_id, f"Email send failed: {repr(e)}")

        return input_data

    # >>> NEW: SET Node
    if node_type == "set":
        """
        Set or override fields in the current data.
        config: { "fields": { "key": "value", ... } }
        """
        fields = cfg.get("fields") or {}
        if not isinstance(input_data, dict):
            input_data = {"value": input_data}
        new_data = dict(input_data)
        new_data.update(fields)
        log(run_id, "Set node applied", {"fields": fields, "output": new_data})
        return new_data

    # >>> NEW: IF Node
    if node_type == "if":
        """
        Conditional branching based on expression.
        config: { "expression": "input.status_code == 200" }
        """
        expr = cfg.get("expression") or ""
        env = {
            "input": input_data,
            "context": context,
        }
        result = safe_eval_condition(expr, env)
        log(run_id, f"IF evaluated", {"expression": expr, "result": result})
        # We simply attach the result; branching is handled by edges in your graph design.
        return {
            "condition": result,
            "input": input_data,
        }

    # >>> NEW: SWITCH Node
    if node_type == "switch":
        """
        Switch based on a property in input.
        config: { "property": "input.data.type" }
        """
        prop = cfg.get("property") or ""
        value = None
        env = {
            "input": input_data,
            "context": context,
        }
        try:
            value = eval(prop, {"__builtins__": {}}, env) if prop else None
        except Exception:
            value = None
        log(run_id, "Switch node evaluated", {"property": prop, "value": value})
        return {
            "switch_value": value,
            "input": input_data,
        }

    # >>> NEW: FUNCTION Node
    if node_type == "function":
        """
        Run custom Python code.
        config: { "code": "result = input_data" }
        The code must set a variable named 'result'.
        """
        code = cfg.get("code") or "result = input_data"
        local_env = {
            "input_data": input_data,
            "context": context,
            "result": None,
        }
        try:
            exec(code, {"__builtins__": {}}, local_env)
            result = local_env.get("result", input_data)
            log(run_id, "Function node executed", {"code": code})
            return result
        except Exception as e:
            log(run_id, "Function node error", {"error": repr(e), "code": code})
            return input_data

    # >>> NEW: MERGE Node
    if node_type == "merge":
        """
        Merge context keys into current input.
        config: { "keys": ["key1", "key2"] }
        """
        keys = cfg.get("keys") or []
        merged = {}
        for k in keys:
            if k in context:
                merged[k] = context[k]
        if isinstance(input_data, dict):
            merged.update(input_data)
        else:
            merged["input"] = input_data
        log(run_id, "Merge node combined data", {"keys": keys})
        return merged

    # >>> NEW: SPLIT_IN_BATCHES Node (basic)
    if node_type == "split_in_batches":
        """
        Split a list into batches.
        config: { "items_path": "input.items", "batch_size": 10 }
        This implementation returns metadata; you can route based on it.
        """
        items_path = cfg.get("items_path") or "input"
        batch_size = int(cfg.get("batch_size") or 10)
        env = {"input": input_data, "context": context}
        items = []
        try:
            items = eval(items_path, {"__builtins__": {}}, env)
        except Exception:
            items = []
        if not isinstance(items, list):
            items = []
        batches = [items[i:i + batch_size] for i in range(0, len(items), batch_size)]
        log(run_id, "SplitInBatches executed", {"total_items": len(items), "batches": len(batches)})
        return {
            "batches": batches,
            "batch_size": batch_size,
            "total_items": len(items),
        }

    # >>> NEW: FILE_READ Node
    if node_type == "file_read":
        """
        Read file from disk.
        config: { "path": "data/input.json", "mode": "text|json" }
        """
        path = cfg.get("path") or ""
        mode = cfg.get("mode") or "text"
        if not path:
            log(run_id, "file_read missing path")
            return input_data
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            if mode == "json":
                try:
                    content = json.loads(content)
                except Exception:
                    log(run_id, "file_read JSON parse error", {"path": path})
            log(run_id, "file_read success", {"path": path})
            return {"file_path": path, "content": content}
        except Exception as e:
            log(run_id, "file_read error", {"path": path, "error": repr(e)})
            return input_data

    # >>> NEW: FILE_WRITE Node
    if node_type == "file_write":
        """
        Write data to file.
        config: { "path": "data/output.json", "mode": "text|json", "content_path": "input" }
        """
        path = cfg.get("path") or ""
        mode = cfg.get("mode") or "text"
        content_path = cfg.get("content_path") or "input"
        if not path:
            log(run_id, "file_write missing path")
            return input_data
        env = {"input": input_data, "context": context}
        try:
            content = eval(content_path, {"__builtins__": {}}, env)
        except Exception:
            content = input_data
        try:
            if mode == "json":
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(content, f, ensure_ascii=False, indent=2)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(str(content))
            log(run_id, "file_write success", {"path": path})
        except Exception as e:
            log(run_id, "file_write error", {"path": path, "error": repr(e)})
        return input_data

    # >>> NEW: DB_SQLITE Node
    if node_type == "db_sqlite":
        """
        Run SQL on a local SQLite database.
        config: { "db_path": "data/my.db", "query": "SELECT * FROM table", "params": [] }
        """
        db_path = cfg.get("db_path") or ""
        query = cfg.get("query") or ""
        params = cfg.get("params") or []
        if not (db_path and query):
            log(run_id, "db_sqlite missing db_path or query")
            return input_data
        try:
            conn = sqlite3.connect(db_path)
            cur = conn.cursor()
            cur.execute(query, params)
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []
            conn.commit()
            conn.close()
            result = {
                "rows": [dict(zip(columns, row)) for row in rows] if columns else rows,
                "columns": columns,
            }
            log(run_id, "db_sqlite query executed", {"db_path": db_path, "rows": len(rows)})
            return {"db_result": result, "input": input_data}
        except Exception as e:
            log(run_id, "db_sqlite error", {"error": repr(e), "db_path": db_path})
            return input_data

    # >>> NEW: AI_GROQ Node
    if node_type == "ai_groq":
        """
        Call Groq inside workflow.
        config: { "prompt": "Summarize this", "input_path": "input.data.text" }
        """
        if not GROQ_API_KEY or not groq_client:
            log(run_id, "ai_groq called but GROQ_API_KEY not configured")
            return input_data
        prompt = cfg.get("prompt") or "Process the given input:"
        input_path = cfg.get("input_path") or "input"
        env = {"input": input_data, "context": context}
        try:
            target = eval(input_path, {"__builtins__": {}}, env)
        except Exception:
            target = input_data
        full_prompt = f"{prompt}\n\nINPUT:\n{target}"
        try:
            resp = groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": full_prompt}],
                temperature=0.0
            )
            text = (resp.choices[0].message.content or "").strip()
            log(run_id, "ai_groq success")
            return {
                "ai_text": text,
                "input": input_data,
            }
        except Exception as e:
            log(run_id, "ai_groq error", {"error": repr(e)})
            return input_data

    # >>> NEW: AI_OPENAI Node
    if node_type == "ai_openai":
        """
        Call OpenAI if library and API key are available.
        config: { "model": "gpt-4o-mini", "prompt": "Summarize this", "input_path": "input.data.text" }
        """
        if openai is None or not os.environ.get("OPENAI_API_KEY"):
            log(run_id, "ai_openai not available (missing lib or OPENAI_API_KEY)")
            return input_data

        model_name = cfg.get("model") or "gpt-4o-mini"
        prompt = cfg.get("prompt") or "Process the given input:"
        input_path = cfg.get("input_path") or "input"
        env = {"input": input_data, "context": context}
        try:
            target = eval(input_path, {"__builtins__": {}}, env)
        except Exception:
            target = input_data
        full_prompt = f"{prompt}\n\nINPUT:\n{target}"

        try:
            client = openai.OpenAI()
            resp = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful automation assistant."},
                    {"role": "user", "content": full_prompt},
                ],
            )
            text = resp.choices[0].message.content
            log(run_id, "ai_openai success")
            return {
                "ai_text": text,
                "input": input_data,
            }
        except Exception as e:
            log(run_id, "ai_openai error", {"error": repr(e)})
            return input_data

    # Unknown node type
    log(run_id, f"Unknown node type: {node_type}, passing through")
    return input_data


# ---------- Cron scheduler ----------

def cron_loop():
    """
    Background loop that checks 'cron' nodes and fires them by interval.
    """
    global last_cron_run
    while True:
        try:
            wf = workflows.get("current") or {}
            nodes_list = wf.get("nodes", [])
            nodes_dict = {n["id"]: n for n in nodes_list}

            for node in nodes_list:
                if node.get("type") != "cron":
                    continue
                cfg = node.get("config", {}) or {}
                enabled = str(cfg.get("enabled", "true")).lower() in ("true", "1", "yes", "on")
                interval = float(cfg.get("interval") or 0)

                if not enabled or interval <= 0:
                    continue

                now = time.time()
                last = last_cron_run.get(node["id"], 0)
                if now - last >= interval:
                    # Time to fire this cron
                    last_cron_run[node["id"]] = now
                    # Start run in a new thread
                    start_run(start_from_node_id=node["id"],
                              initial_data={"source": "cron", "timestamp": now})
        except Exception as e:
            print(f"⚠️ Cron loop error: {e}")

        time.sleep(1)  # Check every second


# Start cron loop thread
cron_thread = threading.Thread(target=cron_loop, daemon=True)
cron_thread.start()

# ============== GRACEFUL SHUTDOWN ==============
def shutdown_handler():
    """Handle graceful shutdown of enterprise features"""
    try:
        from worker_queue import shutdown_workers
        from logger import logger as enterprise_logger
        enterprise_logger.info("🛑 Shutting down N8N Industrial Agent...")
        shutdown_workers()
        enterprise_logger.info("✅ Shutdown complete")
    except Exception as e:
        print(f"Shutdown error: {e}")

import atexit
atexit.register(shutdown_handler)

if __name__ == "__main__":
    print("=" * 60)
    print("🧠 Mini n8n Server - Enhanced Voice Edition")
    print("=" * 60)
    print("✅ Server running on http://127.0.0.1:5000")
    print("🎙️ Voice commands: Say 'Hey Mindora' followed by your command")
    print("🤖 AI Assistant: Type or speak your automation needs")
    print("=" * 60)
    # Setting use_reloader=False prevents the cron thread from running twice in debug mode
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)