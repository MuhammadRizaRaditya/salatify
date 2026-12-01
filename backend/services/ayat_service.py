"""Layanan ayat Al-Qur'an: ambil dari equran.id lalu simpan cache di disk.

Isi Al-Qur'an tidak berubah, jadi hasil yang sudah diambil disimpan dan dipakai ulang.
Dengan begitu halaman baca tetap bisa dibuka saat equran.id sedang bermasalah atau
saat demo tanpa internet (untuk surah yang sudah pernah dibuka).
"""

from __future__ import annotations

import json
import os
import tempfile

import requests

from backend.utils.constants import API_QURAN_SURAH

# Kunci qari pada data audio equran.id: 05 = Misyari Rasyid Al-Afasi (sama dengan audio surah).
QARI_DEFAULT = os.getenv("SALATIFY_QARI", "05")


class AyatTidakTersedia(Exception):
    """Ayat tidak dapat diambil dari cache maupun dari equran.id."""


def _dir_cache() -> str:
    default = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache")
    path = os.getenv("SALATIFY_CACHE_DIR", default)
    os.makedirs(path, exist_ok=True)
    return path


def _path_cache(nomor: int) -> str:
    return os.path.join(_dir_cache(), f"ayat_{int(nomor):03d}.json")


def _normalisasi(data_surah: dict) -> list:
    ayat_mentah = data_surah.get("ayat")
    if not isinstance(ayat_mentah, list) or not ayat_mentah:
        raise AyatTidakTersedia("Data ayat tidak ditemukan pada respons equran.id.")
    hasil = []
    for a in ayat_mentah:
        audio = a.get("audio") or {}
        url = audio.get(QARI_DEFAULT) or (next(iter(audio.values())) if audio else None)
        hasil.append({
            "nomor": a.get("nomorAyat"),
            "arab": a.get("teksArab", ""),
            "latin": (a.get("teksLatin") or "").strip(),
            "terjemahan": a.get("teksIndonesia", ""),
            "audio": url,
        })
    return hasil


def _simpan_cache(nomor: int, ayat: list) -> None:
    try:
        fd, tmp = tempfile.mkstemp(dir=_dir_cache(), suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(ayat, f, ensure_ascii=False)
        os.replace(tmp, _path_cache(nomor))  # tulis atomik: tidak ada file setengah jadi
    except Exception:
        pass  # cache gagal ditulis tidak boleh menggagalkan permintaan


def ambil_ayat(nomor: int) -> list:
    """Daftar ayat satu surah: [{nomor, arab, latin, terjemahan, audio}]."""
    nomor = int(nomor)
    path = _path_cache(nomor)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                cache = json.load(f)
            if isinstance(cache, list) and cache:
                return cache
        except Exception:
            pass  # cache rusak -> ambil ulang

    try:
        resp = requests.get(f"{API_QURAN_SURAH}/{nomor}", timeout=15)
        resp.raise_for_status()
        ayat = _normalisasi((resp.json() or {}).get("data") or {})
    except AyatTidakTersedia:
        raise
    except Exception as exc:
        raise AyatTidakTersedia(
            "Ayat belum dapat dimuat. Periksa koneksi internet lalu coba lagi."
        ) from exc

    _simpan_cache(nomor, ayat)
    return ayat
