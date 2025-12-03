# Git Setup Guide

## ✅ Cleanup Scripts Created

Two cleanup scripts are now available to remove generated analysis data:

### Option 1: Shell Script (macOS/Linux)
```bash
./cleanup.sh
```

### Option 2: Python Script (Cross-platform)
```bash
python3 cleanup.py              # Interactive (asks for confirmation)
python3 cleanup.py --force      # Non-interactive (no confirmation)
```

Both scripts will delete:
- Database (`data/bach_expert_system.db`)
- Visualizations (`data/results/*.png`, `*.json`)
- Generated report (`report/analysis.md`)
- Test files (`data/test/`)
- PDF reports (`report/*.pdf`)

## ✅ .gitignore Configured

The `.gitignore` file has been properly configured to:

### What Git WILL Track (Included in repo):
✓ All source code (`src/*.py`)
✓ Configuration files (`config.py`, `requirements.txt`)
✓ Documentation (`*.md` files)
✓ **MIDI files** (both Bach originals and AI harmonizations)
✓ Cleanup scripts
✓ Test scripts
✓ Directory structure (via `.gitkeep` files)

### What Git WON'T Track (Excluded from repo):
✗ Virtual environment (`venv/`)
✗ Python cache (`__pycache__/`, `*.pyc`)
✗ **Generated database** (`*.db`)
✗ **Generated visualizations** (`data/results/*.png`, `*.json`)
✗ **Generated reports** (`report/analysis.md`, `*.pdf`)
✗ Test output (`data/test/`)
✗ IDE files (`.vscode/`, `.idea/`)
✗ macOS files (`.DS_Store`)
✗ Temporary files (`*.tmp`, `*.bak`)

## 🚀 Quick Push to GitHub

### First Time Setup

1. **Clean up generated files** (optional):
   ```bash
   python3 cleanup.py --force
   ```

2. **Check what will be committed**:
   ```bash
   git status
   ```

3. **Add all files**:
   ```bash
   git add .
   ```

4. **Commit**:
   ```bash
   git commit -m "Initial commit: Bach Harmonization Expert System"
   ```

5. **Create a new repository on GitHub**, then:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

### Subsequent Commits

1. **Make your changes**

2. **Clean up if needed**:
   ```bash
   python3 cleanup.py
   ```

3. **Commit and push**:
   ```bash
   git add .
   git commit -m "Your descriptive message"
   git push
   ```

## 📊 What's in Your Repository

After pushing to GitHub, your repository will contain:

```
Multimedia-Project/
├── .gitignore              ✓ Tracked
├── README.md               ✓ Tracked
├── QUICKSTART.md           ✓ Tracked
├── CONTRIBUTING.md         ✓ Tracked
├── GIT_SETUP.md           ✓ Tracked
├── cleanup.sh              ✓ Tracked
├── cleanup.py              ✓ Tracked
├── config.py               ✓ Tracked
├── requirements.txt        ✓ Tracked
├── test_music21.py         ✓ Tracked
│
├── src/                    ✓ Tracked (all .py files)
│   ├── __init__.py
│   ├── input_processing.py
│   ├── feature_extraction.py
│   ├── rule_engine.py
│   ├── evaluation_viz.py
│   ├── database_interface.py
│   └── main.py
│
├── data/
│   ├── bach_original/      ✓ Tracked (all .mid files)
│   │   ├── BWV259_No1.mid
│   │   ├── BWV405_No1.mid
│   │   ├── BWV406_No1.mid
│   │   └── BWV410_No1.mid
│   │
│   ├── ai_harmonizations/  ✓ Tracked (all .mid files)
│   │   ├── BWV259_Doodle_No1.mid
│   │   ├── BWV405_Doodle_No1.mid
│   │   ├── BWV406_Doodle_No1.mid
│   │   └── BWV410_Doodle_No1.mid
│   │
│   ├── melodies/           ✓ Tracked (empty directory)
│   ├── results/            ✓ Tracked (empty directory)
│   └── bach_expert_system.db  ✗ NOT tracked (generated)
│
├── report/                 ✓ Tracked (empty directory)
│   └── analysis.md         ✗ NOT tracked (generated)
│
└── venv/                   ✗ NOT tracked (virtual environment)
```

## ⚠️ Important Notes

1. **MIDI Files ARE Included**: Your Bach and AI harmonization MIDI files will be pushed to GitHub. They're essential for others to run the analysis.

2. **Generated Files NOT Included**: Database, visualizations, and reports are excluded. Others will generate these by running `python src/main.py`.

3. **Virtual Environment NOT Included**: Others will create their own venv and install dependencies from `requirements.txt`.

4. **Clean Before Committing**: Always run `python3 cleanup.py` before committing to keep the repo clean.

## 🧪 Test Your Setup

Before pushing to GitHub:

1. **Verify .gitignore works**:
   ```bash
   git status
   ```
   You should NOT see:
   - `venv/`
   - `data/bach_expert_system.db`
   - `data/results/*.png`
   - `report/analysis.md`

2. **Verify MIDI files are tracked**:
   ```bash
   git status
   ```
   You SHOULD see:
   - `data/bach_original/*.mid`
   - `data/ai_harmonizations/*.mid`

3. **Test cleanup script**:
   ```bash
   python3 cleanup.py --force
   ```
   Should remove generated files without errors.

## 📝 Recommended Workflow

1. **Daily work**: Make changes, test with `python src/main.py`
2. **Before committing**: Run `python3 cleanup.py`
3. **Commit**: `git add . && git commit -m "message"`
4. **Push**: `git push`
5. **After push**: Can run analysis again if needed

## 🎓 For Your Teammates

After they clone your repository:

1. **Clone**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd YOUR_REPO_NAME
   ```

2. **Setup environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # macOS/Linux
   pip install -r requirements.txt
   ```

3. **Test**:
   ```bash
   python test_music21.py
   ```

4. **Run analysis**:
   ```bash
   python src/main.py
   ```

All MIDI files and source code are already there!

---

**Your repository is now ready to push to GitHub! 🚀**
