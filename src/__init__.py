"""
Bach Harmonization Expert System
A multimedia-based system for evaluating and comparing AI-generated Bach-style
harmonizations with authentic Bach compositions.
"""

__version__ = "1.0.0"
__author__ = "Multimedia Expert System"

# Try relative imports first (when used as package), fall back to absolute imports
try:
    from .input_processing import Melody, Harmonization
    from .feature_extraction import FeatureExtractor
    from .rule_engine import ExpertRule
    from .evaluation_viz import AudioVisualizer
    from .database_interface import DatabaseInterface
except ImportError:
    # Fallback for when src is in sys.path
    try:
        from input_processing import Melody, Harmonization
        from feature_extraction import FeatureExtractor
        from rule_engine import ExpertRule
        from evaluation_viz import AudioVisualizer
        from database_interface import DatabaseInterface
    except ImportError:
        pass  # Will be imported individually

__all__ = [
    'Melody',
    'Harmonization',
    'FeatureExtractor',
    'ExpertRule',
    'AudioVisualizer',
    'DatabaseInterface'
]
