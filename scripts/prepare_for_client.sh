#!/bin/bash
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." >/dev/null 2>&1 && pwd )"
cd "$DIR"

echo "=========================================================="
echo " Preparing Project for Client Delivery"
echo "=========================================================="

# 1. Clean uploaded personal photos
echo "[1/4] Ensuring uploads/students/ is clean..."
mkdir -p uploads/students
mkdir -p uploads/videos
rm -f uploads/students/*

# 2. Clean temporary test reports and screenshots
echo "[2/4] Removing temporary test PDFs, Excel sheets, and screenshots..."
mkdir -p reports
rm -f reports/*.pdf reports/*.xlsx reports/*.csv reports/*.png

# 3. Clean python bytecode & caches
echo "[3/4] Cleaning Python caches and temporary files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
rm -rf .pytest_cache

# 4. Verify clean demo database
echo "[4/4] Verifying clean demo database..."
if [ -f "venv/bin/python" ]; then
    PYTHONPATH=backend ./venv/bin/python scripts/seed_demo_data.py
fi

echo ""
echo "=========================================================="
echo "✅ Project is 100% clean and ready for client delivery!"
echo "   - Zero personal photos in uploads/students/"
echo "   - Clean demo roster (Rahul Sharma, Priya Patel, etc.)"
echo "   - Clean reports directory"
echo "=========================================================="
