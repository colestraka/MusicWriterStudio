
from dataclasses import dataclass, field
from music.notes import Note


@dataclass
class Track:
    name: str
    instrument: str = "Piano"
    notes: list[Note] = field(default_factory=list)
    muted: bool = False
    volume: float = 1.0

    def add_note(self, note: Note):
        if not isinstance(note, Note):
            raise TypeError("Track can only contain Note objects.")

        self.notes.append(note)
        self.sort_notes()

    def add_notes(self, notes: list[Note]):
        if not all(isinstance(note, Note) for note in notes):
            raise TypeError("Track can only contain Note objects.")

        self.notes.extend(notes)
        self.sort_notes()

    def remove_note(self, note: Note):
        for index, existing_note in enumerate(self.notes):
            if existing_note is note:
                del self.notes[index]
                return

        raise ValueError("Note does not exist in this track.")

    def clear_notes(self):
        self.notes.clear()

    def sort_notes(self):
        self.notes.sort(
            key=lambda note: (note.start_beat, note.pitch)
        )

    def get_notes_at_beat(self, beat: float):
        return [
            note for note in self.notes
            if note.start_beat <= beat < note.end_beat
        ]

    @property
    def duration(self):
        return max(
            (note.end_beat for note in self.notes),
            default=0.0
        )

    @property
    def note_count(self):
        return len(self.notes)

    @property
    def pitch_range(self):
        if not self.notes:
            return None

        pitches = [note.pitch for note in self.notes]

        return min(pitches), max(pitches)
