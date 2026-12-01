"""Cek sumber audio dan API Al-Qur'an dari komputer Anda.

Jalankan dari folder utama proyek:
    python scripts/cek_audio.py

Hasil: OK / GAGAL untuk tiap sumber. Urutkan ulang atau ganti isi AUDIO_SOURCES di
utils/quran_data.py berdasarkan hasil ini (sumber yang OK paling atas).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests  # noqa: E402

from utils.quran_data import AUDIO_SOURCES, SURAH_DATA, kandidat_audio  # noqa: E402

UJI_SURAH = [1, 112]


def cek_audio(url: str) -> str:
    try:
        r = requests.get(url, stream=True, timeout=(10, 20), headers={"Range": "bytes=0-2047"})
        ctype = r.headers.get("Content-Type", "-")
        potongan = next(r.iter_content(2048), b"")
        r.close()
        if r.status_code in (200, 206) and not ctype.lower().startswith("text/") and len(potongan) > 0:
            return f"OK     (HTTP {r.status_code}, {ctype})"
        return f"GAGAL  (HTTP {r.status_code}, {ctype})"
    except Exception as exc:
        return f"GAGAL  ({type(exc).__name__}: {exc})"


def cek_api(url: str) -> str:
    try:
        r = requests.get(url, timeout=15)
        return f"HTTP {r.status_code}, {len(r.content)} byte, {r.headers.get('Content-Type', '-')}"
    except Exception as exc:
        return f"GAGAL ({type(exc).__name__}: {exc})"


if __name__ == "__main__":
    print(f"Data lokal: {len(SURAH_DATA)} surah, {sum(s[4] for s in SURAH_DATA)} ayat\n")
    print("== Sumber audio (diuji untuk surah 1 dan 112) ==")
    for i, templ in enumerate(AUDIO_SOURCES, 1):
        print(f"{i}. {templ}")
        for n in UJI_SURAH:
            print(f"   surah {n:>3}: {cek_audio(templ.format(n=n, n3=f'{n:03d}'))}")
    print("\n== API equran.id (pembanding) ==")
    for u in ["https://equran.id/api/v2/surat", "https://equran.id/api/v2/surat/1", "https://equran.id/api/v2/surah"]:
        print(f"{u}\n   {cek_api(u)}")
    print("\nSumber yang berstatus OK dapat dipakai. Bila semuanya GAGAL, periksa koneksi internet.")
