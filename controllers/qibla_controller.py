"""Controller arah kiblat: hitung bearing dari lokasi pengguna ke Ka'bah."""

import math
from services.qibla_service import QiblaService

# Koordinat Ka'bah (dikonstanta di utils.constants, diimpor untuk referensi lokal)
from utils.constants import KAABAH_LATITUDE, KAABAH_LONGITUDE  # noqa: F401


class QiblaController:
    def __init__(self):
        self.service = QiblaService()

    def hitung_bearing(self, lat_user, lon_user):
        return self.service.bearing_kiblat(lat_user, lon_user)

    def arah_teks(self, derajat):
        if derajat is None:
            return "--"
        arah = ["Utara", "Timur Laut", "Timur", "Tenggara",
                "Selatan", "Barat Daya", "Barat", "Barat Laut"]
        index = int(((derajat + 22.5) % 360) / 45)
        return arah[index]

    # --- Logika rotasi dial kompas (murni, mudah diuji) ---

    @staticmethod
    def normalisasi_sudut(sudut):
        """Normalisasi sudut ke rentang -180..180 derajat (jalur terpendek)."""
        sudut = sudut % 360.0
        if sudut > 180.0:
            sudut -= 360.0
        return sudut

    @staticmethod
    def sudut_putar_dial(bearing_kiblat, heading_perangkat):
        """
        Hitung sudut putar dial kompas agar jarum selalu menunjuk kiblat
        dari utara sebenarnya, tanpa putaran mundur saat melewati 0/360.

        bearing_kiblat: arah kiblat dari Utara (derajat, searah jarum jam)
        heading_perangkat: arah hadap perangkat relatif Utara (derajat)
        """
        # Dial berputar berlawanan arah hadap perangkat agar N dial selalu Utara.
        # Jarum kiblat berada di dalam dial, diputar sejauh bearing dari Utara.
        # Sudut bersih jarum relatif arah hadap = bearing_kiblat - heading_perangkat.
        return QiblaController.normalisasi_sudut(bearing_kiblat - heading_perangkat)

