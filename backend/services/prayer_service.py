"""Service jadwal sholat untuk backend (API Aladhan)."""

from datetime import datetime

import requests
from backend.utils.constants import (
    API_PRAYER_TIMES,
    ALADHAN_METHOD_IDS,
    DEFAULT_CALC_METHOD,
)


def _tanggal_aladhan(tanggal: str | None) -> str | None:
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

        `metode` dapat berupa kunci string (mis. "kemenag") atau ID angka
        Aladhan; akan diubah ke ID Aladhan lewat ALADHAN_METHOD_IDS.
        """
        method_id = ALADHAN_METHOD_IDS.get(metode, ALADHAN_METHOD_IDS[DEFAULT_CALC_METHOD])
        params = {"latitude": latitude, "longitude": longitude, "method": method_id}
        url = API_PRAYER_TIMES
        tgl = _tanggal_aladhan(tanggal)
        if tgl:
            # Tanggal sebagai bagian path sesuai dokumentasi Aladhan:
            # /v1/timings/DD-MM-YYYY
            url = f"{API_PRAYER_TIMES}/{tgl}"
        try:
            resp = requests.get(url, params=params, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != 200:
                return None
            timings = data["data"]["timings"]
            meta = data.get("data", {}).get("meta", {}) or {}
            zona_waktu = meta.get("timezone") or _zona_waktu_dari_koordinat(latitude, longitude)
            return {
                "subuh": timings.get("Fajr"),
                "dzuhur": timings.get("Dhuhr"),
                "ashar": timings.get("Asr"),
                "maghrib": timings.get("Maghrib"),
                "isya": timings.get("Isha"),
                "zona_waktu": zona_waktu,
            }
        except Exception:
            return None


def _zona_waktu_dari_koordinat(latitude, longitude):
    """Estimasi zona waktu Indonesia dari koordinat (fallback bila Aladhan tidak mengembalikan meta)."""
    try:
        lon = float(longitude)
    except (TypeError, ValueError):
        return "Asia/Jakarta"
    # Indonesia: WIB (+7), WITA (+8), WIT (+9)
    if lon >= 120:
        return "Asia/Jayapura"
    if lon >= 105:
        return "Asia/Makassar"
    return "Asia/Jakarta"
