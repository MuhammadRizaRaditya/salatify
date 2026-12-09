"""Service jadwal sholat melalui API Aladhan (sumber publik, terpercaya)."""

from datetime import datetime

import requests
from utils.constants import API_PRAYER_TIMES, ALADHAN_METHOD_IDS, DEFAULT_CALC_METHOD, metode_ke_id


def _tanggal_aladhan(tanggal):
    """Ubah tanggal YYYY-MM-DD menjadi DD-MM-YYYY yang digunakan Aladhan."""
    if not tanggal:
        return None
    try:
        return datetime.strptime(tanggal, "%Y-%m-%d").strftime("%d-%m-%Y")
    except ValueError:
        return tanggal


class PrayerService:
    def __init__(self, timeout=15):
        self.timeout = timeout

    def get_timings(self, latitude, longitude, metode=DEFAULT_CALC_METHOD, tanggal=None):
        """Mengembalikan dict jadwal sholat atau None jika gagal.

        `metode` diubah ke ID Aladhan lewat ALADHAN_METHOD_IDS dan tanggal
        dikirim sebagai DD-MM-URL dalam path sesuai dokumentasi Aladhan.
        """
        method_id = metode_ke_id(metode)
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "method": method_id,
        }
        url = API_PRAYER_TIMES
        tgl = _tanggal_aladhan(tanggal)
        if tgl:
            url = f"{API_PRAYER_TIMES}/{tgl}"
        try:
            resp = requests.get(url, params=params, timeout=self.timeout)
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
