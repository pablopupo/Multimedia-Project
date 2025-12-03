# Contributing & Development Guide

## Cleaning Up Generated Data

After running the analysis, you may want to clean up generated files to re-run from scratch or before committing to Git.

### Using the Cleanup Script

**Option 1: Shell Script (macOS/Linux)**
```bash
./cleanup.sh
```

**Option 2: Python Script (Cross-platform)**
```bash
python cleanup.py
```

**Option 3: Force cleanup without confirmation**
```bash
python cleanup.py --force
```

### What Gets Cleaned Up

The cleanup scripts remove:
- ✗ Database (`data/bach_expert_system.db`)
- ✗ All visualizations (`data/results/*.png`, `*.json`)
- ✗ Generated report (`report/analysis.md`)
- ✗ Test files (`data/test/`)
- ✗ PDF reports (`report/*.pdf`)

### What Stays (Safe Files)

The cleanup scripts preserve:
- ✓ Source code (`src/*.py`)
- ✓ Configuration (`config.py`, `requirements.txt`)
- ✓ MIDI files (all Bach originals and AI harmonizations)
- ✓ Documentation (`README.md`, etc.)
- ✓ Virtual environment (`venv/`)

## Git Workflow

### What's Tracked by Git

**Included in repository:**
- All source code
- Configuration files
- Documentation
- MIDI files (Bach originals + AI harmonizations)
- Empty data directories (via `.gitkeep` files)
- Test scripts

**Excluded from repository (.gitignore):**
- Virtual environment (`venv/`)
- Python cache (`__pycache__/`)
- Database files (`*.db`)
- Generated visualizations
- Generated reports (`analysis.md`, PDFs)
- IDE files (`.vscode/`, `.idea/`)
- macOS files (`.DS_Store`)

### Committing Your Work

1. **Clean up generated files** (optional but recommended):
   ```bash
   python cleanup.py
   ```

2. **Check what will be committed**:
   ```bash
   git status
   ```

3. **Add your changes**:
   ```bash
   git add .
   ```

4. **Commit**:
   ```bash
   git commit -m "Your descriptive commit message"
   ```

5. **Push to GitHub**:
   ```bash
   git push origin main
   ```

### First Time Setup for GitHub

If you haven't set up the repository yet:

1. **Initialize git** (if not already done):
   ```bash
   git init
   ```

2. **Add all files**:
   ```bash
   git add .
   ```

3. **Create initial commit**:
   ```bash
   git commit -m "Initial commit: Bach Harmonization Expert System"
   ```

4. **Create repository on GitHub**, then:
   ```bash
   git remote add origin https://github.com/yourusername/your-repo-name.git
   git branch -M main
   git push -u origin main
   ```

## File Structure

```
Multimedia-Project/
├── src/                          # Source code (tracked)
│   ├── __init__.py
│   ├── input_processing.py
│   ├── feature_extraction.py
│   ├── rule_engine.py
│   ├── evaluation_viz.py
│   ├── database_interface.py
│   └── main.py
├── data/                         # Data files
│   ├── bach_original/           # Bach MIDI files (tracked)
│   ├── ai_harmonizations/       # AI MIDI files (tracked)
│   ├── melodies/                # Original melodies (tracked)
│   └── results/                 # Generated files (NOT tracked)
├── report/                      # Reports
│   └── analysis.md              # Generated report (NOT tracked)
├── config.py                    # Configuration (tracked)
├── requirements.txt             # Dependencies (tracked)
├── README.md                    # Documentation (tracked)
├── QUICKSTART.md               # Quick guide (tracked)
├── cleanup.sh                   # Cleanup script (tracked)
├── cleanup.py                   # Cleanup script (tracked)
├── test_music21.py             # Test script (tracked)
├── .gitignore                   # Git ignore rules (tracked)
└── venv/                        # Virtual environment (NOT tracked)
```

## Development Workflow

### Making Changes

1. Activate virtual environment:
   ```bash
   source venv/bin/activate  # macOS/Linux
   # or
   venv\Scripts\activate     # Windows
   ```

2. Make your code changes

3. Test your changes:
   ```bash
   python test_music21.py    # Test imports and basic functionality
   python src/main.py        # Run full analysis
   ```

4. Clean up before committing:
   ```bash
   python cleanup.py
   ```

5. Commit your changes:
   ```bash
   git add .
   git commit -m "Description of changes"
   git push
   ```

### Running Tests

**Basic installation test:**
```bash
python test_music21.py
```

**Full analysis:**
```bash
python src/main.py
```

**Quick cleanup and re-run:**
```bash
python cleanup.py --force && python src/main.py
```

## Troubleshooting

### "Permission denied" when running cleanup.sh

Make the script executable:
```bash
chmod +x cleanup.sh
chmod +x cleanup.py
```

### Git is tracking files it shouldn't

Remove cached files:
```bash
git rm -r --cached .
git add .
git commit -m "Fix .gitignore"
```

### Want to include generated results in Git

Edit `.gitignore` and comment out the lines for files you want to track:
```gitignore
# data/results/*.png    # Now PNG files will be tracked
```

## Best Practices

1. **Always clean before committing**: Run `python cleanup.py` to remove generated files
2. **Test before committing**: Make sure `python src/main.py` runs successfully
3. **Write descriptive commit messages**: Explain what changed and why
4. **Keep MIDI files in repo**: They're essential for others to run the analysis
5. **Don't commit the venv/**: Virtual environments should be recreated locally

## Questions?

See the main [README.md](README.md) for comprehensive documentation.
