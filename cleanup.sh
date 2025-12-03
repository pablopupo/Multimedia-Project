#!/bin/bash

# cleanup.sh - Clean up all generated analysis data
# This allows you to re-run the analysis from scratch

echo "======================================================================="
echo "BACH EXPERT SYSTEM - CLEANUP SCRIPT"
echo "======================================================================="
echo ""

# Check if we're in the right directory
if [ ! -d "src" ] || [ ! -d "data" ]; then
    echo "Error: Please run this script from the project root directory"
    exit 1
fi

echo "This will delete all generated analysis data:"
echo "  - Database (data/bach_expert_system.db)"
echo "  - All visualizations (data/results/*.png, *.json)"
echo "  - Generated report (report/analysis.md)"
echo "  - Test files (data/test/)"
echo ""

read -p "Are you sure you want to continue? (y/N): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo ""
echo "Cleaning up generated files..."
echo ""

# Delete database
if [ -f "data/bach_expert_system.db" ]; then
    rm -f data/bach_expert_system.db
    echo "  ✓ Deleted database"
else
    echo "  - No database found"
fi

# Delete visualizations
if ls data/results/*.png 1> /dev/null 2>&1; then
    rm -f data/results/*.png
    echo "  ✓ Deleted PNG visualizations"
else
    echo "  - No PNG files found"
fi

if ls data/results/*.json 1> /dev/null 2>&1; then
    rm -f data/results/*.json
    echo "  ✓ Deleted JSON exports"
else
    echo "  - No JSON files found"
fi

# Delete report
if [ -f "report/analysis.md" ]; then
    rm -f report/analysis.md
    echo "  ✓ Deleted report"
else
    echo "  - No report found"
fi

# Delete test directory
if [ -d "data/test" ]; then
    rm -rf data/test
    echo "  ✓ Deleted test directory"
else
    echo "  - No test directory found"
fi

# Delete any PDF reports
if ls report/*.pdf 1> /dev/null 2>&1; then
    rm -f report/*.pdf
    echo "  ✓ Deleted PDF reports"
else
    echo "  - No PDF reports found"
fi

echo ""
echo "======================================================================="
echo "CLEANUP COMPLETE"
echo "======================================================================="
echo ""
echo "You can now run a fresh analysis with:"
echo "  python src/main.py"
echo ""
