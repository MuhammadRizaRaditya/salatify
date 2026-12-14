"""View Arah Kiblat (kompas digital Kivy/KivyMD).

Menampilkan kompas yang jarumnya (merah, dengan ikon Ka'bah) selalu menunjuk
arah kiblat dari Utara. Seluruh dial (cincin, skala derajat, label N/E/S/W,
jarum, ekor, ikon Ka'bah) berputar berlawanan arah hadap perangkat sehingga N
selalu menunjuk utara sebenarnya.
"""

import math
from kivy.uix.screenmanager import Screen
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import PushMatrix, PopMatrix, Rotate
from kivy.graphics import Color, Line, Ellipse, Rectangle
from kivy.animation import Animation
from kivy.clock import Clock
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.snackbar import MDSnackbar as Snackbar
from utils.constants import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_ACCENT, COLOR_TEXT, COLOR_BACKGROUND
)


def _rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (alpha,)


class QiblaScreen(Screen):
    def __init__(self, qibla_controller, location_service, compass_service, **kwargs):
        super().__init__(**kwargs)
        self.name = "qibla"
        self.ctrl = qibla_controller
        self.loc = location_service
        self.compass = compass_service
        self.derajat = 0.0          # bearing kiblat dari Utara (derajat)
        self.heading = 0.0          # arah hadap perangkat relatif Utara (derajat)
        self._dial_angle = 0.0      # sudut putar dial (Kivy, berlawanan jarum jam)
        self._needle_angle = 0.0    # sudut putar jarum dalam dial
        self._rot_dial = None
        self._rot_needle = None
        self._center = (0, 0)
        self._radius = 0
        self._cardinal = None
        self._build_ui()

    # ------------------------------------------------------------------ UI ---

    def _build_ui(self):
        self.root = MDBoxLayout(orientation="vertical")
        self.root.md_bg_color = COLOR_BACKGROUND
        self.add_widget(self.root)

    def on_enter(self, *args):
        self.root.clear_widgets()
        self._render()
        self.loc.on_location = self._on_location
        self.loc.on_status = self._on_status
        self.loc.start()
        self.compass.on_compass = self._on_compass
        self.compass.on_status = self._on_status
        self.compass.start()

    def on_leave(self, *args):
        self.loc.stop()
        self.compass.stop()

    def _render(self):
        box = MDBoxLayout(orientation="vertical", spacing="15dp", padding="20dp")
        box.md_bg_color = COLOR_BACKGROUND

        title = MDLabel(text="Arah Kiblat", halign="left",
                        theme_text_color="Custom", text_color=COLOR_PRIMARY,
                        font_style="Headline", bold=True,
                        size_hint_y=None, height="40dp")

        card = MDCard(size_hint_y=None, height="320dp", padding="10dp",
                      radius=[24, 24, 24, 24])
        card.md_bg_color = "#FFFFFF"

        # Kontainer kompas: gambar dial di kanvas ini.
        self.compass_widget = FloatLayout(size_hint=(1, 1))
        self.compass_widget.bind(size=self._redraw, pos=self._redraw)
        card.add_widget(self.compass_widget)

        # Label derajat dan arah (tetap dibaca seperti sebelumnya).
        info = MDBoxLayout(orientation="vertical", spacing="4dp",
                           size_hint_y=None, height="70dp", padding=["10dp", 0, "10dp", 0])
        self.lbl_derajat = MDLabel(text="0°", halign="center",
                                   theme_text_color="Custom", text_color=COLOR_PRIMARY,
                                   font_style="Headline", bold=True,
                                   size_hint_y=None, height="40dp")
        self.lbl_arah = MDLabel(text="--", halign="center",
                                theme_text_color="Custom", text_color=COLOR_TEXT,
                                font_style="Subtitle1", bold=True,
                                size_hint_y=None, height="24dp")
        info.add_widget(self.lbl_derajat)
        info.add_widget(self.lbl_arah)

        self.lbl_status = MDLabel(text="Menunggu lokasi...", halign="center",
                                  theme_text_color="Custom", text_color=COLOR_SECONDARY,
                                  font_style="Caption", size_hint_y=None, height="24dp")

        btn_kalibrasi = MDButton(MDButtonText(text="Kalibrasi Kompas"), style="filled",
                                 size_hint_y=None, height="44dp")
        btn_kalibrasi.bind(on_press=self._kalibrasi)

        # Label arah mata angin (N merah), disimpan untuk diposisi ulang saat
        # dial berputar (N selalu menunjuk utara).
        cx, cy = self._center
        r = self._radius * 0.72 if self._radius else 0
        self.lbl_n = MDLabel(text="N", halign="center", theme_text_color="Custom",
                             text_color=COLOR_PRIMARY, bold=True, font_size="20sp",
                             pos=(cx - 10, cy + r - 14), size=(20, 20))
        self.lbl_e = MDLabel(text="E", halign="center", theme_text_color="Custom",
                             text_color=COLOR_TEXT, bold=True, font_size="16sp",
                             pos=(cx + r - 10, cy - 10), size=(20, 20))
        self.lbl_s = MDLabel(text="S", halign="center", theme_text_color="Custom",
                             text_color=COLOR_TEXT, bold=True, font_size="16sp",
                             pos=(cx - 10, cy - r - 6), size=(20, 20))
        self.lbl_w = MDLabel(text="W", halign="center", theme_text_color="Custom",
                             text_color=COLOR_TEXT, bold=True, font_size="16sp",
                             pos=(cx - r - 10, cy - 10), size=(20, 20))
        self._cardinal = (self.lbl_n, self.lbl_e, self.lbl_s, self.lbl_w)

        box.add_widget(title)
        box.add_widget(card)
        box.add_widget(info)
        box.add_widget(self.lbl_status)
        box.add_widget(btn_kalibrasi)
        self.root.add_widget(box)

    def _reposition_cardinal(self):
        """Posisi ulang label N/E/S/W searah putaran dial sehingga N selalu
        menunjuk utara sebenarnya (berdasarkan self.heading)."""
        if self._cardinal is None or self._radius <= 0:
            return
        cx, cy = self._center
        r = self._radius * 0.72
        h = math.radians(self.heading % 360.0)
        positions = {
            self.lbl_n: (math.pi / 2 + h),
            self.lbl_e: (0.0 + h),
            self.lbl_s: (3 * math.pi / 2 + h),
            self.lbl_w: (math.pi + h),
        }
        for lbl, ang in positions.items():
            x = cx + math.cos(ang) * r - lbl.width / 2
            y = cy + math.sin(ang) * r - lbl.height / 2
            lbl.pos = (x, y)

    # ----------------------------------------------------------------- canvas ---

    def _redraw(self, *args):
        w = self.compass_widget.width
        h = self.compass_widget.height
        if w <= 0 or h <= 0:
            return
        cx, cy = w / 2.0, h / 2.0
        self._center = (cx, cy)
        self._radius = min(w, h) / 2.0 * 0.80

        self.compass_widget.canvas.clear()
        with self.compass_widget.canvas:
            # Grup dial: berputar searah/berlawanan hadap perangkat.
            PushMatrix()
            self._rot_dial = Rotate(angle=self._dial_angle, origin=(cx, cy))

            # Cincin luar (putih) dan garis lingkaran.
            Color(1, 1, 1, 1)
            Line(circle=(cx, cy, self._radius), width=2.5)
            Color(*_rgba(COLOR_PRIMARY, 0.15))
            Line(circle=(cx, cy, self._radius * 0.94), width=1.2)

            # Tick mark setiap 2°, tebal tiap 10°.
            for a in range(0, 360, 2):
                major = (a % 10 == 0)
                r_in = self._radius * (0.80 if major else 0.90)
                r_out = self._radius
                x1 = cx + math.cos(math.radians(a)) * r_in
                y1 = cy + math.sin(math.radians(a)) * r_in
                x2 = cx + math.cos(math.radians(a)) * r_out
                y2 = cy + math.sin(math.radians(a)) * r_out
                Color(*_rgba(COLOR_TEXT, 0.55 if major else 0.30))
                Line(points=[x1, y1, x2, y2], width=(1.8 if major else 0.9))

            # Ikon Ka'bah (persegi hitam + pita emas), berputar bersama dial.
            k_size = self._radius * 0.16
            k_cx = cx
            k_cy = cy + self._radius * 0.05
            Color(0, 0, 0, 1)
            Rectangle(pos=(k_cx - k_size / 2, k_cy - k_size / 2), size=(k_size, k_size))
            Color(*_rgba(COLOR_ACCENT))  # pita emas
            ribbon_h = k_size * 0.22
            Rectangle(pos=(k_cx - k_size / 2, k_cy - ribbon_h / 2),
                      size=(k_size, ribbon_h))

            # Pusat kompas.
            Color(1, 1, 1, 1)
            Ellipse(pos=(cx - 7, cy - 7), size=(14, 14))
            Color(*_rgba(COLOR_PRIMARY))
            Ellipse(pos=(cx - 5, cy - 5), size=(10, 10))

            # Sub-grup jarum: putaran tambahan sebesar bearing kiblat.
            PushMatrix()
            self._rot_needle = Rotate(angle=self._needle_angle, origin=(cx, cy))

            # Ekor putih (mengarah ke bawah dari pusat).
            tail_l = self._radius * 0.34
            Color(1, 1, 1, 1)
            Line(points=[cx, cy, cx, cy - tail_l], width=4, cap="round")

            # Jarum merah (mengarah ke atas dari pusat).
            needle_l = self._radius * 0.72
            Color(*_rgba(COLOR_ACCENT))
            Line(points=[cx, cy, cx, cy + needle_l], width=4.5, cap="round")

            # Kepala jarum (lingkaran merah di ujung).
            Color(*_rgba(COLOR_PRIMARY))
            Ellipse(pos=(cx - 8, cy + needle_l - 8), size=(16, 16))

            PopMatrix()
            PopMatrix()

        self._reposition_cardinal()

    # ----------------------------------------------------------- rotasi ------

    @staticmethod
    def _shortest(current, target):
        """Sesuaikan target agar animasi mengambil jalur terpendek (tidak mundur)."""
        diff = (target - current) % 360.0
        if diff > 180.0:
            diff -= 360.0
        return current + diff

    def _putar(self):
        if self._rot_dial is None or self._rot_needle is None:
            return
        # Dial berputar searah hadap perangkat (Kivy berlawanan jarum jam) agar
        # N dial selalu menunjuk utara sebenarnya.
        target_dial = self.heading % 360.0
        # Jarum putar searah jarum jam sebesar bearing kiblat -> Kivy negatif.
        target_needle = (-self.derajat) % 360.0

        target_dial = self._shortest(self._dial_angle, target_dial)
        target_needle = self._shortest(self._needle_angle, target_needle)

        Animation.cancel_all(self._rot_dial, "angle")
        Animation.cancel_all(self._rot_needle, "angle")
        Animation(angle=target_dial, d=0.35, t="out_quart").start(self._rot_dial)
        Animation(angle=target_needle, d=0.35, t="out_quart").start(self._rot_needle)
        self._dial_angle = target_dial
        self._needle_angle = target_needle
        self._reposition_cardinal()

    # ----------------------------------------------------------- update -----

    def _on_location(self, loc):
        Clock.schedule_once(lambda dt: self.update_location(
            loc.get("lat"), loc.get("lon")))

    def _on_compass(self, bearing):
        Clock.schedule_once(lambda dt: self.update_compass(bearing))

    def _on_status(self, message):
        Clock.schedule_once(lambda dt: self.set_status(message))

    def update_location(self, lat, lon):
        if lat and lon:
            derajat = self.ctrl.hitung_bearing(lat, lon)
            if derajat is not None:
                self.derajat = float(derajat)
                self.lbl_derajat.text = f"{derajat}°"
                self.lbl_arah.text = self.ctrl.arah_teks(derajat)
                self.lbl_status.text = f"Lokasi: {float(lat):.4f}, {float(lon):.4f}"
                self._putar()

    def update_compass(self, bearing):
        self.heading = float(bearing) % 360.0
        self.lbl_status.text = f"Kompas: {self.heading:.0f}°"
        self._putar()

    def set_status(self, message):
        self.lbl_status.text = message

    # ------------------------------------------------------------------ aksi ---

    def _kalibrasi(self, *args):
        self.compass.start()
        Snackbar(text="Putar perangkat dalam pola 8 untuk kalibrasi kompas.").open()
