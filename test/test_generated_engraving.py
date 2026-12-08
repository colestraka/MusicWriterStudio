
from pathlib import Path

from models.settings import CompositionSettings

from music.composition_generator import (
    generate_composition
)

from music.engraving import EngravingEngine


def test_generated_engraving():

    settings = CompositionSettings(
        tonic="C",
        mode="major",
        tempo=100,
        time_signature=(4, 4),
        measures=8,
        melodic_complexity=0.5,
        rhythmic_complexity=0.7,
        generate_accompaniment=True,
        random_seed=42
    )

    composition = generate_composition(
        settings=settings,
        title="Generated Composition Test"
    )

    print("Composition generated!")
    print(f"Title: {composition.title}")
    print(f"Tracks: {composition.track_count}")
    print(f"Notes: {composition.note_count}")
    print(f"Measures: {composition.measure_count}")

    engine = EngravingEngine()

    pages = engine.render_composition(
        composition
    )

    assert len(pages) > 0

    output_directory = (
        Path(__file__).resolve().parent
    )

    for index, svg in enumerate(pages, start=1):

        assert "<svg" in svg

        output_path = (
            output_directory
            / f"generated_score_{index}.svg"
        )

        output_path.write_text(
            svg,
            encoding="utf-8"
        )

        print(f"Page {index} saved to: {output_path}")

    print("\nEngraving test: PASSED")


if __name__ == "__main__":
    test_generated_engraving()
