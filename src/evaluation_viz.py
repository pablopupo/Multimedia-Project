"""
Module 4: Evaluation and Visualization
Generates comparison charts, harmonic maps, and score visualizations.
"""

import os
from typing import List, Dict, Tuple, Optional
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np
from music21 import converter, chord

try:
    from .input_processing import Harmonization
    from .feature_extraction import FeatureExtractor
    from .rule_engine import RuleEngine, RuleViolation
except ImportError:
    from input_processing import Harmonization
    from feature_extraction import FeatureExtractor
    from rule_engine import RuleEngine, RuleViolation

import config


class AudioVisualizer:
    """
    Handles visualization and multimedia rendering for harmonization analysis.

    Supports:
    - Score rendering
    - Pitch contour plots
    - Harmonic analysis charts
    - Comparison visualizations
    """

    def __init__(self, output_dir: Optional[str] = None):
        """
        Initialize AudioVisualizer.

        Args:
            output_dir: Directory to save visualizations
        """
        self.output_dir = output_dir or config.RESULTS_DIR
        os.makedirs(self.output_dir, exist_ok=True)

        # Set visualization style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (config.VIZ_CONFIG['figure_width'],
                                           config.VIZ_CONFIG['figure_height'])
        plt.rcParams['figure.dpi'] = config.VIZ_CONFIG['dpi']
        plt.rcParams['font.size'] = config.VIZ_CONFIG['font_size']

    def render_score(self, harmonization: Harmonization, filename: str) -> str:
        """
        Render score as an image.

        Args:
            harmonization: Harmonization to render
            filename: Output filename (without extension)

        Returns:
            Path to saved image file
        """
        try:
            if harmonization.score is None:
                print(f"No score available for rendering")
                return ""

            # Save as PNG using music21
            output_path = os.path.join(self.output_dir, f"{filename}.png")

            # Use music21's write method to create PNG
            harmonization.score.write('lily.png', fp=output_path)

            return output_path

        except Exception as e:
            print(f"Error rendering score: {str(e)}")
            # Create a simple placeholder image
            fig, ax = plt.subplots(figsize=(12, 4))
            ax.text(0.5, 0.5, f"Score: {filename}\n(Rendering not available)",
                   ha='center', va='center', fontsize=14)
            ax.axis('off')

            output_path = os.path.join(self.output_dir, f"{filename}_placeholder.png")
            plt.savefig(output_path, bbox_inches='tight', dpi=150)
            plt.close()

            return output_path

    def plot_pitch_contour(self, harmonization: Harmonization, filename: str,
                          title: str = "Pitch Contour") -> str:
        """
        Plot pitch contours for all voices.

        Args:
            harmonization: Harmonization to plot
            filename: Output filename
            title: Plot title

        Returns:
            Path to saved plot
        """
        fig, ax = plt.subplots(figsize=(14, 6))

        colors = {'soprano': 'red', 'alto': 'blue', 'tenor': 'green', 'bass': 'purple'}

        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = harmonization.get_voice(voice_name)
            if voice:
                pitches = voice.get_pitch_sequence()
                if pitches:
                    ax.plot(range(len(pitches)), pitches,
                           marker='o', label=voice_name.capitalize(),
                           color=colors.get(voice_name, 'gray'),
                           linewidth=2, markersize=4)

        ax.set_xlabel('Note Position', fontsize=12)
        ax.set_ylabel('MIDI Pitch', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)

        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, bbox_inches='tight', dpi=config.VIZ_CONFIG['dpi'])
        plt.close()

        return output_path

    def plot_harmonic_analysis(self, harmonization: Harmonization, filename: str) -> str:
        """
        Plot harmonic analysis showing chord progression.

        Args:
            harmonization: Harmonization to analyze
            filename: Output filename

        Returns:
            Path to saved plot
        """
        chords = harmonization.extract_chords()

        if not chords:
            return ""

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8))

        # Plot 1: Chord root progression
        roots = [c.root().midi % 12 for c in chords]
        root_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

        ax1.plot(range(len(roots)), roots, marker='o', linewidth=2, markersize=6,
                color='darkblue')
        ax1.set_yticks(range(12))
        ax1.set_yticklabels(root_names)
        ax1.set_xlabel('Chord Position', fontsize=12)
        ax1.set_ylabel('Chord Root', fontsize=12)
        ax1.set_title('Chord Root Progression', fontsize=13, fontweight='bold')
        ax1.grid(True, alpha=0.3)

        # Plot 2: Chord quality distribution
        qualities = [c.quality for c in chords]
        quality_counts = {}
        for q in qualities:
            quality_counts[q] = quality_counts.get(q, 0) + 1

        ax2.bar(range(len(quality_counts)), list(quality_counts.values()),
               color='steelblue', edgecolor='black')
        ax2.set_xticks(range(len(quality_counts)))
        ax2.set_xticklabels(list(quality_counts.keys()), rotation=45, ha='right')
        ax2.set_xlabel('Chord Quality', fontsize=12)
        ax2.set_ylabel('Count', fontsize=12)
        ax2.set_title('Chord Quality Distribution', fontsize=13, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()

        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, bbox_inches='tight', dpi=config.VIZ_CONFIG['dpi'])
        plt.close()

        return output_path

    def create_comparison_chart(self, bach_harm: Harmonization, ai_harm: Harmonization,
                               bach_features: FeatureExtractor, ai_features: FeatureExtractor,
                               bach_rules: Dict, ai_rules: Dict, filename: str) -> str:
        """
        Create comprehensive comparison chart.

        Args:
            bach_harm: Bach harmonization
            ai_harm: AI harmonization
            bach_features: Bach features
            ai_features: AI features
            bach_rules: Bach rule violations
            ai_rules: AI rule violations
            filename: Output filename

        Returns:
            Path to saved chart
        """
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

        # 1. Rule Violations Comparison
        ax1 = fig.add_subplot(gs[0, 0])
        self._plot_rule_violations_comparison(ax1, bach_rules, ai_rules)

        # 2. Voice Leading Comparison
        ax2 = fig.add_subplot(gs[0, 1])
        self._plot_voice_leading_comparison(ax2, bach_features, ai_features)

        # 3. Harmonic Density Comparison
        ax3 = fig.add_subplot(gs[1, 0])
        self._plot_harmonic_density_comparison(ax3, bach_features, ai_features)

        # 4. Interval Distribution Comparison
        ax4 = fig.add_subplot(gs[1, 1])
        self._plot_interval_distribution_comparison(ax4, bach_features, ai_features)

        # 5. Voice Range Comparison
        ax5 = fig.add_subplot(gs[2, :])
        self._plot_voice_range_comparison(ax5, bach_features, ai_features)

        plt.suptitle('Bach vs AI Harmonization Comparison', fontsize=16, fontweight='bold')

        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, bbox_inches='tight', dpi=config.VIZ_CONFIG['dpi'])
        plt.close()

        return output_path

    def _plot_rule_violations_comparison(self, ax, bach_rules: Dict, ai_rules: Dict):
        """Plot rule violations comparison."""
        rule_names = list(bach_rules.keys())
        bach_counts = [len(bach_rules[r]) for r in rule_names]
        ai_counts = [len(ai_rules[r]) for r in rule_names]

        x = np.arange(len(rule_names))
        width = 0.35

        ax.bar(x - width/2, bach_counts, width, label='Bach',
              color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax.bar(x + width/2, ai_counts, width, label='AI',
              color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax.set_xlabel('Rule Type', fontsize=10)
        ax.set_ylabel('Violation Count', fontsize=10)
        ax.set_title('Rule Violations Comparison', fontsize=11, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([r.replace(' ', '\n') for r in rule_names],
                          rotation=45, ha='right', fontsize=8)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')

    def _plot_voice_leading_comparison(self, ax, bach_features: FeatureExtractor,
                                       ai_features: FeatureExtractor):
        """Plot voice leading comparison."""
        bach_vl = bach_features.features.get('voice_leading', {})
        ai_vl = ai_features.features.get('voice_leading', {})

        categories = ['Contrary\nMotion', 'Parallel\nMotion', 'Oblique\nMotion', 'Similar\nMotion']

        bach_total = bach_vl.get('total_motions', 1)
        ai_total = ai_vl.get('total_motions', 1)

        bach_values = [
            bach_vl.get('contrary_motion_count', 0) / bach_total * 100,
            bach_vl.get('parallel_motion_count', 0) / bach_total * 100,
            bach_vl.get('oblique_motion_count', 0) / bach_total * 100,
            bach_vl.get('similar_motion_count', 0) / bach_total * 100
        ]

        ai_values = [
            ai_vl.get('contrary_motion_count', 0) / ai_total * 100,
            ai_vl.get('parallel_motion_count', 0) / ai_total * 100,
            ai_vl.get('oblique_motion_count', 0) / ai_total * 100,
            ai_vl.get('similar_motion_count', 0) / ai_total * 100
        ]

        x = np.arange(len(categories))
        width = 0.35

        ax.bar(x - width/2, bach_values, width, label='Bach',
              color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax.bar(x + width/2, ai_values, width, label='AI',
              color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax.set_ylabel('Percentage (%)', fontsize=10)
        ax.set_title('Voice Leading Motion Types', fontsize=11, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=9)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')

    def _plot_harmonic_density_comparison(self, ax, bach_features: FeatureExtractor,
                                          ai_features: FeatureExtractor):
        """Plot harmonic density comparison."""
        bach_hd = bach_features.features.get('harmonic_density', {})
        ai_hd = ai_features.features.get('harmonic_density', {})

        metrics = ['Chords per\nMeasure', 'Unique\nChord Types', 'Avg Notes\nper Chord']

        bach_values = [
            bach_hd.get('chords_per_measure', 0),
            bach_hd.get('unique_chord_types', 0),
            bach_hd.get('average_notes_per_chord', 0)
        ]

        ai_values = [
            ai_hd.get('chords_per_measure', 0),
            ai_hd.get('unique_chord_types', 0),
            ai_hd.get('average_notes_per_chord', 0)
        ]

        x = np.arange(len(metrics))
        width = 0.35

        ax.bar(x - width/2, bach_values, width, label='Bach',
              color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax.bar(x + width/2, ai_values, width, label='AI',
              color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax.set_ylabel('Value', fontsize=10)
        ax.set_title('Harmonic Density Metrics', fontsize=11, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(metrics, fontsize=9)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')

    def _plot_interval_distribution_comparison(self, ax, bach_features: FeatureExtractor,
                                               ai_features: FeatureExtractor):
        """Plot interval distribution comparison (soprano only)."""
        bach_dist = bach_features.features.get('interval_distribution', {}).get('soprano', {})
        ai_dist = ai_features.features.get('interval_distribution', {}).get('soprano', {})

        # Get common intervals (-12 to 12 semitones)
        all_intervals = sorted(set(list(bach_dist.keys()) + list(ai_dist.keys())))
        all_intervals = [i for i in all_intervals if -12 <= i <= 12]

        bach_counts = [bach_dist.get(i, 0) for i in all_intervals]
        ai_counts = [ai_dist.get(i, 0) for i in all_intervals]

        x = np.arange(len(all_intervals))
        width = 0.35

        ax.bar(x - width/2, bach_counts, width, label='Bach',
              color=config.VIZ_CONFIG['color_bach'], edgecolor='black', alpha=0.8)
        ax.bar(x + width/2, ai_counts, width, label='AI',
              color=config.VIZ_CONFIG['color_ai'], edgecolor='black', alpha=0.8)

        ax.set_xlabel('Interval (semitones)', fontsize=10)
        ax.set_ylabel('Count', fontsize=10)
        ax.set_title('Melodic Interval Distribution (Soprano)', fontsize=11, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(all_intervals, fontsize=8)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')

    def _plot_voice_range_comparison(self, ax, bach_features: FeatureExtractor,
                                     ai_features: FeatureExtractor):
        """Plot voice range comparison."""
        bach_ranges = bach_features.features.get('voice_ranges', {})
        ai_ranges = ai_features.features.get('voice_ranges', {})

        voices = ['soprano', 'alto', 'tenor', 'bass']
        x_pos = np.arange(len(voices))

        for i, voice in enumerate(voices):
            # Plot Bach range
            if voice in bach_ranges:
                bach_min = bach_ranges[voice]['min']
                bach_max = bach_ranges[voice]['max']
                ax.plot([i - 0.15, i - 0.15], [bach_min, bach_max],
                       linewidth=8, color=config.VIZ_CONFIG['color_bach'],
                       label='Bach' if i == 0 else '', solid_capstyle='round')

            # Plot AI range
            if voice in ai_ranges:
                ai_min = ai_ranges[voice]['min']
                ai_max = ai_ranges[voice]['max']
                ax.plot([i + 0.15, i + 0.15], [ai_min, ai_max],
                       linewidth=8, color=config.VIZ_CONFIG['color_ai'],
                       label='AI' if i == 0 else '', solid_capstyle='round')

            # Plot standard range
            if voice in config.VOICE_RANGES:
                std_min = config.VOICE_RANGES[voice]['min']
                std_max = config.VOICE_RANGES[voice]['max']
                ax.fill_between([i - 0.4, i + 0.4], std_min, std_max,
                               alpha=0.2, color='gray', label='Standard Range' if i == 0 else '')

        ax.set_xticks(x_pos)
        ax.set_xticklabels([v.capitalize() for v in voices], fontsize=10)
        ax.set_ylabel('MIDI Pitch', fontsize=10)
        ax.set_title('Voice Range Comparison', fontsize=11, fontweight='bold')
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3, axis='y')

    def create_summary_dashboard(self, all_comparisons: List[Dict], filename: str) -> str:
        """
        Create summary dashboard for all analyses.

        Args:
            all_comparisons: List of comparison dictionaries
            filename: Output filename

        Returns:
            Path to saved dashboard
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))

        # 1. Overall rule violations
        ax1 = axes[0, 0]
        pairs = [f"Pair {i+1}" for i in range(len(all_comparisons))]
        bach_violations = [c['bach_total_violations'] for c in all_comparisons]
        ai_violations = [c['ai_total_violations'] for c in all_comparisons]

        x = np.arange(len(pairs))
        width = 0.35

        ax1.bar(x - width/2, bach_violations, width, label='Bach',
               color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax1.bar(x + width/2, ai_violations, width, label='AI',
               color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax1.set_xlabel('Harmonization Pair', fontsize=11)
        ax1.set_ylabel('Total Violations', fontsize=11)
        ax1.set_title('Total Rule Violations by Pair', fontsize=12, fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(pairs)
        ax1.legend()
        ax1.grid(True, alpha=0.3, axis='y')

        # 2. Average voice leading smoothness
        ax2 = axes[0, 1]
        bach_smoothness = [c.get('bach_avg_motion', 0) for c in all_comparisons]
        ai_smoothness = [c.get('ai_avg_motion', 0) for c in all_comparisons]

        ax2.bar(x - width/2, bach_smoothness, width, label='Bach',
               color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax2.bar(x + width/2, ai_smoothness, width, label='AI',
               color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax2.set_xlabel('Harmonization Pair', fontsize=11)
        ax2.set_ylabel('Avg. Voice Leading Motion (semitones)', fontsize=11)
        ax2.set_title('Voice Leading Smoothness by Pair', fontsize=12, fontweight='bold')
        ax2.set_xticks(x)
        ax2.set_xticklabels(pairs)
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')

        # 3. Harmonic complexity
        ax3 = axes[1, 0]
        bach_complexity = [c.get('bach_unique_chords', 0) for c in all_comparisons]
        ai_complexity = [c.get('ai_unique_chords', 0) for c in all_comparisons]

        ax3.bar(x - width/2, bach_complexity, width, label='Bach',
               color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax3.bar(x + width/2, ai_complexity, width, label='AI',
               color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax3.set_xlabel('Harmonization Pair', fontsize=11)
        ax3.set_ylabel('Unique Chord Types', fontsize=11)
        ax3.set_title('Harmonic Complexity by Pair', fontsize=12, fontweight='bold')
        ax3.set_xticks(x)
        ax3.set_xticklabels(pairs)
        ax3.legend()
        ax3.grid(True, alpha=0.3, axis='y')

        # 4. Weighted quality score
        ax4 = axes[1, 1]
        bach_scores = [c.get('bach_weighted_score', 0) for c in all_comparisons]
        ai_scores = [c.get('ai_weighted_score', 0) for c in all_comparisons]

        ax4.bar(x - width/2, bach_scores, width, label='Bach',
               color=config.VIZ_CONFIG['color_bach'], edgecolor='black')
        ax4.bar(x + width/2, ai_scores, width, label='AI',
               color=config.VIZ_CONFIG['color_ai'], edgecolor='black')

        ax4.set_xlabel('Harmonization Pair', fontsize=11)
        ax4.set_ylabel('Weighted Violation Score (lower is better)', fontsize=11)
        ax4.set_title('Overall Quality Score by Pair', fontsize=12, fontweight='bold')
        ax4.set_xticks(x)
        ax4.set_xticklabels(pairs)
        ax4.legend()
        ax4.grid(True, alpha=0.3, axis='y')

        plt.suptitle('Summary Dashboard: Bach vs AI Harmonizations',
                    fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()

        output_path = os.path.join(self.output_dir, filename)
        plt.savefig(output_path, bbox_inches='tight', dpi=config.VIZ_CONFIG['dpi'])
        plt.close()

        return output_path

    def render_multimedia(self, harmonization: Harmonization, prefix: str) -> Dict[str, str]:
        """
        Generate all multimedia outputs for a harmonization.

        Args:
            harmonization: Harmonization to render
            prefix: Filename prefix

        Returns:
            Dictionary of generated file paths
        """
        outputs = {}

        # Render score
        score_path = self.render_score(harmonization, f"{prefix}_score")
        if score_path:
            outputs['score'] = score_path

        # Plot pitch contour
        contour_path = self.plot_pitch_contour(harmonization,
                                               f"{prefix}_pitch_contour.png",
                                               f"Pitch Contour: {prefix}")
        outputs['pitch_contour'] = contour_path

        # Plot harmonic analysis
        harmony_path = self.plot_harmonic_analysis(harmonization,
                                                   f"{prefix}_harmonic_analysis.png")
        if harmony_path:
            outputs['harmonic_analysis'] = harmony_path

        return outputs
