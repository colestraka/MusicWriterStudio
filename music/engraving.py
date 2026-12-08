
import verovio

from music.musicxml import composition_to_musicxml


class EngravingEngine:

    def __init__(self):

        self.toolkit = verovio.toolkit()

        self.toolkit.setOptions({
            "pageWidth": 2100,
            "pageHeight": 1200,
            "scale": 50,
            "adjustPageHeight": True,
            "breaks": "none"
        })

    def load_composition(self, composition):

        musicxml = composition_to_musicxml(
            composition
        )

        if not self.toolkit.loadData(musicxml):

            raise RuntimeError(
                "Unable to load composition into Verovio."
            )

    @property
    def page_count(self):

        return self.toolkit.getPageCount()

    def render_page(self, page_number=1):

        if not 1 <= page_number <= self.page_count:

            raise ValueError(
                "Invalid page number."
            )

        return self.toolkit.renderToSVG(
            page_number
        )

    def render_composition(self, composition):

        self.load_composition(composition)

        return [
            self.render_page(page_number)
            for page_number in range(
                1,
                self.page_count + 1
            )
        ]
