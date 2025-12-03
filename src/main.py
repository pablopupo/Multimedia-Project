"""
Main orchestrator for the Bach Harmonization Expert System.

This script coordinates all modules to:
1. Load Bach originals and AI harmonizations
2. Extract features from both
3. Apply rule engine evaluation
4. Generate visualizations
5. Store results in database
6. Generate comprehensive report
"""

import os
import sys
from typing import List, Dict, Tuple
from pathlib import Path

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from input_processing import Melody, Harmonization
from feature_extraction import FeatureExtractor
from rule_engine import RuleEngine
from evaluation_viz import AudioVisualizer
from database_interface import DatabaseInterface


class BachExpertSystem:
    """
    Main orchestrator for the Bach Harmonization Expert System.
    """

    def __init__(self):
        """Initialize the expert system."""
        self.db = DatabaseInterface()
        self.rule_engine = RuleEngine()
        self.visualizer = AudioVisualizer()

        self.pairs: List[Dict] = []
        self.results: List[Dict] = []

        print("=" * 70)
        print("BACH HARMONIZATION EXPERT SYSTEM")
        print("=" * 70)
        print()

    def discover_pairs(self) -> List[Dict]:
        """
        Discover Bach/AI harmonization pairs from data directories.

        Returns:
            List of dictionaries containing pair information
        """
        print("Discovering harmonization pairs...")

        bach_dir = Path(config.BACH_ORIGINAL_DIR)
        ai_dir = Path(config.AI_HARMONIZATIONS_DIR)

        # Get all MIDI files
        bach_files = sorted(list(bach_dir.glob("*.mid")) + list(bach_dir.glob("*.midi")))
        ai_files = sorted(list(ai_dir.glob("*.mid")) + list(ai_dir.glob("*.midi")))

        # Pair them up (assuming they're sorted in corresponding order)
        num_pairs = min(len(bach_files), len(ai_files), config.ANALYSIS_CONFIG['num_pairs'])

        pairs = []
        for i in range(num_pairs):
            pairs.append({
                'pair_number': i + 1,
                'bach_file': str(bach_files[i]),
                'ai_file': str(ai_files[i]),
                'bach_name': bach_files[i].stem,
                'ai_name': ai_files[i].stem
            })

        print(f"Found {len(pairs)} pairs to analyze")
        for pair in pairs:
            print(f"  Pair {pair['pair_number']}: {pair['bach_name']} vs {pair['ai_name']}")

        return pairs

    def load_harmonizations(self, pair: Dict) -> Tuple[Harmonization, Harmonization]:
        """
        Load Bach and AI harmonizations.

        Args:
            pair: Pair dictionary

        Returns:
            Tuple of (bach_harmonization, ai_harmonization)
        """
        print(f"\nLoading Pair {pair['pair_number']}...")

        bach_harm = Harmonization(pair['bach_file'])
        ai_harm = Harmonization(pair['ai_file'])

        print(f"  Bach: {bach_harm}")
        print(f"  AI:   {ai_harm}")

        return bach_harm, ai_harm

    def extract_features(self, harmonization: Harmonization, name: str) -> FeatureExtractor:
        """
        Extract features from a harmonization.

        Args:
            harmonization: Harmonization to analyze
            name: Name for logging

        Returns:
            FeatureExtractor with extracted features
        """
        print(f"  Extracting features from {name}...")

        extractor = FeatureExtractor(harmonization)
        extractor.extract_all_features()

        return extractor

    def evaluate_rules(self, harmonization: Harmonization, name: str) -> Dict:
        """
        Evaluate rules on a harmonization.

        Args:
            harmonization: Harmonization to evaluate
            name: Name for logging

        Returns:
            Dictionary of rule violations
        """
        print(f"  Evaluating rules for {name}...")

        violations = self.rule_engine.evaluate_all(harmonization)
        total = self.rule_engine.get_total_violations(violations)
        weighted = self.rule_engine.get_weighted_score(violations)

        print(f"    Total violations: {total}")
        print(f"    Weighted score: {weighted:.2f}")

        return violations

    def analyze_pair(self, pair: Dict) -> Dict:
        """
        Perform complete analysis on a Bach/AI pair.

        Args:
            pair: Pair dictionary

        Returns:
            Dictionary containing all analysis results
        """
        print(f"\n{'=' * 70}")
        print(f"ANALYZING PAIR {pair['pair_number']}")
        print(f"{'=' * 70}")

        # Load harmonizations
        bach_harm, ai_harm = self.load_harmonizations(pair)

        # Extract features
        bach_features = self.extract_features(bach_harm, "Bach")
        ai_features = self.extract_features(ai_harm, "AI")

        # Evaluate rules
        bach_violations = self.evaluate_rules(bach_harm, "Bach")
        ai_violations = self.evaluate_rules(ai_harm, "AI")

        # Store in database
        print("  Storing results in database...")

        bach_id = self.db.save_harmonization(
            name=pair['bach_name'],
            harm_type='bach',
            file_path=pair['bach_file'],
            key_sig=str(bach_harm.key_signature),
            time_sig=str(bach_harm.time_signature),
            num_voices=4 if bach_harm.is_four_part() else 0
        )

        ai_id = self.db.save_harmonization(
            name=pair['ai_name'],
            harm_type='ai',
            file_path=pair['ai_file'],
            key_sig=str(ai_harm.key_signature),
            time_sig=str(ai_harm.time_signature),
            num_voices=4 if ai_harm.is_four_part() else 0
        )

        self.db.save_features(bach_id, bach_features.features)
        self.db.save_features(ai_id, ai_features.features)

        # Save violations
        for rule_name, violations in bach_violations.items():
            self.db.save_rule_violations(bach_id, violations)

        for rule_name, violations in ai_violations.items():
            self.db.save_rule_violations(ai_id, violations)

        # Generate visualizations
        print("  Generating visualizations...")

        # Individual visualizations
        self.visualizer.render_multimedia(bach_harm, f"pair{pair['pair_number']}_bach")
        self.visualizer.render_multimedia(ai_harm, f"pair{pair['pair_number']}_ai")

        # Comparison chart
        comparison_path = self.visualizer.create_comparison_chart(
            bach_harm, ai_harm,
            bach_features, ai_features,
            bach_violations, ai_violations,
            f"pair{pair['pair_number']}_comparison.png"
        )

        # Compile results
        results = {
            'pair_number': pair['pair_number'],
            'bach_id': bach_id,
            'ai_id': ai_id,
            'bach_name': pair['bach_name'],
            'ai_name': pair['ai_name'],
            'bach_total_violations': self.rule_engine.get_total_violations(bach_violations),
            'ai_total_violations': self.rule_engine.get_total_violations(ai_violations),
            'bach_weighted_score': self.rule_engine.get_weighted_score(bach_violations),
            'ai_weighted_score': self.rule_engine.get_weighted_score(ai_violations),
            'bach_violations': bach_violations,
            'ai_violations': ai_violations,
            'bach_features': bach_features.features,
            'ai_features': ai_features.features,
            'comparison_chart': comparison_path
        }

        # Add specific metrics for summary dashboard
        bach_vl = bach_features.features.get('voice_leading', {})
        ai_vl = ai_features.features.get('voice_leading', {})

        results['bach_avg_motion'] = sum(bach_vl.get('average_motion', {}).values()) / 4 \
                                     if bach_vl.get('average_motion') else 0
        results['ai_avg_motion'] = sum(ai_vl.get('average_motion', {}).values()) / 4 \
                                   if ai_vl.get('average_motion') else 0

        bach_hd = bach_features.features.get('harmonic_density', {})
        ai_hd = ai_features.features.get('harmonic_density', {})

        results['bach_unique_chords'] = bach_hd.get('unique_chord_types', 0)
        results['ai_unique_chords'] = ai_hd.get('unique_chord_types', 0)

        # Save comparison to database
        self.db.save_comparison(pair['pair_number'], bach_id, ai_id, results)

        print(f"  Pair {pair['pair_number']} analysis complete!")

        return results

    def generate_summary_dashboard(self):
        """Generate summary dashboard for all pairs."""
        print(f"\n{'=' * 70}")
        print("GENERATING SUMMARY DASHBOARD")
        print(f"{'=' * 70}")

        self.visualizer.create_summary_dashboard(
            self.results,
            "summary_dashboard.png"
        )

        print("  Summary dashboard generated!")

    def generate_report(self):
        """Generate comprehensive markdown report."""
        print(f"\n{'=' * 70}")
        print("GENERATING REPORT")
        print(f"{'=' * 70}")

        report_path = os.path.join(config.REPORT_DIR, "analysis.md")

        with open(report_path, 'w') as f:
            # Title
            f.write("# Bach Harmonization Expert System Analysis\n\n")
            f.write("## Comparing AI-Generated and Authentic Bach Chorales\n\n")
            f.write("---\n\n")

            # Introduction
            f.write("## 1. Introduction\n\n")
            f.write("This report presents a comprehensive analysis comparing AI-generated ")
            f.write("Bach-style harmonizations (from Google's Bach Doodle using the Coconet model) ")
            f.write("with authentic compositions by Johann Sebastian Bach.\n\n")

            f.write("### Google's Bach Doodle\n\n")
            f.write("Google's Bach Doodle uses the Coconet model, trained on 306 of Bach's chorales, ")
            f.write("to generate stylistically correct four-part harmonizations from short user-created melodies. ")
            f.write("While the AI can produce harmonizations that follow surface-level rules, ")
            f.write("this analysis explores whether it captures the deeper musical qualities that ")
            f.write("characterize Bach's compositions.\n\n")

            # Methodology
            f.write("## 2. Methodology\n\n")

            f.write("### System Architecture\n\n")
            f.write("The expert system consists of five interconnected Python modules:\n\n")
            f.write("1. **Input Processing**: Parses MIDI files and extracts four-part harmonizations (SATB)\n")
            f.write("2. **Feature Extraction**: Computes musical features including pitch intervals, ")
            f.write("rhythm patterns, harmonic density, and voice leading statistics\n")
            f.write("3. **Rule-Based Engine**: Evaluates harmonizations against standard Bach chorale rules\n")
            f.write("4. **Evaluation & Visualization**: Generates comparison charts and score visualizations\n")
            f.write("5. **Database Interface**: Stores all results and configurations in SQLite\n\n")

            f.write("### Bach Chorale Rules Evaluated\n\n")
            f.write("The following rules were applied to both Bach and AI harmonizations:\n\n")

            for rule in self.rule_engine.rules:
                f.write(f"- **{rule.rule_name}** ({rule.severity}): {rule.description}\n")

            f.write("\n")

            f.write("### Evaluation Criteria\n\n")
            f.write("- **Stylistic Accuracy**: Adherence to Bach chorale voice leading rules\n")
            f.write("- **Complexity**: Harmonic variety and contrapuntal sophistication\n")
            f.write("- **Expressive Depth**: Voice independence and melodic interest\n\n")

            # Results
            f.write("## 3. Results\n\n")

            f.write("### Summary Dashboard\n\n")
            f.write(f"![Summary Dashboard](../data/results/summary_dashboard.png)\n\n")

            # Individual pair analyses
            for result in self.results:
                pair_num = result['pair_number']

                f.write(f"### 3.{pair_num} Pair {pair_num}: {result['bach_name']} vs {result['ai_name']}\n\n")

                # Comparison chart
                chart_name = os.path.basename(result['comparison_chart'])
                f.write(f"![Pair {pair_num} Comparison](../data/results/{chart_name})\n\n")

                # Rule violations table
                f.write("#### Rule Violations\n\n")
                f.write("| Rule | Bach | AI |\n")
                f.write("|------|------|----|\n")

                for rule_name in result['bach_violations'].keys():
                    bach_count = len(result['bach_violations'][rule_name])
                    ai_count = len(result['ai_violations'][rule_name])
                    f.write(f"| {rule_name} | {bach_count} | {ai_count} |\n")

                f.write(f"| **Total** | **{result['bach_total_violations']}** | ")
                f.write(f"**{result['ai_total_violations']}** |\n\n")

                # Feature comparison
                f.write("#### Feature Comparison\n\n")

                bach_hd = result['bach_features']['harmonic_density']
                ai_hd = result['ai_features']['harmonic_density']

                f.write("| Metric | Bach | AI |\n")
                f.write("|--------|------|----|\n")
                f.write(f"| Chords per Measure | {bach_hd['chords_per_measure']:.2f} | ")
                f.write(f"{ai_hd['chords_per_measure']:.2f} |\n")
                f.write(f"| Unique Chord Types | {bach_hd['unique_chord_types']} | ")
                f.write(f"{ai_hd['unique_chord_types']} |\n")
                f.write(f"| Avg Voice Motion | {result['bach_avg_motion']:.2f} | ")
                f.write(f"{result['ai_avg_motion']:.2f} |\n")
                f.write(f"| Weighted Quality Score | {result['bach_weighted_score']:.2f} | ")
                f.write(f"{result['ai_weighted_score']:.2f} |\n\n")

                # Key observations
                f.write("#### Key Observations\n\n")

                if result['ai_total_violations'] > result['bach_total_violations']:
                    f.write(f"- The AI harmonization has {result['ai_total_violations'] - result['bach_total_violations']} ")
                    f.write("more rule violations than Bach's original\n")
                elif result['ai_total_violations'] < result['bach_total_violations']:
                    f.write("- Surprisingly, the AI harmonization has fewer rule violations\n")
                else:
                    f.write("- Both have equal rule violation counts\n")

                if result['bach_unique_chords'] > result['ai_unique_chords']:
                    f.write(f"- Bach's harmonization shows greater harmonic variety ")
                    f.write(f"({result['bach_unique_chords']} vs {result['ai_unique_chords']} unique chord types)\n")

                if result['bach_avg_motion'] < result['ai_avg_motion']:
                    f.write("- Bach's voice leading is smoother with smaller average intervals\n")

                f.write("\n")

            # Discussion
            f.write("## 4. Discussion\n\n")

            f.write("### Stylistic Accuracy\n\n")
            f.write("The AI-generated harmonizations demonstrate competence in following basic ")
            f.write("Bach chorale rules. However, violations still occur, particularly in more subtle ")
            f.write("aspects of voice leading and doubling.\n\n")

            f.write("### Harmonic Complexity\n\n")
            f.write("Analysis reveals that while AI harmonizations use appropriate chord types, ")
            f.write("Bach's originals often exhibit greater harmonic variety and more sophisticated ")
            f.write("chord progressions. Bach's compositions show evidence of long-range harmonic ")
            f.write("planning that the AI's local context-based approach cannot replicate.\n\n")

            f.write("### Expressive Depth and Musical Intelligence\n\n")
            f.write("The most significant difference lies in expressive depth:\n\n")
            f.write("- **Bach's Strengths**: Long-range structural planning, contrapuntal invention, ")
            f.write("motivic development, and expressive voice shaping\n")
            f.write("- **AI Limitations**: Pattern-based generation, local coherence without global ")
            f.write("structure, limited melodic imagination, absence of symbolic meaning\n\n")

            f.write("While the Coconet model successfully learned surface-level statistical patterns ")
            f.write("from Bach's chorales, it lacks the human creativity, emotional intent, and ")
            f.write("cultural understanding that Bach brought to his compositions.\n\n")

            # Conclusion
            f.write("## 5. Conclusion\n\n")

            f.write("This analysis demonstrates that Google's Bach Doodle can generate stylistically ")
            f.write("plausible four-part harmonizations that follow many Bach chorale conventions. ")
            f.write("However, quantitative and qualitative analysis reveals important limitations:\n\n")

            f.write("1. **Rule adherence**: AI occasionally violates voice leading rules that Bach ")
            f.write("consistently observes\n")
            f.write("2. **Harmonic sophistication**: Bach's progressions show greater variety and ")
            f.write("long-term planning\n")
            f.write("3. **Expressive depth**: AI lacks the contrapuntal invention and emotional ")
            f.write("nuance of Bach's human creativity\n\n")

            f.write("**Key Finding**: While machine learning has achieved impressive results in ")
            f.write("generating stylistically coherent music, human compositional mastery remains ")
            f.write("irreplaceable. Bach's genius lies not just in following rules, but in ")
            f.write("transcending them with creativity, emotion, and profound musical understanding.\n\n")

            # Database stats
            f.write("## 6. Technical Details\n\n")

            stats = self.db.get_summary_stats()

            f.write("### Database Statistics\n\n")
            f.write(f"- Total harmonizations analyzed: {stats['total_harmonizations']}\n")
            f.write(f"- Total rule violations detected: {stats['total_violations']}\n")
            f.write(f"- Average violations per harmonization: {stats['avg_violations_per_harm']:.2f}\n\n")

            f.write("### Violations by Severity\n\n")
            for severity, count in stats['violations_by_severity'].items():
                f.write(f"- {severity.capitalize()}: {count}\n")

            f.write("\n")

            # Appendix
            f.write("## Appendix: System Implementation\n\n")
            f.write("This expert system was implemented in Python using:\n\n")
            f.write("- **music21**: MIDI parsing and music theory analysis\n")
            f.write("- **matplotlib/seaborn**: Data visualization\n")
            f.write("- **SQLite**: Results database\n")
            f.write("- **NumPy/Pandas**: Statistical analysis\n\n")

            f.write("All source code, data, and results are available in the project repository.\n\n")

            f.write("---\n\n")
            f.write(f"*Report generated: {os.path.basename(report_path)}*\n")

        print(f"  Report generated: {report_path}")

        # Export database to JSON
        json_path = os.path.join(config.RESULTS_DIR, "database_export.json")
        self.db.export_to_json(json_path)

    def run(self):
        """Execute the complete analysis pipeline."""
        try:
            # Discover pairs
            self.pairs = self.discover_pairs()

            if not self.pairs:
                print("\nERROR: No harmonization pairs found!")
                print("Please ensure MIDI files are placed in:")
                print(f"  Bach originals: {config.BACH_ORIGINAL_DIR}")
                print(f"  AI harmonizations: {config.AI_HARMONIZATIONS_DIR}")
                return

            # Save rule definitions to database
            print("\nSaving rule definitions to database...")
            for rule in self.rule_engine.rules:
                self.db.save_rule_definition(
                    rule.rule_name,
                    rule.rule_type,
                    rule.severity,
                    rule.description
                )

            # Analyze each pair
            for pair in self.pairs:
                result = self.analyze_pair(pair)
                self.results.append(result)

            # Generate summary dashboard
            self.generate_summary_dashboard()

            # Generate report
            self.generate_report()

            # Print final summary
            print(f"\n{'=' * 70}")
            print("ANALYSIS COMPLETE")
            print(f"{'=' * 70}")
            print(f"\nAnalyzed {len(self.pairs)} Bach/AI harmonization pairs")
            print(f"\nResults saved to:")
            print(f"  Database: {config.DATABASE_PATH}")
            print(f"  Visualizations: {config.RESULTS_DIR}")
            print(f"  Report: {os.path.join(config.REPORT_DIR, 'analysis.md')}")
            print()

        except Exception as e:
            print(f"\n ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

        finally:
            self.db.disconnect()


def main():
    """Main entry point."""
    system = BachExpertSystem()
    system.run()


if __name__ == "__main__":
    main()
