"""
Configuration file for the Bach Harmonization Expert System
"""

import os

# Project paths
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
REPORT_DIR = os.path.join(PROJECT_ROOT, "report")

# Data subdirectories
BACH_ORIGINAL_DIR = os.path.join(DATA_DIR, "bach_original")
AI_HARMONIZATIONS_DIR = os.path.join(DATA_DIR, "ai_harmonizations")
MELODIES_DIR = os.path.join(DATA_DIR, "melodies")
RESULTS_DIR = os.path.join(DATA_DIR, "results")

# Database configuration
DATABASE_PATH = os.path.join(DATA_DIR, "bach_expert_system.db")

# Voice range definitions (MIDI note numbers)
VOICE_RANGES = {
    'soprano': {'min': 60, 'max': 79},    # C4 to G5
    'alto': {'min': 55, 'max': 72},       # G3 to C5
    'tenor': {'min': 48, 'max': 67},      # C3 to G4
    'bass': {'min': 40, 'max': 60}        # E2 to C4
}

# Rule severity weights
RULE_SEVERITY = {
    'critical': 1.0,    # Absolutely forbidden in Bach chorales
    'major': 0.7,       # Strong preference to avoid
    'minor': 0.4,       # Stylistic preference
    'suggestion': 0.1   # Nice to have
}

# Feature extraction parameters
FEATURE_PARAMS = {
    'min_note_duration': 0.25,  # Minimum duration to consider (quarter note)
    'harmonic_window': 1.0,     # Window for harmonic analysis (measures)
    'max_leap_interval': 8,     # Maximum acceptable melodic leap (semitones)
}

# Visualization settings
VIZ_CONFIG = {
    'figure_width': 12,
    'figure_height': 8,
    'dpi': 150,
    'color_bach': '#1f77b4',      # Blue for Bach
    'color_ai': '#ff7f0e',         # Orange for AI
    'font_size': 10,
    'save_format': 'png'
}

# Analysis configuration
ANALYSIS_CONFIG = {
    'num_pairs': 4,  # Number of Bach/AI harmonization pairs to analyze
    'include_melody_analysis': True,
    'generate_audio': False,  # Set to True to generate audio files
    'verbose_output': True
}

# Rule engine configuration
RULES_TO_APPLY = [
    'ParallelFifthsRule',
    'ParallelOctavesRule',
    'VoiceLeadingRule',
    'VoiceRangeRule',
    'DoublingRule',
    'CadenceRule',
    'DissonanceTreatmentRule',
    'VoiceCrossingRule',
    'DirectFifthsRule',
    'MelodicIntervalsRule'
]

# Report generation settings
REPORT_CONFIG = {
    'title': 'Bach Harmonization Expert System Analysis',
    'subtitle': 'Comparing AI-Generated and Authentic Bach Chorales',
    'author': 'Multimedia Expert System',
    'include_visualizations': True,
    'output_format': 'pdf'
}

# Shared method configurations
SIMILARITY_WEIGHTS = {
    'pitch_intervals': 0.25,
    'harmonic_progression': 0.25,
    'voice_leading': 0.20,
    'rhythm_patterns': 0.15,
    'cadence_similarity': 0.15
}

# Comparison metrics
COMPARISON_METRICS = [
    'rule_violations',
    'voice_leading_smoothness',
    'harmonic_complexity',
    'melodic_interest',
    'structural_coherence'
]
