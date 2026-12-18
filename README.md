# SkillBridge AI
    python -m venv venv
    venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000 and sign up. The database (instance/skillbridge.db) is created automatically.

The "AI" analyzer is rule-based: it compares your skills with role lists in data.py. No API key is needed.
This setup is for local use. For hosting, run it behind a production server with HTTPS.
