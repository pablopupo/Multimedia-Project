# Quick Start Guide

## Installation (5 minutes)

1. **Create a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # macOS/Linux
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Test installation**:
   ```bash
   python test_music21.py
   ```

   You should see all tests pass with ✓ marks.

## Running the Analysis

Your MIDI files are already in place! Simply run:

```bash
python src/main.py
```

## What Will Happen

The system will:
1. Analyze 4 Bach/AI harmonization pairs
2. Generate visualizations in `data/results/`
3. Create a comprehensive report in `report/analysis.md`
4. Store everything in a database at `data/bach_expert_system.db`

Expected runtime: 2-5 minutes

## Viewing Results

1. **Read the report**:
   ```bash
   open report/analysis.md
   ```

2. **View visualizations**:
   ```bash
   open data/results/
   ```

3. **Convert report to PDF** (optional):
   ```bash
   pandoc report/analysis.md -o report/analysis.pdf
   ```

## Your MIDI Files

I found these files ready to analyze:

**Bach Originals**:
- BWV410_No1.mid
- BWV259_No1.mid
- BWV405_No1.mid
- BWV406_No1.mid

**AI Harmonizations**:
- BWV406_Doodle_No1.mid
- BWV259_Doodle_No1.mid
- BWV410_Doodle_No1.mid
- BWV405_Doodle_No1.mid

## Troubleshooting

If you encounter any issues:

1. **Import errors**: Make sure you activated the virtual environment
2. **music21 issues**: Run `python -c "from music21 import configure; configure.run()"`
3. **MIDI problems**: Ensure files are valid MIDI format

For detailed help, see README.md

## Next Steps

After the analysis completes:

1. Review `report/analysis.md` for comprehensive findings
2. Examine visualizations in `data/results/`
3. Query the database for custom analysis
4. Use the results for your presentation/report

That's it! You're ready to run your Bach harmonization analysis.
