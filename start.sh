#!/bin/bash

# Outreach Agent UI - Startup Script

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🚀 Outreach Agent Web UI"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "    Please create a .env file with your ANTHROPIC_API_KEY"
    echo ""
fi

# Check Python version
PYTHON_VERSION=$(/usr/bin/python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $PYTHON_VERSION"

# Check if Flask is installed
if /usr/bin/python3 -c "import flask" 2>/dev/null; then
    FLASK_VERSION=$(/usr/bin/python3 -c "import flask; print(flask.__version__)")
    echo "✓ Flask $FLASK_VERSION"
else
    echo "✗ Flask not installed. Run: pip install -r requirements.txt"
    exit 1
fi

# Start the app
echo ""
echo "Starting server..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🌐 Web UI: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

/usr/bin/python3 app.py
