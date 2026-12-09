"""Controller arah kiblat: hitung bearing dari lokasi pengguna ke Ka'bah."""

import math
from services.qibla_service import QiblaService


class QiblaController:
    def __init__(self):
        self.service = QiblaService()

    def hitung_bearing(self, lat_user, lon_user):
        return self.service.bearing_kiblat(lat_user, lon_user)

    def arah_teks(self, derajat):
        if derajat is None:
            return "--"
        ARAH_16 = [
            "Utara", "Utara-Timur Laut", "Timur Laut", "Timur-Timur Laut",
            "Timur", "Timur-Daya", "Daya", "Daya-Timur",
            "Selatan", "Barat-Daya", "Barat", "Barat-Barat Daya",
            "Barat Laut", "Barat-Barat Laut", "Utara-Barat Laut", "Utara-Nbarat Laut",
        ]
        index = round(derajat / 22.5) % 16
        return ARAH_16[index]
