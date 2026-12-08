from PySide6.QtWebEngineWidgets import QWebEngineView

from models.composition import Composition
from music.engraving import EngravingEngine

from PySide6.QtCore import Qt, Signal, QTimer

class StaffView(QWebEngineView):

    zoom_changed = Signal(float)

    MIN_ZOOM = 0.25
    MAX_ZOOM = 3.0
    ZOOM_STEP = 1.1

    def __init__(self, composition: Composition):
        super().__init__()

        self.composition = composition
        self.engraving_engine = EngravingEngine()

        self.refresh()

        self._last_zoom = self.zoomFactor()

        self.zoom_timer = QTimer(self)
        self.zoom_timer.setInterval(100)
        self.zoom_timer.timeout.connect(self.check_zoom)
        self.zoom_timer.start()

    def set_composition(self, composition):
        self.composition = composition
        self.refresh()

    def refresh(self):

        if self.composition.note_count == 0:
            self.setHtml("<p>No music to display.</p>")
            return

        pages = self.engraving_engine.render_composition(
            self.composition
        )

        page_content = "".join(
            f'<div class="score-page">{svg}</div>'
            for svg in pages
        )

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    margin: 0;
                    padding: 12px;
                    background-color: white;
                    color: black;
                }}

                .score-page {{
                    margin-bottom: 24px;
                }}

                svg {{
                    display: block;
                }}
            </style>
        </head>

        <body>
            {page_content}
        </body>
        </html>
        """

        self.setHtml(html)

    def set_zoom(self, zoom):
        zoom = max(
            self.MIN_ZOOM,
            min(zoom, self.MAX_ZOOM)
        )

        self.setZoomFactor(zoom)

    def zoom_in(self):
        self.set_zoom(
            self.zoomFactor() * self.ZOOM_STEP
        )

    def zoom_out(self):
        self.set_zoom(
            self.zoomFactor() / self.ZOOM_STEP
        )

    def reset_zoom(self):
        self.set_zoom(1.0)

    def wheelEvent(self, event):

        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:

            if event.angleDelta().y() > 0:
                self.zoom_in()

            elif event.angleDelta().y() < 0:
                self.zoom_out()

            event.accept()
            return

        super().wheelEvent(event)

    def check_zoom(self):
        current_zoom = self.zoomFactor()

        if current_zoom != self._last_zoom:
            self._last_zoom = current_zoom
            self.zoom_changed.emit(current_zoom)