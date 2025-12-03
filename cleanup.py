#!/usr/bin/env python3
"""
cleanup.py - Clean up all generated analysis data
This allows you to re-run the analysis from scratch

Usage:
    python cleanup.py              # Interactive mode (asks for confirmation)
    python cleanup.py --force      # Non-interactive mode (no confirmation)
"""

import os
import sys
import glob


def print_header():
    """Print header."""
    print("=" * 71)
    print("BACH EXPERT SYSTEM - CLEANUP SCRIPT")
    print("=" * 71)
    print()


def check_directory():
    """Check if we're in the right directory."""
    if not os.path.isdir("src") or not os.path.isdir("data"):
        print("Error: Please run this script from the project root directory")
        sys.exit(1)


def get_confirmation():
    """Ask user for confirmation."""
    print("This will delete all generated analysis data:")
    print("  - Database (data/bach_expert_system.db)")
    print("  - All visualizations (data/results/*.png, *.json)")
    print("  - Generated report (report/analysis.md)")
    print("  - Test files (data/test/)")
    print()

    response = input("Are you sure you want to continue? (y/N): ").strip().lower()

    if response not in ['y', 'yes']:
        print("Cleanup cancelled.")
        sys.exit(0)


def cleanup_files():
    """Clean up all generated files."""
    print()
    print("Cleaning up generated files...")
    print()

    files_deleted = 0

    # Delete database
    db_path = "data/bach_expert_system.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        print("  ✓ Deleted database")
        files_deleted += 1
    else:
        print("  - No database found")

    # Delete PNG visualizations
    png_files = glob.glob("data/results/*.png")
    if png_files:
        for f in png_files:
            os.remove(f)
        print(f"  ✓ Deleted {len(png_files)} PNG visualization(s)")
        files_deleted += len(png_files)
    else:
        print("  - No PNG files found")

    # Delete JSON exports
    json_files = glob.glob("data/results/*.json")
    if json_files:
        for f in json_files:
            os.remove(f)
        print(f"  ✓ Deleted {len(json_files)} JSON export(s)")
        files_deleted += len(json_files)
    else:
        print("  - No JSON files found")

    # Delete report
    report_path = "report/analysis.md"
    if os.path.exists(report_path):
        os.remove(report_path)
        print("  ✓ Deleted report")
        files_deleted += 1
    else:
        print("  - No report found")

    # Delete test directory
    test_dir = "data/test"
    if os.path.isdir(test_dir):
        import shutil
        shutil.rmtree(test_dir)
        print("  ✓ Deleted test directory")
        files_deleted += 1
    else:
        print("  - No test directory found")

    # Delete PDF reports
    pdf_files = glob.glob("report/*.pdf")
    if pdf_files:
        for f in pdf_files:
            os.remove(f)
        print(f"  ✓ Deleted {len(pdf_files)} PDF report(s)")
        files_deleted += len(pdf_files)
    else:
        print("  - No PDF reports found")

    return files_deleted


def main():
    """Main function."""
    print_header()
    check_directory()

    # Check for --force flag
    force = "--force" in sys.argv or "-f" in sys.argv

    if not force:
        get_confirmation()

    files_deleted = cleanup_files()

    print()
    print("=" * 71)
    print("CLEANUP COMPLETE")
    print("=" * 71)
    print()
    print(f"Deleted {files_deleted} file(s)/directory(ies)")
    print()
    print("You can now run a fresh analysis with:")
    print("  python src/main.py")
    print()


if __name__ == "__main__":
    main()
