
# Names of musical intervals based on semitone distance.

INTERVAL_NAMES = {
    0: "Perfect Unison",
    1: "Minor Second",
    2: "Major Second",
    3: "Minor Third",
    4: "Major Third",
    5: "Perfect Fourth",
    6: "Tritone",
    7: "Perfect Fifth",
    8: "Minor Sixth",
    9: "Major Sixth",
    10: "Minor Seventh",
    11: "Major Seventh",
    12: "Perfect Octave"
}



def identify_interval(semitones):
    """
    Identify a musical interval based on its semitone distance.
    Supports intervals larger than one octave.
    """

    if not isinstance(semitones, int) or semitones < 0:
        raise ValueError("Semitones must be a non-negative integer.")

    octaves, remaining_semitones = divmod(semitones, 12)

    interval_name = INTERVAL_NAMES[remaining_semitones]

    if octaves == 0:
        return interval_name

    if octaves == 1:
        if remaining_semitones == 0:
            return "Perfect Octave"

        return f"{interval_name} + Octave"

    if remaining_semitones == 0:
        return f"{octaves} Octaves"

    return f"{interval_name} + {octaves} Octaves"



def calculate_semitones(note1, note2):
    """
    Calculate the semitone distance between two Note objects.

    Args:
        note1: First Note object.
        note2: Second Note object.

    Returns:
        The absolute distance between the two notes in semitones.
    """

    return abs(note2.pitch - note1.pitch)


def calculate_directed_semitones(note1, note2):
    """
    Calculate the signed semitone distance between two notes.

    Positive: note2 is higher than note1.
    Negative: note2 is lower than note1.
    Zero: both notes have the same pitch.
    """

    return note2.pitch - note1.pitch

