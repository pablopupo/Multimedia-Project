"""
Module 2: Feature Extraction
Computes musical features such as pitch intervals, rhythm, and harmonic density.
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
from collections import Counter
from music21 import note, chord, interval, pitch

try:
    from .input_processing import Melody, Harmonization
except ImportError:
    from input_processing import Melody, Harmonization

import config


class FeatureExtractor:
    """
    Extracts musical features from melodies and harmonizations.

    Supports computing:
    - Pitch intervals
    - Rhythm patterns
    - Harmonic density
    - Voice leading statistics
    - Interval distributions
    """

    def __init__(self, harmonization: Harmonization):
        """
        Initialize FeatureExtractor.

        Args:
            harmonization: Harmonization object to analyze
        """
        self.harmonization = harmonization
        self.features: Dict = {}

    def extract_all_features(self) -> Dict:
        """
        Extract all available features.

        Returns:
            Dictionary containing all computed features
        """
        self.features = {
            'pitch_intervals': self.extract_pitch_intervals(),
            'rhythm_features': self.extract_rhythm_features(),
            'harmonic_density': self.calculate_harmonic_density(),
            'voice_leading': self.analyze_voice_leading(),
            'interval_distribution': self.compute_interval_distribution(),
            'voice_ranges': self.analyze_voice_ranges(),
            'melodic_contour': self.analyze_melodic_contour(),
            'dissonance_stats': self.compute_dissonance_stats(),
            'chord_progression': self.analyze_chord_progression()
        }
        return self.features

    def extract_pitch_intervals(self) -> Dict[str, List[int]]:
        """
        Extract pitch intervals for each voice.

        Returns:
            Dictionary mapping voice names to lists of intervals (semitones)
        """
        intervals = {}

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.harmonization.get_voice(voice_name)
            if voice:
                intervals[voice_name] = voice.get_interval_sequence()

        return intervals

    def extract_rhythm_features(self) -> Dict:
        """
        Extract rhythm-related features.

        Returns:
            Dictionary of rhythm features
        """
        rhythm_features = {
            'note_durations': {},
            'average_duration': {},
            'syncopation_count': 0,
            'total_duration': self.harmonization.soprano.duration if self.harmonization.soprano else 0
        }

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.harmonization.get_voice(voice_name)
            if voice:
                durations = [n.quarterLength for n in voice.notes if isinstance(n, note.Note)]
                rhythm_features['note_durations'][voice_name] = durations
                rhythm_features['average_duration'][voice_name] = np.mean(durations) if durations else 0

        return rhythm_features

    def calculate_harmonic_density(self) -> Dict:
        """
        Calculate harmonic density metrics.

        Returns:
            Dictionary containing harmonic density statistics
        """
        chords = self.harmonization.extract_chords()

        if not chords:
            return {
                'total_chords': 0,
                'chords_per_measure': 0,
                'unique_chord_types': 0,
                'average_notes_per_chord': 0
            }

        # Calculate time signature for measure calculation
        ts = self.harmonization.time_signature
        beats_per_measure = ts.numerator if ts else 4

        total_duration = self.harmonization.soprano.duration if self.harmonization.soprano else 1
        num_measures = total_duration / beats_per_measure

        # Count chord types
        chord_types = [c.pitchedCommonName for c in chords]
        unique_types = len(set(chord_types))

        # Average notes per chord
        avg_notes = np.mean([len(c.pitches) for c in chords])

        return {
            'total_chords': len(chords),
            'chords_per_measure': len(chords) / num_measures if num_measures > 0 else 0,
            'unique_chord_types': unique_types,
            'average_notes_per_chord': avg_notes,
            'chord_types': Counter(chord_types)
        }

    def analyze_voice_leading(self) -> Dict:
        """
        Analyze voice leading characteristics.

        Returns:
            Dictionary of voice leading statistics
        """
        if not self.harmonization.is_four_part():
            return {}

        voice_leading_stats = {
            'average_motion': {},
            'contrary_motion_count': 0,
            'parallel_motion_count': 0,
            'oblique_motion_count': 0,
            'similar_motion_count': 0,
            'total_motions': 0,
            'leap_counts': {},
            'stepwise_motion_percentage': {}
        }

        # Analyze motion between adjacent voices
        voice_pairs = [
            ('soprano', 'alto'),
            ('alto', 'tenor'),
            ('tenor', 'bass')
        ]

        for v1_name, v2_name in voice_pairs:
            v1 = self.harmonization.get_voice(v1_name)
            v2 = self.harmonization.get_voice(v2_name)

            if v1 and v2:
                v1_intervals = v1.get_interval_sequence()
                v2_intervals = v2.get_interval_sequence()

                min_len = min(len(v1_intervals), len(v2_intervals))

                for i in range(min_len):
                    int1, int2 = v1_intervals[i], v2_intervals[i]
                    voice_leading_stats['total_motions'] += 1

                    # Classify motion type
                    if int1 == 0 and int2 == 0:
                        voice_leading_stats['oblique_motion_count'] += 1
                    elif int1 == 0 or int2 == 0:
                        voice_leading_stats['oblique_motion_count'] += 1
                    elif (int1 > 0 and int2 < 0) or (int1 < 0 and int2 > 0):
                        voice_leading_stats['contrary_motion_count'] += 1
                    elif abs(int1) == abs(int2) and int1 * int2 > 0:
                        voice_leading_stats['parallel_motion_count'] += 1
                    else:
                        voice_leading_stats['similar_motion_count'] += 1

        # Analyze individual voice characteristics
        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.harmonization.get_voice(voice_name)
            if voice:
                intervals = voice.get_interval_sequence()
                if intervals:
                    # Average absolute motion
                    voice_leading_stats['average_motion'][voice_name] = np.mean([abs(i) for i in intervals])

                    # Count leaps (intervals > 2 semitones)
                    leaps = sum(1 for i in intervals if abs(i) > 2)
                    voice_leading_stats['leap_counts'][voice_name] = leaps

                    # Stepwise motion percentage
                    stepwise = sum(1 for i in intervals if abs(i) <= 2)
                    voice_leading_stats['stepwise_motion_percentage'][voice_name] = \
                        (stepwise / len(intervals) * 100) if intervals else 0

        return voice_leading_stats

    def compute_interval_distribution(self) -> Dict:
        """
        Compute distribution of melodic intervals.

        Returns:
            Dictionary of interval distributions for each voice
        """
        distributions = {}

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.harmonization.get_voice(voice_name)
            if voice:
                intervals = voice.get_interval_sequence()
                distributions[voice_name] = Counter(intervals)

        return distributions

    def analyze_voice_ranges(self) -> Dict:
        """
        Analyze pitch ranges for each voice.

        Returns:
            Dictionary containing range analysis
        """
        range_analysis = {}

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.harmonization.get_voice(voice_name)
            if voice:
                pitches = voice.get_pitch_sequence()
                if pitches:
                    range_analysis[voice_name] = {
                        'min': min(pitches),
                        'max': max(pitches),
                        'range': max(pitches) - min(pitches),
                        'average': np.mean(pitches),
                        'in_standard_range': self._check_voice_range(voice_name, pitches)
                    }

        return range_analysis

    def _check_voice_range(self, voice_name: str, pitches: List[int]) -> bool:
        """Check if voice stays within standard range."""
        if voice_name not in config.VOICE_RANGES:
            return True

        voice_range = config.VOICE_RANGES[voice_name]
        return all(voice_range['min'] <= p <= voice_range['max'] for p in pitches)

    def analyze_melodic_contour(self) -> Dict:
        """
        Analyze melodic contour characteristics.

        Returns:
            Dictionary of contour features
        """
        contour_features = {}

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.harmonization.get_voice(voice_name)
            if voice:
                intervals = voice.get_interval_sequence()
                if intervals:
                    # Direction changes (peaks and valleys)
                    direction_changes = 0
                    for i in range(len(intervals) - 1):
                        if (intervals[i] > 0 and intervals[i+1] < 0) or \
                           (intervals[i] < 0 and intervals[i+1] > 0):
                            direction_changes += 1

                    # Overall contour direction
                    ascending = sum(1 for i in intervals if i > 0)
                    descending = sum(1 for i in intervals if i < 0)

                    contour_features[voice_name] = {
                        'direction_changes': direction_changes,
                        'ascending_intervals': ascending,
                        'descending_intervals': descending,
                        'contour_variety': direction_changes / len(intervals) if intervals else 0
                    }

        return contour_features

    def compute_dissonance_stats(self) -> Dict:
        """
        Compute dissonance treatment statistics.

        Returns:
            Dictionary of dissonance statistics
        """
        chords = self.harmonization.extract_chords()
        if not chords:
            return {}

        dissonance_stats = {
            'dissonant_chords': 0,
            'consonant_chords': 0,
            'dissonance_ratio': 0.0
        }

        for c in chords:
            if self._is_dissonant_chord(c):
                dissonance_stats['dissonant_chords'] += 1
            else:
                dissonance_stats['consonant_chords'] += 1

        total = len(chords)
        dissonance_stats['dissonance_ratio'] = dissonance_stats['dissonant_chords'] / total if total > 0 else 0

        return dissonance_stats

    def _is_dissonant_chord(self, c: chord.Chord) -> bool:
        """
        Check if a chord contains dissonant intervals.

        Args:
            c: Chord to check

        Returns:
            True if chord is dissonant
        """
        # Simple check: look for seconds, sevenths, augmented/diminished intervals
        intervals = []
        pitches = sorted([p.midi for p in c.pitches])

        for i in range(len(pitches) - 1):
            for j in range(i + 1, len(pitches)):
                interval_size = (pitches[j] - pitches[i]) % 12
                intervals.append(interval_size)

        # Dissonant intervals: minor 2nd (1), major 2nd (2), tritone (6), minor 7th (10), major 7th (11)
        dissonant_intervals = {1, 2, 6, 10, 11}

        return any(i in dissonant_intervals for i in intervals)

    def analyze_chord_progression(self) -> Dict:
        """
        Analyze chord progression patterns.

        Returns:
            Dictionary of chord progression features
        """
        chords = self.harmonization.extract_chords()
        if not chords:
            return {}

        progression_features = {
            'chord_sequence': [],
            'root_motion': [],
            'common_progressions': []
        }

        # Extract chord roots and qualities
        for c in chords:
            root = c.root()
            quality = c.quality
            progression_features['chord_sequence'].append(f"{root.name}{quality}")

        # Analyze root motion
        for i in range(len(chords) - 1):
            root1 = chords[i].root().midi
            root2 = chords[i+1].root().midi
            motion = (root2 - root1) % 12
            progression_features['root_motion'].append(motion)

        return progression_features

    def get_features(self) -> Dict:
        """Return the extracted features."""
        if not self.features:
            self.extract_all_features()
        return self.features

    def compare_features(self, other: 'FeatureExtractor') -> Dict:
        """
        Compare features with another FeatureExtractor.

        Args:
            other: Another FeatureExtractor to compare with

        Returns:
            Dictionary of comparison metrics
        """
        if not self.features:
            self.extract_all_features()
        if not other.features:
            other.extract_all_features()

        comparison = {
            'harmonic_density_diff': abs(
                self.features['harmonic_density']['chords_per_measure'] -
                other.features['harmonic_density']['chords_per_measure']
            ),
            'voice_leading_similarity': self._compare_voice_leading(
                self.features['voice_leading'],
                other.features['voice_leading']
            ),
            'interval_distribution_similarity': self._compare_interval_distributions(
                self.features['interval_distribution'],
                other.features['interval_distribution']
            )
        }

        return comparison

    def _compare_voice_leading(self, vl1: Dict, vl2: Dict) -> float:
        """Compare voice leading characteristics (0-1 similarity score)."""
        if not vl1 or not vl2:
            return 0.0

        # Compare motion type distributions
        total1 = vl1.get('total_motions', 1)
        total2 = vl2.get('total_motions', 1)

        contrary1 = vl1.get('contrary_motion_count', 0) / total1
        contrary2 = vl2.get('contrary_motion_count', 0) / total2

        parallel1 = vl1.get('parallel_motion_count', 0) / total1
        parallel2 = vl2.get('parallel_motion_count', 0) / total2

        # Calculate similarity (inverse of difference)
        diff = abs(contrary1 - contrary2) + abs(parallel1 - parallel2)
        similarity = max(0, 1 - diff)

        return similarity

    def _compare_interval_distributions(self, dist1: Dict, dist2: Dict) -> float:
        """Compare interval distributions (0-1 similarity score)."""
        if not dist1 or not dist2:
            return 0.0

        # Compare soprano distributions (most important voice)
        sop1 = dist1.get('soprano', Counter())
        sop2 = dist2.get('soprano', Counter())

        # Get all intervals
        all_intervals = set(sop1.keys()) | set(sop2.keys())

        if not all_intervals:
            return 0.0

        # Calculate total occurrences for normalization
        total1 = sum(sop1.values())
        total2 = sum(sop2.values())

        if total1 == 0 or total2 == 0:
            return 0.0

        # Compare normalized distributions
        diff = 0
        for interval in all_intervals:
            freq1 = sop1.get(interval, 0) / total1
            freq2 = sop2.get(interval, 0) / total2
            diff += abs(freq1 - freq2)

        # Convert to similarity score
        similarity = max(0, 1 - diff / 2)

        return similarity
