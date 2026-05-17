#!/bin/bash

# Quick Start Guide for Outreach Agent UI

cat << 'EOF'
╔════════════════════════════════════════════════════════════════════════════╗
║                    OUTREACH AGENT - QUICK START GUIDE                     ║
╚════════════════════════════════════════════════════════════════════════════╝

🎯 THREE WAYS TO START THE UI:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. QUICK START (Recommended for Mac/Linux)
   ────────────────────────────────────────
   $ ./start.sh

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

2. MANUAL START
   ────────────
   $ /usr/bin/python3 app.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

3. USING VENV (Recommended for reproducibility)
   ──────────────────────────────────────────────
   
   First time setup:
   $ python3 -m venv venv
   $ source venv/bin/activate
   $ pip install -r requirements.txt
   
   Then run:
   $ python3 app.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ BEFORE YOU START - CHECKLIST
   ─────────────────────────────

   ☐ Have you created a .env file with ANTHROPIC_API_KEY?
     
     Create .env:
     $ cat > .env << 'ENVEOF'
     ANTHROPIC_API_KEY=sk-your-api-key-here
     ENVEOF

   ☐ Are all dependencies installed?
     
     Install them:
     $ pip install -r requirements.txt

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌐 ONCE RUNNING
   ────────────

   The web UI will be available at:
   ► http://localhost:5000

   You'll see:
   ✓ Real-time pipeline overview
   ✓ Lead management dashboard
   ✓ Import/export functionality
   ✓ Sequence generation controls

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 FIRST STEPS IN THE UI
   ──────────────────────

   1. Navigate to IMPORT section
   2. Upload your leads CSV file
   3. Click "IMPORT" - leads will be scored automatically
   4. View the DASHBOARD to see Hot/Warm/Cold breakdown
   5. Click "GENERATE SEQUENCES" to create AI outreach messages
   6. Review leads individually to see full details

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆘 TROUBLESHOOTING
   ────────────────

   Port 5000 already in use?
   → Edit app.py, change port 5000 to 5001, 5002, etc.
   → Or kill the process: lsof -ti:5000 | xargs kill -9

   Module not found error?
   → Install dependencies: pip install -r requirements.txt

   API key error?
   → Check .env file exists and ANTHROPIC_API_KEY is set correctly
   → Ensure your API key is valid and has available credits

   Database issues?
   → Delete outreach.db to reset: rm outreach.db
   → App will create a fresh database on next run

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 DOCUMENTATION
   ──────────────

   Full docs: See README_UI.md
   API docs: See app.py docstrings
   CLI usage: python3 main.py --help

╔════════════════════════════════════════════════════════════════════════════╗
║  Ready? Run: ./start.sh                                                    ║
║  or: /usr/bin/python3 app.py                                              ║
╚════════════════════════════════════════════════════════════════════════════╝
EOF
