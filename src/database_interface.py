"""
Module 5: Database Interface
Stores rule definitions, evaluation results, and expert configurations.
"""

import sqlite3
import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import config


class DatabaseInterface:
    """
    Manages database storage for the expert system.

    Handles:
    - Rule definitions and configurations
    - Evaluation results
    - Feature extraction data
    - Comparison metrics
    - Summary statistics
    """

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize database interface.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path or config.DATABASE_PATH
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None

        self._initialize_database()

    def _initialize_database(self):
        """Create database tables if they don't exist."""
        self.connect()

        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS harmonizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                file_path TEXT,
                key_signature TEXT,
                time_signature TEXT,
                num_voices INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS features (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                harmonization_id INTEGER,
                feature_type TEXT NOT NULL,
                feature_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (harmonization_id) REFERENCES harmonizations(id)
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS rule_violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                harmonization_id INTEGER,
                rule_name TEXT NOT NULL,
                measure INTEGER,
                voices TEXT,
                description TEXT,
                severity TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (harmonization_id) REFERENCES harmonizations(id)
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pair_number INTEGER,
                bach_id INTEGER,
                ai_id INTEGER,
                comparison_data TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (bach_id) REFERENCES harmonizations(id),
                FOREIGN KEY (ai_id) REFERENCES harmonizations(id)
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_name TEXT NOT NULL UNIQUE,
                rule_type TEXT,
                severity TEXT,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.conn.commit()

    def connect(self):
        """Establish database connection."""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # Enable column access by name
            self.cursor = self.conn.cursor()

    def disconnect(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None

    def save_harmonization(self, name: str, harm_type: str, file_path: str,
                          key_sig: str, time_sig: str, num_voices: int) -> int:
        """
        Save harmonization metadata.

        Args:
            name: Name of the harmonization
            harm_type: 'bach' or 'ai'
            file_path: Path to MIDI file
            key_sig: Key signature
            time_sig: Time signature
            num_voices: Number of voices

        Returns:
            ID of saved harmonization
        """
        self.cursor.execute('''
            INSERT INTO harmonizations (name, type, file_path, key_signature,
                                       time_signature, num_voices)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, harm_type, file_path, key_sig, time_sig, num_voices))

        self.conn.commit()
        return self.cursor.lastrowid

    def save_features(self, harmonization_id: int, features: Dict):
        """
        Save extracted features.

        Args:
            harmonization_id: ID of harmonization
            features: Dictionary of features
        """
        for feature_type, feature_data in features.items():
            # Convert complex data structures to JSON
            data_json = json.dumps(feature_data, default=str)

            self.cursor.execute('''
                INSERT INTO features (harmonization_id, feature_type, feature_data)
                VALUES (?, ?, ?)
            ''', (harmonization_id, feature_type, data_json))

        self.conn.commit()

    def save_rule_violations(self, harmonization_id: int, violations: List):
        """
        Save rule violations.

        Args:
            harmonization_id: ID of harmonization
            violations: List of RuleViolation objects
        """
        for violation in violations:
            voices_str = ','.join(violation.voices)

            self.cursor.execute('''
                INSERT INTO rule_violations (harmonization_id, rule_name, measure,
                                            voices, description, severity)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (harmonization_id, violation.rule_name, violation.measure,
                  voices_str, violation.description, violation.severity))

        self.conn.commit()

    def save_rule_definition(self, rule_name: str, rule_type: str,
                           severity: str, description: str):
        """
        Save rule definition.

        Args:
            rule_name: Name of the rule
            rule_type: Type/category
            severity: Severity level
            description: Description
        """
        try:
            self.cursor.execute('''
                INSERT INTO rules (rule_name, rule_type, severity, description)
                VALUES (?, ?, ?, ?)
            ''', (rule_name, rule_type, severity, description))

            self.conn.commit()
        except sqlite3.IntegrityError:
            # Rule already exists, update it
            self.cursor.execute('''
                UPDATE rules
                SET rule_type = ?, severity = ?, description = ?
                WHERE rule_name = ?
            ''', (rule_type, severity, description, rule_name))

            self.conn.commit()

    def save_comparison(self, pair_number: int, bach_id: int, ai_id: int,
                       comparison_data: Dict):
        """
        Save comparison results.

        Args:
            pair_number: Pair number (1-4)
            bach_id: Bach harmonization ID
            ai_id: AI harmonization ID
            comparison_data: Dictionary of comparison metrics
        """
        data_json = json.dumps(comparison_data, default=str)

        self.cursor.execute('''
            INSERT INTO comparisons (pair_number, bach_id, ai_id, comparison_data)
            VALUES (?, ?, ?, ?)
        ''', (pair_number, bach_id, ai_id, data_json))

        self.conn.commit()

    def get_harmonization_by_id(self, harmonization_id: int) -> Optional[Dict]:
        """Get harmonization by ID."""
        self.cursor.execute('''
            SELECT * FROM harmonizations WHERE id = ?
        ''', (harmonization_id,))

        row = self.cursor.fetchone()
        if row:
            return dict(row)
        return None

    def get_features(self, harmonization_id: int) -> Dict:
        """Get all features for a harmonization."""
        self.cursor.execute('''
            SELECT feature_type, feature_data FROM features
            WHERE harmonization_id = ?
        ''', (harmonization_id,))

        features = {}
        for row in self.cursor.fetchall():
            feature_type = row['feature_type']
            feature_data = json.loads(row['feature_data'])
            features[feature_type] = feature_data

        return features

    def get_violations(self, harmonization_id: int) -> List[Dict]:
        """Get all rule violations for a harmonization."""
        self.cursor.execute('''
            SELECT * FROM rule_violations
            WHERE harmonization_id = ?
            ORDER BY measure
        ''', (harmonization_id,))

        return [dict(row) for row in self.cursor.fetchall()]

    def get_all_comparisons(self) -> List[Dict]:
        """Get all comparison results."""
        self.cursor.execute('''
            SELECT * FROM comparisons
            ORDER BY pair_number
        ''')

        comparisons = []
        for row in self.cursor.fetchall():
            comp_dict = dict(row)
            comp_dict['comparison_data'] = json.loads(comp_dict['comparison_data'])
            comparisons.append(comp_dict)

        return comparisons

    def get_summary_stats(self) -> Dict:
        """
        Generate summary statistics.

        Returns:
            Dictionary of summary statistics
        """
        stats = {}

        # Total harmonizations
        self.cursor.execute('SELECT COUNT(*) as count FROM harmonizations')
        stats['total_harmonizations'] = self.cursor.fetchone()['count']

        # Harmonizations by type
        self.cursor.execute('''
            SELECT type, COUNT(*) as count FROM harmonizations
            GROUP BY type
        ''')
        stats['by_type'] = {row['type']: row['count'] for row in self.cursor.fetchall()}

        # Total violations
        self.cursor.execute('SELECT COUNT(*) as count FROM rule_violations')
        stats['total_violations'] = self.cursor.fetchone()['count']

        # Violations by severity
        self.cursor.execute('''
            SELECT severity, COUNT(*) as count FROM rule_violations
            GROUP BY severity
        ''')
        stats['violations_by_severity'] = {row['severity']: row['count']
                                           for row in self.cursor.fetchall()}

        # Violations by rule
        self.cursor.execute('''
            SELECT rule_name, COUNT(*) as count FROM rule_violations
            GROUP BY rule_name
            ORDER BY count DESC
        ''')
        stats['violations_by_rule'] = {row['rule_name']: row['count']
                                       for row in self.cursor.fetchall()}

        # Average violations per harmonization
        if stats['total_harmonizations'] > 0:
            stats['avg_violations_per_harm'] = (stats['total_violations'] /
                                                stats['total_harmonizations'])
        else:
            stats['avg_violations_per_harm'] = 0

        return stats

    def export_to_json(self, output_path: str):
        """
        Export entire database to JSON.

        Args:
            output_path: Path to output JSON file
        """
        data = {
            'harmonizations': [],
            'features': [],
            'violations': [],
            'comparisons': [],
            'rules': [],
            'summary_stats': self.get_summary_stats()
        }

        # Export harmonizations
        self.cursor.execute('SELECT * FROM harmonizations')
        data['harmonizations'] = [dict(row) for row in self.cursor.fetchall()]

        # Export features
        self.cursor.execute('SELECT * FROM features')
        for row in self.cursor.fetchall():
            feature_dict = dict(row)
            feature_dict['feature_data'] = json.loads(feature_dict['feature_data'])
            data['features'].append(feature_dict)

        # Export violations
        self.cursor.execute('SELECT * FROM rule_violations')
        data['violations'] = [dict(row) for row in self.cursor.fetchall()]

        # Export comparisons
        data['comparisons'] = self.get_all_comparisons()

        # Export rules
        self.cursor.execute('SELECT * FROM rules')
        data['rules'] = [dict(row) for row in self.cursor.fetchall()]

        # Write to JSON file
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)

        print(f"Database exported to {output_path}")

    def clear_all_data(self):
        """Clear all data from database (use with caution!)."""
        tables = ['harmonizations', 'features', 'rule_violations', 'comparisons', 'rules']

        for table in tables:
            self.cursor.execute(f'DELETE FROM {table}')

        self.conn.commit()
        print("All data cleared from database")

    def get_violation_summary(self, harmonization_id: int) -> Dict:
        """
        Get violation summary for a specific harmonization.

        Args:
            harmonization_id: ID of harmonization

        Returns:
            Dictionary with violation counts by rule and severity
        """
        summary = {
            'total_violations': 0,
            'by_rule': {},
            'by_severity': {},
            'by_measure': {}
        }

        violations = self.get_violations(harmonization_id)

        for v in violations:
            summary['total_violations'] += 1

            # Count by rule
            rule_name = v['rule_name']
            summary['by_rule'][rule_name] = summary['by_rule'].get(rule_name, 0) + 1

            # Count by severity
            severity = v['severity']
            summary['by_severity'][severity] = summary['by_severity'].get(severity, 0) + 1

            # Count by measure
            measure = v['measure']
            summary['by_measure'][measure] = summary['by_measure'].get(measure, 0) + 1

        return summary

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

    def __del__(self):
        """Destructor to ensure connection is closed."""
        self.disconnect()
