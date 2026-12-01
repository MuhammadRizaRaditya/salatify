"""Service data Al-Qur'an (surah) via API equran.id (publik, legal)."""

import requests
from utils.constants import API_QURAN_SURAH


class QuranService:
    def __init__(self, timeout=15):
        self.timeout = timeout

    def daftar_surah(self):
        """Mengembalikan list surah dari API, atau None jika gagal."""
        try:
            resp = requests.get(API_QURAN_SURAH, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
            # equran.id memakai "code"/"message"; jangan mensyaratkan kunci "status".
            if data.get("status") is False:
                return None
            hasil = data.get("data")
            return hasil if isinstance(hasil, list) and hasil else None
        except Exception:
            return None
