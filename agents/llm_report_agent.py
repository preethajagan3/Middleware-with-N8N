import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_llm_report(report_type: str, payload: dict) -> str:
    """
    Return fully formatted HTML for UI sections with specific formatting for each type.
    """

    specific_instructions = ""
    if "comparison" in report_type.lower():
        specific_instructions = "- Focus ONLY on 'Current' vs 'Future' state.\n- Create ONE table (`<table class=\"report-table\">`) with two columns: 'Current Process' and 'Agentic AI Future'.\n- List key transformation points. Keep it extremely concise and neat."
    elif "simulation" in report_type.lower() or "recommendations" in report_type.lower():
        specific_instructions = "- List ONLY the recommended agents for this specific flow.\n- For each agent, provide its name and a concise description of 'What work it does'.\n- Use `<div class=\"report-card\">` for each agent or a clean table."
    elif "roi" in report_type.lower() or "metrics" in report_type.lower():
        specific_instructions = "- Provide meaningful metrics (time, cost, accuracy).\n- Present ROI projections clearly using cards or a professional table."
    elif "roadmap" in report_type.lower():
        specific_instructions = "- Provide a gradual implementation plan broken down by Days and Weeks (e.g., Day 1-3, Week 1, Week 2).\n- Be specific about tasks for each period."
    elif "industry_growth" in report_type.lower():
        specific_instructions = "- Provide a statistical comparison of 'Non-agentic' vs 'Agentic' AI efficiency growth.\n- Use the provided CSS classes for bar graphs: `<div class=\"growth-container\"><div class=\"growth-bar-group\">...</div></div>`.\n- Include 3 key industry metrics (e.g., Efficiency, Cost Savings, Accuracy) with clear numerical growth percentages.\n- Add a few `<div class=\"stat-card\"><div class=\"stat-num\">...</div></div>` for key highlights."

    prompt = f"""
    You are an Expert Agentic AI Transformation Analyst.
    Generate a premium, detailed HTML report section.

    SECTION TYPE: {report_type}
    PIPELINE DATA:
    {payload}

    SECTION-SPECIFIC INSTRUCTIONS:
    {specific_instructions}

    DESIGN GUIDELINES:
    - Use `<div class="report-section">` as the main container.
    - Use `<h2 class="report-heading">` for section titles.
    - Use `<div class="report-grid">` for displaying multiple content cards.
    - Use `<div class="report-card">` for individual insight blocks. Ensure they have enough padding and margin to not look "collapsed".
    - Use `<ul class="report-list">` for detailed bullet points.
    - Use `<table class="report-table">` for structured data or side-by-side comparisons.
    - Maintain a "neat" and logical order of information.
    - Add relevant emojis to headings.
    
    IMPORTANT RULES:
    - Return *clean HTML only*.
    - NO markdown, NO code blocks (```html), NO backticks.
    - Ensure professional tone and clean typography.
    """

    response = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.1-8b-instant",
    )

    return response.choices[0].message.content.strip()
