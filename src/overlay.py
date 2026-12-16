import json
import time
import math
from pathlib import Path
from html import escape

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QTextBrowser,
    QVBoxLayout,
    QSizePolicy,
    QApplication
)

from PySide6.QtCore import (
    Qt,
    QPropertyAnimation,
    QEasingCurve,
    QTimer
)

from PySide6.QtGui import (
    QFont,
    QFontMetrics,
    QPainter,
    QColor,
    QPen
)

from PySide6.QtWidgets import QGraphicsDropShadowEffect


ROOT = Path(__file__).resolve().parent.parent
SETTINGS_FILE = ROOT / "settings.json"
LINES_PER_PAGE = 3


DEFAULT_SETTINGS = {
    "opacity": 0.92,
    "font_size": 17,
    "width": 950,
    "height": 180,
    "position_x": None,
    "position_y": 35,
    "hide_when_paused": True,
    "animation": True,
    "show_scrollbar": False,
    "show_track_footer": True,
    "wave_animation": True,
    "lyric_effect": "glow",
    "footer_spacing": 14,
    "glow_radius": 18,
    "monitor": 0
}


def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            settings = json.load(file)

        return {**DEFAULT_SETTINGS, **settings}

    except (OSError, ValueError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(settings, file, indent=4)

    except OSError as error:
        print(f"No se pudo guardar la configuración: {error}")


class WaveProgressWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.track_title = ""
        self.track_artist = ""
        self.position = 0.0
        self.duration = 0.0
        self.is_playing = False
        self.phase = 0.0
        self.animation_enabled = True

        self.setFixedHeight(38)
        self.setMinimumWidth(300)

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self._animate)
        self.animation_timer.start(50)

    def set_track(self, title, artist, duration=0.0):
        self.track_title = title
        self.track_artist = artist
        self.duration = max(0.0, float(duration))
        self.update()

    def set_position(self, position, duration=None, is_playing=None):
        self.position = max(0.0, float(position))

        if duration is not None:
            self.duration = max(0.0, float(duration))

        if is_playing is not None:
            self.is_playing = is_playing

        self.update()

    def set_animation_enabled(self, enabled):
        self.animation_enabled = bool(enabled)
        if not enabled:
            self.phase = 0.0
            self.update()

    def _animate(self):
        if self.is_playing and self.animation_enabled:
            self.phase += 0.24
            self.update()

    def _format_time(self, seconds):
        seconds = max(0, int(seconds))
        minutes, remaining = divmod(seconds, 60)
        return f"{minutes}:{remaining:02d}"

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        name = " - ".join(
            value for value in (self.track_title, self.track_artist) if value
        ) or "Esperando canción"

        name_font = QFont("Segoe UI", 9, QFont.Weight.Medium)
        painter.setFont(name_font)
        metrics = QFontMetrics(name_font)

        time_text = ""
        if self.duration > 0:
            time_text = (
                f"{self._format_time(self.position)}"
                f" / {self._format_time(self.duration)}"
            )

        painter.setPen(QColor(255, 255, 255, 185))
        wave_width = min(190, max(90, width // 3))
        name_width = max(30, width - 40)

        elided_name = metrics.elidedText(name, Qt.TextElideMode.ElideRight, name_width)
        name_rect_width = metrics.horizontalAdvance(elided_name)
        painter.drawText(
            (width - name_rect_width) // 2,
            11,
            elided_name
        )

        wave_y = 27

        time_font = QFont("Segoe UI", 8)
        painter.setFont(time_font)
        time_metrics = QFontMetrics(time_font)
        time_width = time_metrics.horizontalAdvance(time_text) if time_text else 0
        time_gap = 12
        combined_width = wave_width + (time_width + time_gap if time_text else 0)
        wave_x = (width - combined_width) // 2

        if time_text:
            painter.setPen(QColor(255, 255, 255, 125))
            painter.drawText(
                wave_x + wave_width + 12,
                31,
                time_text
            )

        progress = (
            min(1.0, max(0.0, self.position / self.duration))
            if self.duration > 0
            else 0.0
        )

        base_pen = QPen(QColor(255, 255, 255, 70), 1.2)
        progress_pen = QPen(QColor(255, 255, 255, 225), 1.8)

        segments = 42
        segment_width = wave_width / (segments - 1)
        progress_x = wave_x + wave_width * progress

        for index in range(segments - 1):
            x1 = wave_x + index * segment_width
            x2 = wave_x + (index + 1) * segment_width
            y1 = wave_y + (
                5.5 * (
                    0.55 * math.sin(
                        index * 0.62 + self.phase
                    )
                    + 0.45 * math.sin(
                        index * 1.47 - self.phase * 0.55
                    )
                )
            )
            y2 = wave_y + (
                5.5 * (
                    0.55 * math.sin(
                        (index + 1) * 0.62 + self.phase
                    )
                    + 0.45 * math.sin(
                        (index + 1) * 1.47 - self.phase * 0.55
                    )
                )
            )

            painter.setPen(
                progress_pen if x1 <= progress_x else base_pen
            )
            painter.drawLine(
                int(x1),
                int(y1),
                int(x2),
                int(y2)
            )

        painter.end()


class LyricsOverlay(QWidget):

    def __init__(self):
        super().__init__()

        self.settings = load_settings()

        self.title = ""
        self.artist = ""

        self.lyrics = ""
        self.synced_lines = []
        self.lines = []

        self.page = 0
        self.current_line = -1

        self.is_visible = False
        self.is_playing = False

        self.playback_position = 0.0
        self.playback_updated_at = time.monotonic()
        self.track_duration = 0.0

        self.target_opacity = 0.92

        # VENTANA
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_ShowWithoutActivating
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.setFixedSize(
            int(self.settings["width"]),
            int(self.settings["height"])
        )

        # LAYOUT
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(25, 10, 25, 10)
        self.layout.setSpacing(0)

        # TÍTULO
        self.song_label = QLabel()

        self.song_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.song_label.setFont(
            QFont("Segoe UI", 11, QFont.Weight.DemiBold)
        )

        self.song_label.setStyleSheet("""
            QLabel {
                color: rgba(255,255,255,220);
                background: transparent;
                border: none;
            }
        """)
        self.song_label.hide()

        # LETRAS
        self.lyrics_label = QTextBrowser()

        self.lyrics_label.setReadOnly(True)
        self.lyrics_label.setOpenLinks(False)
        self.lyrics_label.setOpenExternalLinks(False)

        self.lyrics_label.setFrameShape(
            QTextBrowser.Shape.NoFrame
        )

        self.lyrics_label.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.lyrics_label.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.lyrics_label.setStyleSheet("""
            QTextBrowser {
                color: white;
                background: transparent;
                border: none;
                padding: 0px;
            }
        """)

        self.lyrics_label.document().setDocumentMargin(2)

        self.layout.addWidget(self.song_label)
        self.layout.addWidget(self.lyrics_label)

        self.footer = WaveProgressWidget()
        self.layout.addSpacing(
            int(self.settings.get("footer_spacing", 14))
        )
        self.footer_spacing_item = self.layout.itemAt(
            self.layout.count() - 1
        )
        self.layout.addWidget(self.footer)

        self.lyric_glow = QGraphicsDropShadowEffect(self.lyrics_label)
        self.lyric_glow.setOffset(0, 0)
        self.lyric_glow.setColor(QColor(255, 255, 255, 210))

        # ANIMACIÓN DE OPACIDAD
        self.animation = QPropertyAnimation(
            self,
            b"windowOpacity"
        )

        self.animation.setDuration(350)

        self.animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

        self.animation.finished.connect(
            self._on_animation_finished
        )

        # ANIMACIÓN DE SCROLL
        self.scroll_animation = QPropertyAnimation(
            self.lyrics_label.verticalScrollBar(),
            b"value"
        )

        self.scroll_animation.setDuration(450)

        self.scroll_animation.setEasingCurve(
            QEasingCurve.Type.InOutCubic
        )

        # TIMER
        self.sync_timer = QTimer(self)

        self.sync_timer.timeout.connect(
            self.update_synced_lyrics
        )

        self.sync_timer.start(100)

        self.apply_settings()
        self.restore_position()

        self.hide()

    # MONITOR

    def get_target_screen(self):
        screens = QApplication.screens()

        if not screens:
            return None

        monitor = int(self.settings.get("monitor", 0))

        if monitor < 0 or monitor >= len(screens):
            monitor = 0

        return screens[monitor]

    # CONFIGURACIÓN

    def apply_settings(self):
        opacity = float(self.settings["opacity"])
        font_size = int(self.settings["font_size"])

        self.setFixedSize(
            int(self.settings["width"]),
            int(self.settings["height"])
        )

        self.lyrics_label.setFont(
            QFont("Segoe UI", font_size, QFont.Weight.Medium)
        )

        self.settings["show_scrollbar"] = False
        self.footer.setVisible(
            bool(self.settings.get("show_track_footer", True))
        )
        self.footer.set_animation_enabled(
            bool(self.settings.get("wave_animation", True))
        )
        self.update_footer_spacing()
        self.update_lyric_effect()

        self.target_opacity = max(
            0.2,
            min(1.0, opacity)
        )
        self.lyrics_label.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.lyrics_label.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.update_display()

        if self.isVisible():
            self.setWindowOpacity(self.target_opacity)

    def update_footer_spacing(self):
        spacing = max(
            0,
            int(self.settings.get("footer_spacing", 14))
        )

        if hasattr(self, "footer_spacing_item"):
            self.footer_spacing_item.changeSize(
                0,
                spacing,
                QSizePolicy.Policy.Fixed,
                QSizePolicy.Policy.Fixed
            )

            self.layout.invalidate()

    def update_lyric_effect(self):
        effect = str(
            self.settings.get("lyric_effect", "glow")
        ).lower()

        if effect == "glow":
            radius = max(
                4,
                int(self.settings.get("glow_radius", 18))
            )
            self.lyric_glow.setBlurRadius(radius)
            self.lyric_glow.setColor(QColor(255, 255, 255, 220))
            self.lyric_glow.setEnabled(True)
            self.lyrics_label.setGraphicsEffect(self.lyric_glow)
        else:
            self.lyric_glow.setEnabled(False)

    # POSICIÓN

    def restore_position(self):
        screen = self.get_target_screen()

        if not screen:
            return

        geometry = screen.availableGeometry()

        x = self.settings["position_x"]

        if x is None:
            x = geometry.x() + (
                geometry.width() - self.width()
            ) // 2

        y = geometry.y() + int(self.settings["position_y"])

        self.move(int(x), int(y))

    def save_position(self):
        screen = self.get_target_screen()

        if not screen:
            return

        geometry = screen.availableGeometry()

        self.settings["position_x"] = self.x()
        self.settings["position_y"] = self.y() - geometry.y()

        save_settings(self.settings)

    # CANCIONES

    def set_song(self, title, artist, lyrics_data):
        lyrics_data = lyrics_data or {}

        self.title = title
        self.artist = artist

        self.lyrics = lyrics_data.get("plain", "")
        self.synced_lines = lyrics_data.get("synced", [])

        self.lines = self.lyrics.splitlines()

        self.page = 0
        self.current_line = -1

        self.playback_position = 0.0
        self.playback_updated_at = time.monotonic()

        self.song_label.setText(f"{title}  •  {artist}")
        self.footer.set_track(title, artist, self.track_duration)

        self.scroll_animation.stop()
        self.lyrics_label.verticalScrollBar().setValue(0)

        self.update_display()

        if self.synced_lines:
            self.update_synced_lyrics()

    # SPOTIFY

    def set_playback_position(self, progress_ms, is_playing):
        self.playback_position = progress_ms / 1000.0
        self.playback_updated_at = time.monotonic()

        self.is_playing = is_playing
        self.footer.set_position(
            self.playback_position,
            self.track_duration,
            is_playing
        )

        if is_playing:
            self.update_synced_lyrics()

    def set_track_duration(self, duration_ms):
        self.track_duration = max(0.0, float(duration_ms) / 1000.0)
        self.footer.set_track(
            self.title,
            self.artist,
            self.track_duration
        )

    # SINCRONIZACIÓN

    def update_synced_lyrics(self):
        if not self.synced_lines or not self.is_playing:
            return

        elapsed = (
            self.playback_position
            + time.monotonic()
            - self.playback_updated_at
        )

        current = -1

        for index, line in enumerate(self.synced_lines):
            if line["time"] <= elapsed:
                current = index
            else:
                break

        if current == self.current_line:
            return

        self.current_line = current

        if current < 0:
            return

        self.render_synced_lyrics()

    # RENDERIZADO

    def render_synced_lyrics(self):
        start = max(0, self.current_line - 1)
        end = start + 3
        visible_lines = list(self.synced_lines[start:end])

        if len(visible_lines) < 3:
            visible_lines.extend([{"text": ""}] * (3 - len(visible_lines)))

        parts = []
        for offset, line in enumerate(visible_lines):
            index = start + offset
            text = escape(line.get("text", "") or "")

            if index == self.current_line:
                opacity = "1.0"
                weight = "bold"
                size = "112%"
                effect = str(
                    self.settings.get("lyric_effect", "glow")
                ).lower()
                text_shadow = (
                    "text-shadow: 0 0 8px rgba(255,255,255,0.72);"
                    if effect == "glow"
                    else ""
                )
            elif index < self.current_line:
                opacity = "0.28"
                weight = "normal"
                size = "100%"
                text_shadow = ""
            else:
                opacity = "0.42"
                weight = "normal"
                size = "100%"
                text_shadow = ""

            parts.append(
                f'<p style="color: rgba(255,255,255,{opacity}); '
                f'font-weight: {weight}; font-size: {size}; '
                f'{text_shadow} '
                f'margin: 2px 0; line-height: 1.2; '
                f'text-align: center;">'
                f'{text or "&nbsp;"}'
                f'</p>'
            )

        html = f"""
        <html>
        <body style="
            background: transparent;
            font-family: Segoe UI;
            text-align: center;
        ">
            {''.join(parts)}
        </body>
        </html>
        """

        self.lyrics_label.setHtml(html)

        QTimer.singleShot(
            0,
            self.scroll_to_current_line
        )

    # AUTOSCROLL

    def scroll_to_current_line(self):
        if not self.synced_lines or self.current_line < 0:
            return

        document = self.lyrics_label.document()

        block = document.begin()
        current_block = None
        index = 0

        while block.isValid():
            if index == self.current_line:
                current_block = block
                break

            block = block.next()
            index += 1

        if current_block is None:
            return

        layout = document.documentLayout()

        block_rect = layout.blockBoundingRect(current_block)

        target_y = int(block_rect.center().y())

        viewport_height = self.lyrics_label.viewport().height()

        target_scroll = int(
            target_y - viewport_height / 2
        )

        scrollbar = self.lyrics_label.verticalScrollBar()

        target_scroll = max(
            scrollbar.minimum(),
            min(target_scroll, scrollbar.maximum())
        )

        self.scroll_animation.stop()

        self.scroll_animation.setStartValue(scrollbar.value())
        self.scroll_animation.setEndValue(target_scroll)

        self.scroll_animation.start()

    # VISUALIZACIÓN

    def update_display(self):
        if not hasattr(self, "lyrics_label"):
            return

        if self.synced_lines:
            self.render_synced_lyrics()
            return

        start = self.page * LINES_PER_PAGE
        displayed = self.lines[start:start + LINES_PER_PAGE]

        if len(displayed) < LINES_PER_PAGE:
            displayed.extend([""] * (LINES_PER_PAGE - len(displayed)))

        if not self.lines:
            displayed = ["No se encontraron letras.", "", ""]

        parts = []
        for offset, text in enumerate(displayed):
            opacity = "1.0" if offset == 1 else ("0.28" if offset == 0 else "0.42")
            weight = "bold" if offset == 1 else "normal"
            effect = str(
                self.settings.get("lyric_effect", "glow")
            ).lower()
            text_shadow = (
                "text-shadow: 0 0 8px rgba(255,255,255,0.72);"
                if offset == 1 and effect == "glow"
                else ""
            )
            parts.append(
                f'<p style="color: rgba(255,255,255,{opacity}); '
                f'font-weight: {weight}; font-size: 100%; '
                f'{text_shadow} '
                f'margin: 2px 0; line-height: 1.2; '
                f'text-align: center;">'
                f'{escape(text) or "&nbsp;"}'
                f'</p>'
            )

        self.lyrics_label.setHtml(
            "<html><body style='background: transparent; "
            "font-family: Segoe UI;'>" + "".join(parts) + "</body></html>"
        )

    # MOSTRAR

    def show_lyrics(self):
        if not self.lyrics and not self.synced_lines:
            return

        self.restore_position()
        self.is_visible = True

        self.animation.stop()

        if self.settings["animation"]:
            self.setWindowOpacity(0)
            self.show()

            self.animation.setStartValue(0)
            self.animation.setEndValue(self.target_opacity)

            self.animation.start()
        else:
            self.setWindowOpacity(self.target_opacity)
            self.show()

    # OCULTAR

    def hide_overlay(self):
        self.is_visible = False

        if not self.isVisible():
            return

        self.animation.stop()

        if self.settings["animation"]:
            self.animation.setStartValue(self.windowOpacity())
            self.animation.setEndValue(0)

            self.animation.start()
        else:
            self.hide()

    def _on_animation_finished(self):
        if (
            not self.is_visible
            and self.windowOpacity() <= 0.01
        ):
            self.hide()

    # PAGINACIÓN

    def next_page(self):
        if self.synced_lines:
            return

        max_page = max(
            0,
            (len(self.lines) - 1) // LINES_PER_PAGE
        )

        self.page = min(self.page + 1, max_page)

        self.update_display()

    def previous_page(self):
        if self.synced_lines:
            return

        self.page = max(0, self.page - 1)

        self.update_display()

    # FUENTE

    def change_font_size(self, amount):
        self.settings["font_size"] = max(
            10,
            min(40, int(self.settings["font_size"]) + amount)
        )

        self.apply_settings()
        save_settings(self.settings)

    # OPACIDAD

    def change_opacity(self, amount):
        self.settings["opacity"] = max(
            0.2,
            min(
                1.0,
                round(float(self.settings["opacity"]) + amount, 2)
            )
        )

        self.target_opacity = self.settings["opacity"]

        if self.isVisible():
            self.setWindowOpacity(self.target_opacity)

        save_settings(self.settings)

    # ANCHO

    def resize_overlay(self, amount):
        self.settings["width"] = max(
            400,
            min(1800, int(self.settings["width"]) + amount)
        )

        self.apply_settings()
        self.restore_position()

        save_settings(self.settings)

    # MOVIMIENTO

    def move_overlay(self, dx, dy):
        screen = self.get_target_screen()

        if not screen:
            return

        bounds = screen.availableGeometry()

        x = max(
            bounds.left(),
            min(
                bounds.right() - self.width() + 1,
                self.x() + dx
            )
        )

        y = max(
            bounds.top(),
            min(
                bounds.bottom() - self.height() + 1,
                self.y() + dy
            )
        )

        self.move(x, y)
        self.save_position()

    # CIERRE

    def closeEvent(self, event):
        self.sync_timer.stop()
        self.animation.stop()
        self.scroll_animation.stop()

        save_settings(self.settings)

        super().closeEvent(event)