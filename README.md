# Bach Harmonization Expert System

A multimedia-based expert system designed to evaluate and compare AI-generated Bach-style harmonizations with authentic compositions by Johann Sebastian Bach.

## Project Overview

This system analyzes harmonizations from **Google's Bach Doodle** (using the Coconet model) and compares them with authentic Bach chorales. The goal is to demonstrate that while AI can generate stylistically plausible harmonizations, Bach's human compositions exhibit superior:

- Long-range structural planning
- Contrapuntal sophistication
- Expressive depth and nuance
- Musical creativity and emotion

## System Architecture

The expert system consists of **5 interconnected Python modules** using Object-Oriented Programming principles:

### Module 1: Input Processing (`input_processing.py`)
- **Classes**: `Melody`, `Harmonization`
- **Function**: Handles MIDI file parsing and four-part (SATB) voice extraction using music21
- **Key Methods**: `load_from_midi()`, `get_voice()`, `extract_chords()`

### Module 2: Feature Extraction (`feature_extraction.py`)
- **Class**: `FeatureExtractor`
- **Function**: Computes musical features including:
  - Pitch intervals and melodic contours
  - Rhythm patterns and note durations
  - Harmonic density and chord progressions
  - Voice leading statistics
  - Interval distributions
- **Key Methods**: `extract_all_features()`, `compare_features()`

### Module 3: Rule-Based Engine (`rule_engine.py`)
- **Classes**: `ExpertRule` (base class), specific rule implementations
- **Function**: Implements Bach chorale rules and detects violations:
  - No parallel perfect fifths or octaves
  - Proper voice leading (stepwise motion preferred)
  - Voice range restrictions
  - No voice crossing
  - Proper doubling conventions
  - Cadence validation
  - Dissonance treatment
- **Key Methods**: `evaluate()`, `get_violations()`

### Module 4: Evaluation & Visualization (`evaluation_viz.py`)
- **Class**: `AudioVisualizer`
- **Function**: Generates multimedia outputs:
  - Score renderings
  - Pitch contour plots
  - Harmonic analysis charts
  - Comparison dashboards
  - Summary visualizations
- **Key Methods**: `render_score()`, `create_comparison_chart()`, `render_multimedia()`

### Module 5: Database Interface (`database_interface.py`)
- **Class**: `DatabaseInterface`
- **Function**: SQLite database for persistent storage:
  - Rule definitions and configurations
  - Evaluation results and violations
  - Feature extraction data
  - Comparison metrics
- **Key Methods**: `save_harmonization()`, `export_to_json()`, `get_summary_stats()`

### Main Orchestrator (`main.py`)
- **Class**: `BachExpertSystem`
- **Function**: Coordinates all modules to run the complete analysis pipeline
- **Pipeline**:
  1. Discover Bach/AI harmonization pairs
  2. Load and parse MIDI files
  3. Extract features from both
  4. Apply rule engine evaluation
  5. Generate visualizations
  6. Store results in database
  7. Generate comprehensive markdown report

## Project Structure

```
Multimedia-Project/
├── src/
│   ├── __init__.py
│   ├── input_processing.py      # Module 1: MIDI parsing
│   ├── feature_extraction.py    # Module 2: Feature computation
│   ├── rule_engine.py           # Module 3: Expert rules
│   ├── evaluation_viz.py        # Module 4: Visualizations
│   ├── database_interface.py    # Module 5: Data storage
│   └── main.py                  # Main orchestrator
├── data/
│   ├── bach_original/           # Original Bach MIDI files
│   ├── ai_harmonizations/       # Bach Doodle generated chorales
│   ├── melodies/                # Original melodies used
│   ├── results/                 # Generated visualizations
│   └── bach_expert_system.db    # SQLite database
├── report/
│   └── analysis.md              # Generated analysis report
├── config.py                    # System configuration
├── requirements.txt             # Python dependencies
├── test_music21.py             # Installation test script
└── README.md                    # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory**:
   ```bash
   cd /path/to/Multimedia-Project
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # OR
   venv\Scripts\activate     # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Test the installation**:
   ```bash
   python test_music21.py
   ```

   This will verify that all libraries are installed correctly and create a test MIDI file.

## Data Preparation

### Required MIDI Files

Place your MIDI files in the appropriate directories:

1. **Bach Original Chorales**: Place in `data/bach_original/`
   - Files should be in MIDI format (`.mid` or `.midi`)
   - Should contain four-part (SATB) harmonizations
   - Name them descriptively (e.g., `bach_chorale_1.mid`)

2. **AI-Generated Harmonizations**: Place in `data/ai_harmonizations/`
   - Export harmonizations from Google's Bach Doodle as MIDI
   - Should correspond to the Bach originals in order
   - Name them to match (e.g., `ai_chorale_1.mid`)

3. **Original Melodies** (optional): Place in `data/melodies/`
   - The melodies you fed into the Bach Doodle
   - Useful for reference

### File Naming Convention

The system pairs files by alphabetical order, so ensure your files are named consistently:

```
data/bach_original/
  ├── bach_01.mid
  ├── bach_02.mid
  ├── bach_03.mid
  └── bach_04.mid

data/ai_harmonizations/
  ├── ai_01.mid
  ├── ai_02.mid
  ├── ai_03.mid
  └── ai_04.mid
```

## Usage

### Running the Complete Analysis

Once your MIDI files are in place, run the main script:

```bash
python src/main.py
```

### What Happens During Execution

The system will:

1. **Discover Pairs**: Automatically find and pair Bach/AI harmonizations
2. **Load & Parse**: Extract four-part voices from each MIDI file
3. **Extract Features**: Compute musical features for both versions
4. **Evaluate Rules**: Apply all Bach chorale rules and detect violations
5. **Generate Visualizations**: Create comparison charts and plots
6. **Store Results**: Save all data to SQLite database
7. **Generate Report**: Create comprehensive markdown report

### Expected Output

After running, you'll find:

- **Database**: `data/bach_expert_system.db` - Complete analysis data
- **Visualizations**: `data/results/` - PNG images of all charts and comparisons
- **Report**: `report/analysis.md` - Comprehensive markdown report
- **JSON Export**: `data/results/database_export.json` - All results in JSON format

### Viewing Results

1. **Read the Report**:
   ```bash
   open report/analysis.md  # macOS
   # or view with any markdown viewer
   ```

2. **View Visualizations**: Browse `data/results/` folder for all generated charts

3. **Query Database**: Use any SQLite browser or Python to query the database

## Configuration

Edit `config.py` to customize:

- Voice ranges (MIDI note numbers)
- Rule severity weights
- Feature extraction parameters
- Visualization settings
- Number of pairs to analyze

## Bach Chorale Rules Implemented

The system evaluates the following rules:

1. **No Parallel Fifths** (critical) - Parallel perfect fifths forbidden
2. **No Parallel Octaves** (critical) - Parallel octaves forbidden
3. **Voice Leading Smoothness** (major) - Prefer stepwise motion, limit leaps
4. **Voice Range** (major) - Each voice stays within standard range
5. **No Voice Crossing** (major) - Voices should not cross
6. **Proper Doubling** (minor) - Prefer root doubling, avoid leading tone
7. **No Direct Fifths/Octaves** (minor) - Avoid hidden fifths/octaves
8. **Melodic Intervals** (major) - Avoid augmented/diminished intervals
9. **Dissonance Treatment** (major) - Proper preparation and resolution
10. **Cadence Formation** (minor) - Proper cadence voice leading

## Evaluation Metrics

### Quantitative Metrics
- Total rule violations
- Weighted violation score (by severity)
- Voice leading smoothness (average interval size)
- Harmonic density (chords per measure)
- Harmonic complexity (unique chord types)
- Interval distribution statistics

### Qualitative Analysis
- Contrapuntal sophistication
- Long-range structural planning
- Expressive depth and variety
- Melodic interest and invention

## Sample Analysis Workflow

```python
# Example: Analyzing a single pair programmatically

from src.input_processing import Harmonization
from src.feature_extraction import FeatureExtractor
from src.rule_engine import RuleEngine
from src.evaluation_viz import AudioVisualizer

# Load harmonizations
bach = Harmonization("data/bach_original/bach_01.mid")
ai = Harmonization("data/ai_harmonizations/ai_01.mid")

# Extract features
bach_features = FeatureExtractor(bach)
bach_features.extract_all_features()

ai_features = FeatureExtractor(ai)
ai_features.extract_all_features()

# Evaluate rules
engine = RuleEngine()
bach_violations = engine.evaluate_all(bach)
ai_violations = engine.evaluate_all(ai)

# Generate comparison visualization
viz = AudioVisualizer()
viz.create_comparison_chart(
    bach, ai,
    bach_features, ai_features,
    bach_violations, ai_violations,
    "my_comparison.png"
)

print(f"Bach violations: {engine.get_total_violations(bach_violations)}")
print(f"AI violations: {engine.get_total_violations(ai_violations)}")
```

## Troubleshooting

### music21 Configuration

If you encounter issues with music21:

```bash
# Configure music21 environment
python -c "from music21 import configure; configure.run()"
```

### MIDI File Issues

- Ensure MIDI files are valid and not corrupted
- Check that files contain actual note data (not just metadata)
- Verify four-part structure for best results

### Import Errors

If you get import errors when running `src/main.py`:

```bash
# Make sure you're in the project root directory
cd /path/to/Multimedia-Project

# Run with module syntax
python -m src.main
```

## Converting Report to PDF

To convert the markdown report to PDF:

### Using pandoc (recommended):
```bash
pandoc report/analysis.md -o report/analysis.pdf
```

### Using weasyprint:
```bash
python -c "from markdown import markdown; from weasyprint import HTML; \
           with open('report/analysis.md') as f: \
               html = markdown(f.read()); \
           HTML(string=html).write_pdf('report/analysis.pdf')"
```

## Key Findings (Expected)

Based on the analysis, you should observe:

1. **AI Strengths**:
   - Follows basic voice leading rules reasonably well
   - Generates harmonically plausible progressions
   - Maintains proper voice ranges

2. **Bach's Superior Qualities**:
   - Fewer rule violations overall
   - Greater harmonic variety and complexity
   - Smoother, more elegant voice leading
   - Evidence of long-range planning
   - Superior contrapuntal invention

3. **Conclusion**: While AI achieves impressive surface-level mimicry, human creativity, emotion, and deep musical understanding remain irreplaceable in composition.

## Technical Requirements

- Python 3.8+
- music21 9.1.0
- matplotlib 3.7.2
- seaborn 0.12.2
- numpy 1.24.3
- pandas 2.0.3
- SQLite 3 (built into Python)

## Credits

**System Design**: Multimedia Expert System Project
**Bach Chorale Dataset**: Johann Sebastian Bach
**AI Model**: Google's Bach Doodle (Coconet)
**Libraries**: music21, matplotlib, SQLite

## License

This is an academic project for educational purposes.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the test script output: `python test_music21.py`
3. Ensure all MIDI files are properly formatted

---

**Note**: This system is designed for academic analysis and educational purposes to understand the differences between human and AI musical composition.
