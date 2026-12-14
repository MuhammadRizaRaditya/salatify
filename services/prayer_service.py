"""Service jadwal sholat melalui API Aladhan (sumber publik, terpercaya)."""

import requests
from utils.constants import API_PRAYER_TIMES, DEFAULT_CALC_METHOD

# Kode metode perhitungan yang valid untuk Aladhan API v1 (lihat /v1/methods).
# mwml di-label "Kementerian Agama RI" di project ini = KEMENAG (id 20).
METHOD_ALADHAN = {
    "mwml": "20",   # KEMENAG - Kementerian Agama Republik Indonesia (default)
    "isna": "2",    # ISNA - Islamic Society of North America
    "makkah": "4",  # MAKKAH - Umm Al-Qura University
    "karachi": "1", # KARACHI - University of Islamic Sciences
    "tehran": "7",  # TEHRAN - Institute of Geophysics
}


class PrayerService:
    def __init__(self, timeout=15):
        self.timeout = timeout

    def get_timings(self, latitude, longitude, metode=DEFAULT_CALC_METHOD, tanggal=None):
        """Mengembalikan dict jadwal sholat atau None jika gagal."""
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "method": METHOD_ALADHAN.get(metode, metode),
        }
        if tanggal:
            params["date"] = tanggal  # Aladhan mengharapkan DD-MM-YYYY
        try:
            resp = requests.get(API_PRAYER_TIMES, params=params, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != 200:
                return None
            timings = data["data"]["timings"]
            return {
                "subuh": timings.get("Fajr"),
                "dzuhur": timings.get("Dhuhr"),
                "ashar": timings.get("Asr"),
                "maghrib": timings.get("Maghrib"),
                "isya": timings.get("Isha"),
            }
        except Exception:
            return None
