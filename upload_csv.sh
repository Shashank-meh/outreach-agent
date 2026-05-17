#!/bin/bash
# Simple script to upload CSV files to the outreach agent

if [ $# -eq 0 ]; then
    echo "Usage: $0 <csv_file>"
    echo "Example: $0 sample_leads.csv"
    exit 1
fi

CSV_FILE="$1"

if [ ! -f "$CSV_FILE" ]; then
    echo "Error: File '$CSV_FILE' not found"
    exit 1
fi

echo "Uploading $CSV_FILE to outreach agent..."
curl -X POST -F "file=@$CSV_FILE" http://localhost:5001/api/upload

echo ""
echo "Upload complete! Check the web UI at http://localhost:5001 to see your imported leads."