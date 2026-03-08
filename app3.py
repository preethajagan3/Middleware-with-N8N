# app.py
import os
import io
import json
import time
import logging
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import PyPDF2
from dotenv import load_dotenv

# Agents
from agents.parsing_agent import parse_documents
from agents.knowledge_agent import analyze_content
from agents.pattern_agent import recognize_patterns
from agents.mapping_agent import map_to_framework
from agents.simulation_agent import simulate_agents
from agents.roadmap_agent import generate_roadmap

# Gemini LLM
import google.generativeai as genai


# ================================
# INITIAL SETUP
# ================================
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 200 * 1024 * 1024

app = Flask(__name__, static_folder=BASE_DIR, template_folder=BASE_DIR)
CORS(app)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES

logging.basicConfig(level=logging.INFO)


# ================================
# HELPERS
# ================================
def extract_text_from_pdf_bytes(b: bytes) -> str:
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(b))
        return "\n\n".join([p.extract_text() or "" for p in reader.pages])
    except:
        app.logger.error("PDF extraction error", exc_info=True)
        return ""


def chunk_text(text: str, size: int = 15000):
    """Split long text into safe chunks."""
    out = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        nl = text.rfind("\n", start, end)
        if nl > start:
            end = nl
        out.append(text[start:end])
        start = end
    return out


def clean_text(text):
    """Removes non-printable characters."""
    return ''.join(c for c in text if c.isprintable() or c in "\n\t ")


def safe_to_str(obj):
    """Convert anything to safe string."""
    try:
        if isinstance(obj, str):
            return clean_text(obj)
        return clean_text(json.dumps(obj, ensure_ascii=False))
    except:
        return clean_text(str(obj))


# ================================
# HEALTH CHECK
# ================================
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "gemini_api_key_loaded": bool(os.getenv("GEMINI_API_KEY"))
    })


# ================================
# 🔥 REAL LLM ENDPOINT
# ================================
@app.route("/api/report", methods=["POST"])
def generate_report():
    """
    Generates HTML section strictly from the document.
    Zero hallucination.
    """
    try:
        data = request.json
        section = data.get("section", "")
        documents = data.get("documents", [])

        if not documents:
            return jsonify({"success": False, "error": "No documents provided"}), 400

        # -----------------------------
        # Combine all document content
        # -----------------------------
        combined = ""
        meta = []

        for d in documents:
            name = d.get("name", "unknown")
            content = clean_text(d.get("content", "") or "")

            meta.append({"name": name, "length": len(content)})
            combined += f"\n\n--- Document: {name} ---\n{content}"

        # ---------------------------------------
        # If too large → use your content agent
        # ---------------------------------------
        if len(combined) > 15000:
            try:
                app.logger.info("[LLM] summarizing large document using analyze_content agent...")
                summary = analyze_content(documents)
                summary_text = safe_to_str(summary)
                combined = summary_text[:15000]
            except:
                app.logger.warning("[LLM] Summarization failed → fallback chunking")
                pieces = chunk_text(combined, 5000)
                combined = "\n\n".join(pieces[:3])

        # Build strict prompt
        human_section = section.replace("_", " ").title()

        prompt = f"""
You are an AI designed to analyze ONLY the provided document text.

SECTION REQUESTED: {human_section}

DOCUMENT METADATA:
{json.dumps(meta, indent=2)}

DOCUMENT TEXT:
------------------------------
{combined}
------------------------------

Your task:
- Extract ONLY factual information present in the document.
- If something is NOT found, explicitly write:
  "Information not available in the provided document."
- Output ONLY clean HTML (<h2>, <h3>, <p>, <ul>, <li>, <div>).
- Do NOT output markdown or code fences.
- The HTML MUST be directly usable in a webpage.

Generate the HTML now:
"""

        # -----------------------------
        # LLM CALL WITH RETRIES
        # -----------------------------
        model = genai.GenerativeModel("gemini-2.5-flash")

        last_err = None
        for attempt in range(3):
            try:
                app.logger.info(f"[LLM] Sending request (attempt {attempt+1}) for section: {section}")
                res = model.generate_content(prompt)
                html = (res.text or "").strip()

                if not html:
                    raise ValueError("Empty LLM response")

                return jsonify({"success": True, "report": html})

            except Exception as e:
                last_err = e
                app.logger.error(f"[LLM] Attempt {attempt+1} failed: {e}", exc_info=True)
                time.sleep(1 + attempt)

        return jsonify({"success": False, "error": str(last_err)}), 500

    except Exception as e:
        app.logger.error("[/api/report] Unhandled error", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


# ================================
# AGENT PIPELINE ENDPOINTS
# ================================
@app.route('/api/analyze/parse', methods=['POST'])
def parse_route():
    try:
        documents = request.json.get("documents", [])
        return jsonify({"success": True, "data": parse_documents(documents)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze/content', methods=['POST'])
def content_route():
    try:
        documents = request.json.get("documents", [])
        return jsonify({"success": True, "data": analyze_content(documents)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze/patterns', methods=['POST'])
def patterns_route():
    try:
        analysis = request.json.get("analysis", {})
        return jsonify({"success": True, "data": recognize_patterns(analysis)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze/framework', methods=['POST'])
def framework_route():
    try:
        data = request.json
        return jsonify({
            "success": True,
            "data": map_to_framework(data.get("patterns", {}), data.get("analysis", {}))
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze/simulate', methods=['POST'])
def simulate_route():
    try:
        data = request.json
        return jsonify({
            "success": True,
            "data": simulate_agents(data.get("framework", {}), data.get("documentCount", 0))
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/analyze/roadmap', methods=['POST'])
def roadmap_route():
    try:
        data = request.json
        return jsonify({
            "success": True,
            "data": generate_roadmap(data.get("framework", {}), data.get("simulation", {}))
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ================================
# FRONTEND SERVING
# ================================
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    root = os.path.dirname(os.path.abspath(__file__))

    if path == "" or path == "index3.html":
        return send_from_directory(root, "index3.html")

    full = os.path.join(root, path)
    if os.path.exists(full):
        return send_from_directory(root, path)

    return "Not Found", 404


# ================================
# RUN SERVER
# ================================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Agentic Backend Running")
    print(f"Gemini Key Loaded: {bool(os.getenv('GEMINI_API_KEY'))}")
    print("URL: http://localhost:5000")
    print("="*60 + "\n")

    app.run(host="0.0.0.0", port=5000, debug=True)
