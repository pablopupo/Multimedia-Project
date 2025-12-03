"""
Test script to verify music21 installation and basic functionality.

Run this script after installing dependencies to ensure everything is set up correctly.
"""

import sys


def test_imports():
    """Test that all required libraries can be imported."""
    print("Testing imports...")

    try:
        import music21
        print("  ✓ music21 imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import music21: {e}")
        return False

    try:
        import matplotlib
        print("  ✓ matplotlib imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import matplotlib: {e}")
        return False

    try:
        import numpy
        print("  ✓ numpy imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import numpy: {e}")
        return False

    try:
        import pandas
        print("  ✓ pandas imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import pandas: {e}")
        return False

    try:
        import seaborn
        print("  ✓ seaborn imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import seaborn: {e}")
        return False

    print()
    return True


def test_music21_basic():
    """Test basic music21 functionality."""
    print("Testing music21 basic functionality...")

    try:
        from music21 import note, stream, chord

        # Create a simple melody
        melody = stream.Stream()
        melody.append(note.Note('C4', quarterLength=1.0))
        melody.append(note.Note('E4', quarterLength=1.0))
        melody.append(note.Note('G4', quarterLength=1.0))
        melody.append(note.Note('C5', quarterLength=1.0))

        print(f"  ✓ Created melody with {len(melody.notes)} notes")

        # Create a chord
        c_chord = chord.Chord(['C4', 'E4', 'G4'])
        print(f"  ✓ Created chord: {c_chord.pitchedCommonName}")

        # Test pitch operations
        n = note.Note('C4')
        transposed = n.transpose(7)
        print(f"  ✓ Transposed C4 by 7 semitones: {transposed.nameWithOctave}")

        print()
        return True

    except Exception as e:
        print(f"  ✗ music21 test failed: {e}")
        print()
        return False


def test_project_modules():
    """Test that project modules can be imported."""
    print("Testing project modules...")

    try:
        sys.path.insert(0, 'src')

        from input_processing import Melody, Harmonization
        print("  ✓ input_processing module imported")

        from feature_extraction import FeatureExtractor
        print("  ✓ feature_extraction module imported")

        from rule_engine import RuleEngine
        print("  ✓ rule_engine module imported")

        from evaluation_viz import AudioVisualizer
        print("  ✓ evaluation_viz module imported")

        from database_interface import DatabaseInterface
        print("  ✓ database_interface module imported")

        print()
        return True

    except Exception as e:
        print(f"  ✗ Failed to import project modules: {e}")
        print()
        return False


def test_create_test_midi():
    """Create a simple test MIDI file."""
    print("Creating test MIDI file...")

    try:
        from music21 import stream, note, chord, meter, key
        import os

        # Create a simple 4-part chorale
        score = stream.Score()

        # Add key and time signatures
        ks = key.Key('C')
        ts = meter.TimeSignature('4/4')

        # Create parts
        soprano = stream.Part()
        soprano.insert(0, ks)
        soprano.insert(0, ts)
        soprano.append(note.Note('E5', quarterLength=4.0))

        alto = stream.Part()
        alto.insert(0, ks)
        alto.insert(0, ts)
        alto.append(note.Note('C5', quarterLength=4.0))

        tenor = stream.Part()
        tenor.insert(0, ks)
        tenor.insert(0, ts)
        tenor.append(note.Note('G4', quarterLength=4.0))

        bass = stream.Part()
        bass.insert(0, ks)
        bass.insert(0, ts)
        bass.append(note.Note('C4', quarterLength=4.0))

        # Add parts to score
        score.insert(0, soprano)
        score.insert(0, alto)
        score.insert(0, tenor)
        score.insert(0, bass)

        # Save to MIDI
        test_dir = 'data/test'
        os.makedirs(test_dir, exist_ok=True)
        test_file = os.path.join(test_dir, 'test_chorale.mid')

        score.write('midi', fp=test_file)

        print(f"  ✓ Created test MIDI file: {test_file}")
        print()

        # Try to load it back
        from input_processing import Harmonization

        harm = Harmonization(test_file)
        if harm.is_four_part():
            print(f"  ✓ Successfully loaded test harmonization: {harm}")
            print()
            return True
        else:
            print(f"  ✗ Loaded harmonization but not all four voices detected")
            print()
            return False

    except Exception as e:
        print(f"  ✗ Failed to create/load test MIDI: {e}")
        import traceback
        traceback.print_exc()
        print()
        return False


def main():
    """Run all tests."""
    print("=" * 70)
    print("BACH EXPERT SYSTEM - INSTALLATION TEST")
    print("=" * 70)
    print()

    all_passed = True

    # Test imports
    if not test_imports():
        all_passed = False
        print("⚠ Some imports failed. Please install missing dependencies:")
        print("  pip install -r requirements.txt")
        print()

    # Test music21 basics
    if not test_music21_basic():
        all_passed = False

    # Test project modules
    if not test_project_modules():
        all_passed = False

    # Test MIDI creation and loading
    if not test_create_test_midi():
        all_passed = False

    # Final summary
    print("=" * 70)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print()
        print("Your environment is ready! You can now run the expert system:")
        print("  python src/main.py")
    else:
        print("✗ SOME TESTS FAILED")
        print()
        print("Please fix the issues above before running the expert system.")

    print("=" * 70)


if __name__ == "__main__":
    main()
