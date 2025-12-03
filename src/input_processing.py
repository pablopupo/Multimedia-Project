"""
Module 1: Input Processing
Handles user input and MIDI/Bach dataset parsing using music21.
"""

import os
from typing import List, Dict, Optional, Tuple
from music21 import converter, stream, note, chord, pitch, key, meter
import config


class Melody:
    """
    Represents a melodic line (single voice).

    Attributes:
        notes: List of music21 Note/Rest objects
        duration: Total duration of the melody
        key_signature: Key of the melody
        time_signature: Time signature
        file_path: Path to source MIDI file
    """

    def __init__(self, file_path: Optional[str] = None):
        """Initialize Melody object."""
        self.notes: List[note.Note] = []
        self.duration: float = 0.0
        self.key_signature: Optional[key.Key] = None
        self.time_signature: Optional[meter.TimeSignature] = None
        self.file_path: Optional[str] = file_path
        self.metadata: Dict = {}

        if file_path:
            self.load_from_midi(file_path)

    def load_from_midi(self, file_path: str) -> bool:
        """
        Load melody from a MIDI file.

        Args:
            file_path: Path to MIDI file

        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"MIDI file not found: {file_path}")

            score = converter.parse(file_path)
            self.file_path = file_path

            # Extract key signature
            self.key_signature = score.analyze('key')

            # Extract time signature
            ts = score.flatten().getElementsByClass(meter.TimeSignature)
            if ts:
                self.time_signature = ts[0]

            # Extract melody line (typically the highest voice or first part)
            melody_part = self._extract_melody_part(score)

            # Extract notes
            self.notes = []
            for element in melody_part.flatten().notesAndRests:
                if isinstance(element, note.Note):
                    self.notes.append(element)
                elif isinstance(element, note.Rest):
                    self.notes.append(element)

            # Calculate total duration
            self.duration = melody_part.duration.quarterLength

            # Store metadata
            self.metadata = {
                'title': score.metadata.title if score.metadata else None,
                'composer': score.metadata.composer if score.metadata else None,
                'num_notes': len([n for n in self.notes if isinstance(n, note.Note)]),
                'num_rests': len([n for n in self.notes if isinstance(n, note.Rest)])
            }

            return True

        except Exception as e:
            print(f"Error loading MIDI file {file_path}: {str(e)}")
            return False

    def _extract_melody_part(self, score: stream.Score) -> stream.Part:
        """Extract the melody part from a score (typically soprano/highest voice)."""
        parts = score.parts

        if len(parts) == 0:
            # If no parts, treat entire score as melody
            return score
        elif len(parts) == 1:
            return parts[0]
        else:
            # Return the first part (usually soprano in SATB)
            return parts[0]

    def get_melody_line(self) -> List[note.Note]:
        """Return the melody line as a list of notes (excluding rests)."""
        return [n for n in self.notes if isinstance(n, note.Note)]

    def transpose(self, semitones: int) -> 'Melody':
        """
        Transpose the melody by a given number of semitones.

        Args:
            semitones: Number of semitones to transpose (positive = up, negative = down)

        Returns:
            New Melody object with transposed notes
        """
        transposed = Melody()
        transposed.duration = self.duration
        transposed.time_signature = self.time_signature
        transposed.metadata = self.metadata.copy()

        # Transpose key signature
        if self.key_signature:
            interval = pitch.Interval(semitones)
            transposed.key_signature = self.key_signature.transpose(interval)

        # Transpose notes
        for n in self.notes:
            if isinstance(n, note.Note):
                transposed_note = n.transpose(semitones)
                transposed.notes.append(transposed_note)
            else:
                transposed.notes.append(n)  # Rests don't transpose

        return transposed

    def get_pitch_sequence(self) -> List[int]:
        """Return the sequence of MIDI pitch numbers."""
        return [n.pitch.midi for n in self.notes if isinstance(n, note.Note)]

    def get_interval_sequence(self) -> List[int]:
        """Return the sequence of melodic intervals in semitones."""
        pitches = self.get_pitch_sequence()
        return [pitches[i+1] - pitches[i] for i in range(len(pitches) - 1)]

    def __repr__(self):
        return f"Melody(notes={len(self.notes)}, duration={self.duration}, key={self.key_signature})"


class Harmonization:
    """
    Represents a four-part harmonization (SATB).

    Attributes:
        soprano: Soprano voice (Melody object)
        alto: Alto voice (Melody object)
        tenor: Tenor voice (Melody object)
        bass: Bass voice (Melody object)
        metadata: Dictionary of metadata
        file_path: Path to source MIDI file
    """

    def __init__(self, file_path: Optional[str] = None):
        """Initialize Harmonization object."""
        self.soprano: Optional[Melody] = None
        self.alto: Optional[Melody] = None
        self.tenor: Optional[Melody] = None
        self.bass: Optional[Melody] = None
        self.key_signature: Optional[key.Key] = None
        self.time_signature: Optional[meter.TimeSignature] = None
        self.file_path: Optional[str] = file_path
        self.metadata: Dict = {}
        self.score: Optional[stream.Score] = None

        if file_path:
            self.load_from_midi(file_path)

    def load_from_midi(self, file_path: str) -> bool:
        """
        Load four-part harmonization from MIDI file.

        Args:
            file_path: Path to MIDI file

        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"MIDI file not found: {file_path}")

            self.score = converter.parse(file_path)
            self.file_path = file_path

            # Extract key and time signatures
            self.key_signature = self.score.analyze('key')
            ts = self.score.flatten().getElementsByClass(meter.TimeSignature)
            if ts:
                self.time_signature = ts[0]

            # Extract four voices
            parts = self.score.parts

            if len(parts) >= 4:
                # Standard SATB layout - 4 separate parts
                self.soprano = self._create_melody_from_part(parts[0], 'soprano')
                self.alto = self._create_melody_from_part(parts[1], 'alto')
                self.tenor = self._create_melody_from_part(parts[2], 'tenor')
                self.bass = self._create_melody_from_part(parts[3], 'bass')
            elif len(parts) == 2:
                # Check if parts contain chords (Bach chorale format: 2 parts with chords)
                # Part 0: Soprano + Alto, Part 1: Tenor + Bass
                part0_has_chords = any(isinstance(n, chord.Chord) for n in parts[0].flatten().notes)
                part1_has_chords = any(isinstance(n, chord.Chord) for n in parts[1].flatten().notes)

                if part0_has_chords or part1_has_chords:
                    # Extract voices from 2-part chord structure
                    self._extract_voices_from_two_parts(parts[0], parts[1])
                else:
                    # Just 2 separate melodic lines
                    print(f"Warning: Only 2 melodic parts found. Assigning to soprano and alto.")
                    self.soprano = self._create_melody_from_part(parts[0], 'soprano')
                    self.alto = self._create_melody_from_part(parts[1], 'alto')
            elif len(parts) == 1:
                # Single part with chords - need to extract voices
                self._extract_voices_from_chords(parts[0])
            else:
                print(f"Warning: Expected 4 parts, found {len(parts)}. Attempting to parse...")
                # Try to work with what we have
                for i, part in enumerate(parts):
                    voice_name = ['soprano', 'alto', 'tenor', 'bass'][i] if i < 4 else f'voice_{i}'
                    setattr(self, voice_name, self._create_melody_from_part(part, voice_name))

            # Store metadata
            self.metadata = {
                'title': self.score.metadata.title if self.score.metadata else None,
                'composer': self.score.metadata.composer if self.score.metadata else None,
                'num_parts': len(parts),
                'key': str(self.key_signature),
                'time_signature': str(self.time_signature)
            }

            return True

        except Exception as e:
            print(f"Error loading harmonization from {file_path}: {str(e)}")
            return False

    def _create_melody_from_part(self, part: stream.Part, voice_name: str) -> Melody:
        """Create a Melody object from a music21 Part."""
        melody = Melody()
        melody.notes = [n for n in part.flatten().notesAndRests]
        melody.duration = part.duration.quarterLength
        melody.key_signature = self.key_signature
        melody.time_signature = self.time_signature
        melody.metadata = {'voice': voice_name}
        return melody

    def _extract_voices_from_chords(self, part: stream.Part):
        """Extract SATB voices from a part containing chords."""
        soprano_notes = []
        alto_notes = []
        tenor_notes = []
        bass_notes = []

        for element in part.flatten().notesAndRests:
            if isinstance(element, chord.Chord):
                # Sort pitches from low to high
                sorted_pitches = sorted(element.pitches, key=lambda p: p.midi)

                # Assign to voices based on pitch height
                if len(sorted_pitches) >= 4:
                    bass_notes.append(note.Note(sorted_pitches[0], quarterLength=element.quarterLength))
                    tenor_notes.append(note.Note(sorted_pitches[1], quarterLength=element.quarterLength))
                    alto_notes.append(note.Note(sorted_pitches[2], quarterLength=element.quarterLength))
                    soprano_notes.append(note.Note(sorted_pitches[3], quarterLength=element.quarterLength))
                elif len(sorted_pitches) == 3:
                    bass_notes.append(note.Note(sorted_pitches[0], quarterLength=element.quarterLength))
                    alto_notes.append(note.Note(sorted_pitches[1], quarterLength=element.quarterLength))
                    soprano_notes.append(note.Note(sorted_pitches[2], quarterLength=element.quarterLength))
                    tenor_notes.append(note.Rest(quarterLength=element.quarterLength))
            elif isinstance(element, note.Note):
                # Single note - assign to soprano by default
                soprano_notes.append(element)
                alto_notes.append(note.Rest(quarterLength=element.quarterLength))
                tenor_notes.append(note.Rest(quarterLength=element.quarterLength))
                bass_notes.append(note.Rest(quarterLength=element.quarterLength))
            elif isinstance(element, note.Rest):
                # Rest in all voices
                soprano_notes.append(note.Rest(quarterLength=element.quarterLength))
                alto_notes.append(note.Rest(quarterLength=element.quarterLength))
                tenor_notes.append(note.Rest(quarterLength=element.quarterLength))
                bass_notes.append(note.Rest(quarterLength=element.quarterLength))

        # Create Melody objects for each voice
        self.soprano = self._create_melody_from_notes(soprano_notes, 'soprano')
        self.alto = self._create_melody_from_notes(alto_notes, 'alto')
        self.tenor = self._create_melody_from_notes(tenor_notes, 'tenor')
        self.bass = self._create_melody_from_notes(bass_notes, 'bass')

    def _extract_voices_from_two_parts(self, upper_part: stream.Part, lower_part: stream.Part):
        """
        Extract SATB voices from two parts with chords.
        Upper part contains Soprano + Alto, Lower part contains Tenor + Bass.
        """
        soprano_notes = []
        alto_notes = []
        tenor_notes = []
        bass_notes = []

        # Process upper part (soprano + alto)
        for element in upper_part.flatten().notesAndRests:
            if isinstance(element, chord.Chord):
                # Sort pitches from low to high
                sorted_pitches = sorted(element.pitches, key=lambda p: p.midi)

                if len(sorted_pitches) >= 2:
                    # Lower note is alto, higher note is soprano
                    alto_notes.append(note.Note(sorted_pitches[0], quarterLength=element.quarterLength))
                    soprano_notes.append(note.Note(sorted_pitches[1], quarterLength=element.quarterLength))
                elif len(sorted_pitches) == 1:
                    # Single note - assign to soprano
                    soprano_notes.append(note.Note(sorted_pitches[0], quarterLength=element.quarterLength))
                    alto_notes.append(note.Rest(quarterLength=element.quarterLength))
            elif isinstance(element, note.Note):
                # Single note - assign to soprano
                soprano_notes.append(element)
                alto_notes.append(note.Rest(quarterLength=element.quarterLength))
            elif isinstance(element, note.Rest):
                soprano_notes.append(note.Rest(quarterLength=element.quarterLength))
                alto_notes.append(note.Rest(quarterLength=element.quarterLength))

        # Process lower part (tenor + bass)
        for element in lower_part.flatten().notesAndRests:
            if isinstance(element, chord.Chord):
                # Sort pitches from low to high
                sorted_pitches = sorted(element.pitches, key=lambda p: p.midi)

                if len(sorted_pitches) >= 2:
                    # Lower note is bass, higher note is tenor
                    bass_notes.append(note.Note(sorted_pitches[0], quarterLength=element.quarterLength))
                    tenor_notes.append(note.Note(sorted_pitches[1], quarterLength=element.quarterLength))
                elif len(sorted_pitches) == 1:
                    # Single note - assign to bass
                    bass_notes.append(note.Note(sorted_pitches[0], quarterLength=element.quarterLength))
                    tenor_notes.append(note.Rest(quarterLength=element.quarterLength))
            elif isinstance(element, note.Note):
                # Single note - assign to bass
                bass_notes.append(element)
                tenor_notes.append(note.Rest(quarterLength=element.quarterLength))
            elif isinstance(element, note.Rest):
                tenor_notes.append(note.Rest(quarterLength=element.quarterLength))
                bass_notes.append(note.Rest(quarterLength=element.quarterLength))

        # Create Melody objects for each voice
        self.soprano = self._create_melody_from_notes(soprano_notes, 'soprano')
        self.alto = self._create_melody_from_notes(alto_notes, 'alto')
        self.tenor = self._create_melody_from_notes(tenor_notes, 'tenor')
        self.bass = self._create_melody_from_notes(bass_notes, 'bass')

    def _create_melody_from_notes(self, notes: List, voice_name: str) -> Melody:
        """Create a Melody object from a list of notes."""
        melody = Melody()
        melody.notes = notes
        melody.duration = sum(n.quarterLength for n in notes)
        melody.key_signature = self.key_signature
        melody.time_signature = self.time_signature
        melody.metadata = {'voice': voice_name}
        return melody

    def get_voice(self, voice_name: str) -> Optional[Melody]:
        """
        Get a specific voice by name.

        Args:
            voice_name: 'soprano', 'alto', 'tenor', or 'bass'

        Returns:
            Melody object or None
        """
        return getattr(self, voice_name.lower(), None)

    def extract_chords(self) -> List[chord.Chord]:
        """
        Extract vertical chords from the harmonization.

        Returns:
            List of chord objects at each time point
        """
        if not self.is_four_part():
            return []

        chords = []
        # Get minimum note count to iterate through
        min_notes = min(
            len(self.soprano.notes),
            len(self.alto.notes),
            len(self.tenor.notes),
            len(self.bass.notes)
        )

        for i in range(min_notes):
            s = self.soprano.notes[i]
            a = self.alto.notes[i]
            t = self.tenor.notes[i]
            b = self.bass.notes[i]

            # Only create chord if all voices have notes (not rests)
            if all(isinstance(n, note.Note) for n in [s, a, t, b]):
                c = chord.Chord([b.pitch, t.pitch, a.pitch, s.pitch])
                c.quarterLength = min(n.quarterLength for n in [s, a, t, b])
                chords.append(c)

        return chords

    def is_four_part(self) -> bool:
        """Check if harmonization has all four voices."""
        return all([
            self.soprano is not None,
            self.alto is not None,
            self.tenor is not None,
            self.bass is not None
        ])

    def get_all_voices(self) -> List[Melody]:
        """Return all voices as a list."""
        voices = []
        for voice_name in ['soprano', 'alto', 'tenor', 'bass']:
            voice = self.get_voice(voice_name)
            if voice:
                voices.append(voice)
        return voices

    def __repr__(self):
        num_voices = sum([
            self.soprano is not None,
            self.alto is not None,
            self.tenor is not None,
            self.bass is not None
        ])
        return f"Harmonization(voices={num_voices}, key={self.key_signature}, file='{os.path.basename(self.file_path) if self.file_path else 'None'}')"
