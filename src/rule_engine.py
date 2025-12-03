"""
Module 3: Rule-Based Engine
Implements inference logic using predefined harmony and style rules.
"""

from typing import List, Dict, Tuple, Optional
from abc import ABC, abstractmethod
from music21 import note, interval

try:
    from .input_processing import Harmonization, Melody
except ImportError:
    from input_processing import Harmonization, Melody

import config


class RuleViolation:
    """Represents a single rule violation."""

    def __init__(self, rule_name: str, measure: int, voices: List[str],
                 description: str, severity: str):
        """
        Initialize a rule violation.

        Args:
            rule_name: Name of the violated rule
            measure: Measure number where violation occurs
            voices: List of involved voice names
            description: Human-readable description
            severity: 'critical', 'major', 'minor', or 'suggestion'
        """
        self.rule_name = rule_name
        self.measure = measure
        self.voices = voices
        self.description = description
        self.severity = severity

    def __repr__(self):
        return f"RuleViolation({self.rule_name}, measure={self.measure}, severity={self.severity})"


class ExpertRule(ABC):
    """
    Base class for expert rules in Bach chorale style.

    Attributes:
        rule_name: Name of the rule
        rule_type: Type/category of rule
        severity: Severity level
        description: Description of the rule
    """

    def __init__(self, rule_name: str, rule_type: str, severity: str, description: str):
        """Initialize ExpertRule."""
        self.rule_name = rule_name
        self.rule_type = rule_type
        self.severity = severity
        self.description = description
        self.violations: List[RuleViolation] = []

    @abstractmethod
    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """
        Evaluate the rule on a harmonization.

        Args:
            harmonization: Harmonization to evaluate

        Returns:
            List of RuleViolation objects
        """
        pass

    def get_violations(self) -> List[RuleViolation]:
        """Return the list of violations found."""
        return self.violations

    def get_violation_count(self) -> int:
        """Return the number of violations."""
        return len(self.violations)

    def __repr__(self):
        return f"{self.__class__.__name__}(severity={self.severity})"


class ParallelFifthsRule(ExpertRule):
    """Rule: No parallel perfect fifths between any two voices."""

    def __init__(self):
        super().__init__(
            rule_name="No Parallel Fifths",
            rule_type="voice_leading",
            severity="critical",
            description="Parallel perfect fifths are forbidden in Bach chorale style"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Detect parallel perfect fifths."""
        self.violations = []

        if not harmonization.is_four_part():
            return self.violations

        voice_pairs = [
            ('soprano', 'alto'),
            ('soprano', 'tenor'),
            ('soprano', 'bass'),
            ('alto', 'tenor'),
            ('alto', 'bass'),
            ('tenor', 'bass')
        ]

        for v1_name, v2_name in voice_pairs:
            v1 = harmonization.get_voice(v1_name)
            v2 = harmonization.get_voice(v2_name)

            if v1 and v2:
                v1_pitches = v1.get_pitch_sequence()
                v2_pitches = v2.get_pitch_sequence()

                min_len = min(len(v1_pitches), len(v2_pitches))

                for i in range(min_len - 1):
                    # Calculate intervals
                    interval1 = abs(v1_pitches[i] - v2_pitches[i]) % 12
                    interval2 = abs(v1_pitches[i+1] - v2_pitches[i+1]) % 12

                    # Check for parallel perfect fifths (7 semitones)
                    if interval1 == 7 and interval2 == 7:
                        # Check if voices move in the same direction
                        v1_motion = v1_pitches[i+1] - v1_pitches[i]
                        v2_motion = v2_pitches[i+1] - v2_pitches[i]

                        if (v1_motion > 0 and v2_motion > 0) or (v1_motion < 0 and v2_motion < 0):
                            violation = RuleViolation(
                                rule_name=self.rule_name,
                                measure=i + 1,
                                voices=[v1_name, v2_name],
                                description=f"Parallel perfect fifths between {v1_name} and {v2_name}",
                                severity=self.severity
                            )
                            self.violations.append(violation)

        return self.violations


class ParallelOctavesRule(ExpertRule):
    """Rule: No parallel octaves between any two voices."""

    def __init__(self):
        super().__init__(
            rule_name="No Parallel Octaves",
            rule_type="voice_leading",
            severity="critical",
            description="Parallel octaves are forbidden in Bach chorale style"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Detect parallel octaves."""
        self.violations = []

        if not harmonization.is_four_part():
            return self.violations

        voice_pairs = [
            ('soprano', 'alto'),
            ('soprano', 'tenor'),
            ('soprano', 'bass'),
            ('alto', 'tenor'),
            ('alto', 'bass'),
            ('tenor', 'bass')
        ]

        for v1_name, v2_name in voice_pairs:
            v1 = harmonization.get_voice(v1_name)
            v2 = harmonization.get_voice(v2_name)

            if v1 and v2:
                v1_pitches = v1.get_pitch_sequence()
                v2_pitches = v2.get_pitch_sequence()

                min_len = min(len(v1_pitches), len(v2_pitches))

                for i in range(min_len - 1):
                    # Calculate intervals
                    interval1 = abs(v1_pitches[i] - v2_pitches[i]) % 12
                    interval2 = abs(v1_pitches[i+1] - v2_pitches[i+1]) % 12

                    # Check for parallel octaves (0 semitones)
                    if interval1 == 0 and interval2 == 0:
                        # Check if voices move in the same direction
                        v1_motion = v1_pitches[i+1] - v1_pitches[i]
                        v2_motion = v2_pitches[i+1] - v2_pitches[i]

                        if (v1_motion > 0 and v2_motion > 0) or (v1_motion < 0 and v2_motion < 0):
                            violation = RuleViolation(
                                rule_name=self.rule_name,
                                measure=i + 1,
                                voices=[v1_name, v2_name],
                                description=f"Parallel octaves between {v1_name} and {v2_name}",
                                severity=self.severity
                            )
                            self.violations.append(violation)

        return self.violations


class VoiceLeadingRule(ExpertRule):
    """Rule: Prefer stepwise motion, limit large leaps."""

    def __init__(self):
        super().__init__(
            rule_name="Voice Leading Smoothness",
            rule_type="voice_leading",
            severity="major",
            description="Voices should move primarily by step, avoiding large leaps"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Detect excessive leaps in voice leading."""
        self.violations = []

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = harmonization.get_voice(voice_name)
            if voice:
                intervals = voice.get_interval_sequence()

                for i, interval_size in enumerate(intervals):
                    # Flag leaps larger than a fifth (7 semitones)
                    if abs(interval_size) > 7:
                        violation = RuleViolation(
                            rule_name=self.rule_name,
                            measure=i + 1,
                            voices=[voice_name],
                            description=f"Large leap of {abs(interval_size)} semitones in {voice_name}",
                            severity=self.severity
                        )
                        self.violations.append(violation)

        return self.violations


class VoiceRangeRule(ExpertRule):
    """Rule: Voices should stay within standard ranges."""

    def __init__(self):
        super().__init__(
            rule_name="Voice Range",
            rule_type="voice_range",
            severity="major",
            description="Each voice should stay within its standard range"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Check if voices stay within their standard ranges."""
        self.violations = []

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = harmonization.get_voice(voice_name)
            if voice and voice_name in config.VOICE_RANGES:
                pitches = voice.get_pitch_sequence()
                voice_range = config.VOICE_RANGES[voice_name]

                for i, pitch in enumerate(pitches):
                    if pitch < voice_range['min'] or pitch > voice_range['max']:
                        violation = RuleViolation(
                            rule_name=self.rule_name,
                            measure=i + 1,
                            voices=[voice_name],
                            description=f"{voice_name} out of range: MIDI {pitch} (expected {voice_range['min']}-{voice_range['max']})",
                            severity=self.severity
                        )
                        self.violations.append(violation)

        return self.violations


class VoiceCrossingRule(ExpertRule):
    """Rule: Avoid voice crossing."""

    def __init__(self):
        super().__init__(
            rule_name="No Voice Crossing",
            rule_type="voice_independence",
            severity="major",
            description="Voices should not cross each other"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Detect voice crossings."""
        self.violations = []

        if not harmonization.is_four_part():
            return self.violations

        soprano = harmonization.soprano.get_pitch_sequence()
        alto = harmonization.alto.get_pitch_sequence()
        tenor = harmonization.tenor.get_pitch_sequence()
        bass = harmonization.bass.get_pitch_sequence()

        min_len = min(len(soprano), len(alto), len(tenor), len(bass))

        for i in range(min_len):
            # Check crossing between adjacent voices
            if soprano[i] < alto[i]:
                violation = RuleViolation(
                    rule_name=self.rule_name,
                    measure=i + 1,
                    voices=['soprano', 'alto'],
                    description="Soprano crosses below alto",
                    severity=self.severity
                )
                self.violations.append(violation)

            if alto[i] < tenor[i]:
                violation = RuleViolation(
                    rule_name=self.rule_name,
                    measure=i + 1,
                    voices=['alto', 'tenor'],
                    description="Alto crosses below tenor",
                    severity=self.severity
                )
                self.violations.append(violation)

            if tenor[i] < bass[i]:
                violation = RuleViolation(
                    rule_name=self.rule_name,
                    measure=i + 1,
                    voices=['tenor', 'bass'],
                    description="Tenor crosses below bass",
                    severity=self.severity
                )
                self.violations.append(violation)

        return self.violations


class DoublingRule(ExpertRule):
    """Rule: Proper doubling in chords (prefer root, avoid leading tone)."""

    def __init__(self):
        super().__init__(
            rule_name="Proper Doubling",
            rule_type="harmony",
            severity="minor",
            description="Prefer doubling the root; avoid doubling the leading tone"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Check for improper doubling."""
        self.violations = []

        chords = harmonization.extract_chords()
        key_sig = harmonization.key_signature

        if not key_sig or not chords:
            return self.violations

        # Get leading tone
        tonic = key_sig.tonic
        leading_tone = (tonic.midi + 11) % 12  # Half step below tonic

        for i, chord in enumerate(chords):
            pitch_classes = [p.midi % 12 for p in chord.pitches]

            # Check if leading tone is doubled
            if pitch_classes.count(leading_tone) > 1:
                violation = RuleViolation(
                    rule_name=self.rule_name,
                    measure=i + 1,
                    voices=['all'],
                    description=f"Leading tone doubled in chord",
                    severity=self.severity
                )
                self.violations.append(violation)

        return self.violations


class DirectFifthsRule(ExpertRule):
    """Rule: Avoid direct (hidden) fifths and octaves."""

    def __init__(self):
        super().__init__(
            rule_name="No Direct Fifths/Octaves",
            rule_type="voice_leading",
            severity="minor",
            description="Avoid direct (hidden) fifths and octaves in outer voices"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Detect direct fifths and octaves."""
        self.violations = []

        if not harmonization.soprano or not harmonization.bass:
            return self.violations

        soprano_pitches = harmonization.soprano.get_pitch_sequence()
        bass_pitches = harmonization.bass.get_pitch_sequence()

        min_len = min(len(soprano_pitches), len(bass_pitches))

        for i in range(min_len - 1):
            # Check if both outer voices move in the same direction
            sop_motion = soprano_pitches[i+1] - soprano_pitches[i]
            bass_motion = bass_pitches[i+1] - bass_pitches[i]

            if (sop_motion > 0 and bass_motion > 0) or (sop_motion < 0 and bass_motion < 0):
                # Check if they arrive at a fifth or octave
                interval = abs(soprano_pitches[i+1] - bass_pitches[i+1]) % 12

                if interval == 7:  # Perfect fifth
                    # Check if soprano moves by leap
                    if abs(sop_motion) > 2:
                        violation = RuleViolation(
                            rule_name=self.rule_name,
                            measure=i + 1,
                            voices=['soprano', 'bass'],
                            description="Direct fifth in outer voices",
                            severity=self.severity
                        )
                        self.violations.append(violation)

                elif interval == 0:  # Octave
                    if abs(sop_motion) > 2:
                        violation = RuleViolation(
                            rule_name=self.rule_name,
                            measure=i + 1,
                            voices=['soprano', 'bass'],
                            description="Direct octave in outer voices",
                            severity=self.severity
                        )
                        self.violations.append(violation)

        return self.violations


class MelodicIntervalsRule(ExpertRule):
    """Rule: Avoid augmented and diminished melodic intervals."""

    def __init__(self):
        super().__init__(
            rule_name="No Augmented/Diminished Intervals",
            rule_type="melody",
            severity="major",
            description="Avoid augmented and diminished melodic intervals"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Detect augmented and diminished intervals."""
        self.violations = []

        # Augmented intervals: aug 2nd (3), aug 4th (6), aug 5th (8)
        # Diminished intervals: dim 4th (4), dim 5th (6), dim 7th (9)
        problematic_intervals = {6}  # Tritone (can be aug 4th or dim 5th)

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = harmonization.get_voice(voice_name)
            if voice:
                intervals = voice.get_interval_sequence()

                for i, interval_size in enumerate(intervals):
                    if abs(interval_size) in problematic_intervals:
                        violation = RuleViolation(
                            rule_name=self.rule_name,
                            measure=i + 1,
                            voices=[voice_name],
                            description=f"Tritone leap in {voice_name}",
                            severity=self.severity
                        )
                        self.violations.append(violation)

        return self.violations


class DissonanceTreatmentRule(ExpertRule):
    """Rule: Dissonances should be properly prepared and resolved."""

    def __init__(self):
        super().__init__(
            rule_name="Dissonance Treatment",
            rule_type="harmony",
            severity="major",
            description="Dissonances should be properly prepared and resolved"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Check dissonance treatment (simplified check)."""
        self.violations = []

        # This is a simplified implementation
        # Full implementation would require detailed harmonic analysis

        chords = harmonization.extract_chords()

        for i, chord in enumerate(chords):
            # Check for dissonant intervals in the chord
            pitches = sorted([p.midi for p in chord.pitches])

            for j in range(len(pitches)):
                for k in range(j + 1, len(pitches)):
                    interval_size = (pitches[k] - pitches[j]) % 12

                    # Dissonant intervals: 2nd (1, 2), 7th (10, 11)
                    if interval_size in {1, 2, 10, 11}:
                        # In a proper implementation, we would check preparation and resolution
                        # For now, just flag the presence
                        violation = RuleViolation(
                            rule_name=self.rule_name,
                            measure=i + 1,
                            voices=['all'],
                            description=f"Dissonant interval ({interval_size} semitones) in chord",
                            severity=self.severity
                        )
                        self.violations.append(violation)
                        break  # Only report once per chord

        return self.violations


class CadenceRule(ExpertRule):
    """Rule: Proper cadence formation."""

    def __init__(self):
        super().__init__(
            rule_name="Cadence Formation",
            rule_type="structure",
            severity="minor",
            description="Cadences should follow proper voice leading"
        )

    def evaluate(self, harmonization: Harmonization) -> List[RuleViolation]:
        """Check for proper cadences (simplified)."""
        self.violations = []

        # This is a placeholder for cadence detection
        # Full implementation would identify cadence types and validate them

        # For now, check the final chord for proper doubling
        if harmonization.is_four_part():
            chords = harmonization.extract_chords()
            if chords:
                final_chord = chords[-1]
                # Check if root is in bass
                bass_pitch = final_chord.bass()
                root_pitch = final_chord.root()

                if bass_pitch.pitchClass != root_pitch.pitchClass:
                    violation = RuleViolation(
                        rule_name=self.rule_name,
                        measure=len(chords),
                        voices=['bass'],
                        description="Final chord does not have root in bass",
                        severity=self.severity
                    )
                    self.violations.append(violation)

        return self.violations


class RuleEngine:
    """
    Main rule engine that manages and applies all rules.
    """

    def __init__(self):
        """Initialize the rule engine with all rules."""
        self.rules: List[ExpertRule] = [
            ParallelFifthsRule(),
            ParallelOctavesRule(),
            VoiceLeadingRule(),
            VoiceRangeRule(),
            VoiceCrossingRule(),
            DoublingRule(),
            DirectFifthsRule(),
            MelodicIntervalsRule(),
            DissonanceTreatmentRule(),
            CadenceRule()
        ]

    def evaluate_all(self, harmonization: Harmonization) -> Dict[str, List[RuleViolation]]:
        """
        Evaluate all rules on a harmonization.

        Args:
            harmonization: Harmonization to evaluate

        Returns:
            Dictionary mapping rule names to lists of violations
        """
        results = {}

        for rule in self.rules:
            violations = rule.evaluate(harmonization)
            results[rule.rule_name] = violations

        return results

    def get_total_violations(self, results: Dict[str, List[RuleViolation]]) -> int:
        """Get total number of violations across all rules."""
        return sum(len(violations) for violations in results.values())

    def get_weighted_score(self, results: Dict[str, List[RuleViolation]]) -> float:
        """
        Calculate weighted violation score.

        Args:
            results: Dictionary of rule violations

        Returns:
            Weighted score (lower is better)
        """
        score = 0.0

        for rule_name, violations in results.items():
            for violation in violations:
                weight = config.RULE_SEVERITY.get(violation.severity, 0.5)
                score += weight

        return score

    def generate_report(self, results: Dict[str, List[RuleViolation]]) -> str:
        """
        Generate a text report of violations.

        Args:
            results: Dictionary of rule violations

        Returns:
            Formatted report string
        """
        report = "=" * 60 + "\n"
        report += "RULE EVALUATION REPORT\n"
        report += "=" * 60 + "\n\n"

        total = self.get_total_violations(results)
        weighted = self.get_weighted_score(results)

        report += f"Total Violations: {total}\n"
        report += f"Weighted Score: {weighted:.2f}\n\n"

        for rule_name, violations in results.items():
            if violations:
                report += f"\n{rule_name}: {len(violations)} violation(s)\n"
                report += "-" * 40 + "\n"
                for v in violations[:5]:  # Show first 5
                    report += f"  Measure {v.measure}: {v.description} [{v.severity}]\n"
                if len(violations) > 5:
                    report += f"  ... and {len(violations) - 5} more\n"

        return report
