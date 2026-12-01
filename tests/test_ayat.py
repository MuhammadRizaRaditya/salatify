"""Test layanan ayat (equran.id) dan endpoint /quran/surah/{n}/ayat tanpa jaringan asli."""

import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SALATIFY_ENV", "development")

import requests
from fastapi import HTTPException

from backend.services import ayat_service
from backend.services.ayat_service import AyatTidakTersedia, ambil_ayat

# Bentuk data mengikuti respons asli equran.id v2 (surat/1).
RESPONS_ALFATIHAH = {
    "code": 200,
    "message": "Berhasil",
    "data": {
        "nomor": 1,
        "namaLatin": "Al-Fatihah",
        "ayat": [
            {
                "nomorAyat": 1,
                "teksArab": "بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ",
                "teksLatin": "Bismillāhir-raḥmānir-raḥīm(i). ",
                "teksIndonesia": "Dengan nama Allah Yang Maha Pengasih lagi Maha Penyayang.",
                "audio": {
                    "01": "https://cdn.equran.id/audio-partial/Abdullah-Al-Juhany/001001.mp3",
                    "05": "https://cdn.equran.id/audio-partial/Misyari-Rasyid-Al-Afasi/001001.mp3",
                },
            },
            {
                "nomorAyat": 2,
                "teksArab": "اَلْحَمْدُ لِلّٰهِ رَبِّ الْعٰلَمِيْنَۙ",
                "teksLatin": "Al-ḥamdu lillāhi rabbil-'ālamīn(a).",
                "teksIndonesia": "Segala puji bagi Allah, Tuhan seluruh alam.",
                "audio": {"01": "https://cdn.equran.id/audio-partial/Abdullah-Al-Juhany/001002.mp3"},
            },
        ],
    },
}


class _Resp:
    def __init__(self, payload):
        self._p = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self._p


class TestAyatService(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        patcher = patch.dict(os.environ, {"SALATIFY_CACHE_DIR": self.tmp})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_normalisasi_field_dan_pilih_qari_alafasy(self):
        with patch.object(ayat_service.requests, "get", return_value=_Resp(RESPONS_ALFATIHAH)):
            ayat = ambil_ayat(1)
        self.assertEqual(len(ayat), 2)
        self.assertEqual(ayat[0]["nomor"], 1)
        self.assertEqual(ayat[0]["latin"], "Bismillāhir-raḥmānir-raḥīm(i).")  # spasi ujung dibuang
        self.assertIn("Misyari-Rasyid-Al-Afasi", ayat[0]["audio"])
        # ayat 2 tidak punya qari 05 -> pakai qari yang tersedia
        self.assertIn("Abdullah-Al-Juhany", ayat[1]["audio"])

    def test_hasil_disimpan_dan_dipakai_ulang_tanpa_internet(self):
        with patch.object(ayat_service.requests, "get", return_value=_Resp(RESPONS_ALFATIHAH)) as g:
            ambil_ayat(1)
            self.assertEqual(g.call_count, 1)
        # Panggilan kedua: internet mati, tetap berhasil dari cache.
        with patch.object(ayat_service.requests, "get", side_effect=requests.ConnectionError("mati")) as g2:
            ayat = ambil_ayat(1)
            self.assertEqual(g2.call_count, 0)
        self.assertEqual(len(ayat), 2)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp, "ayat_001.json")))

    def test_offline_tanpa_cache_menghasilkan_pesan_jelas(self):
        with patch.object(ayat_service.requests, "get", side_effect=requests.ConnectionError("mati")):
            with self.assertRaises(AyatTidakTersedia):
                ambil_ayat(2)

    def test_respons_tanpa_ayat_ditolak(self):
        with patch.object(ayat_service.requests, "get", return_value=_Resp({"code": 200, "data": {}})):
            with self.assertRaises(AyatTidakTersedia):
                ambil_ayat(3)

    def test_cache_rusak_diabaikan_dan_diambil_ulang(self):
        with open(os.path.join(self.tmp, "ayat_001.json"), "w", encoding="utf-8") as f:
            f.write("{bukan json")
        with patch.object(ayat_service.requests, "get", return_value=_Resp(RESPONS_ALFATIHAH)):
            self.assertEqual(len(ambil_ayat(1)), 2)


class TestEndpointAyat(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        patcher = patch.dict(os.environ, {"SALATIFY_CACHE_DIR": self.tmp})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_endpoint_mengembalikan_ayat(self):
        from backend.routers.quran import ayat_surah
        with patch.object(ayat_service.requests, "get", return_value=_Resp(RESPONS_ALFATIHAH)):
            hasil = ayat_surah(1)
        self.assertEqual(hasil["nomor"], 1)
        self.assertEqual(hasil["jumlah"], 2)
        self.assertEqual(hasil["ayat"][0]["arab"], RESPONS_ALFATIHAH["data"]["ayat"][0]["teksArab"])

    def test_nomor_di_luar_rentang_404(self):
        from backend.routers.quran import ayat_surah
        with self.assertRaises(HTTPException) as ctx:
            ayat_surah(0)
        self.assertEqual(ctx.exception.status_code, 404)

    def test_gagal_ambil_data_menghasilkan_503(self):
        from backend.routers.quran import ayat_surah
        with patch.object(ayat_service.requests, "get", side_effect=requests.ConnectionError("mati")):
            with self.assertRaises(HTTPException) as ctx:
                ayat_surah(5)
        self.assertEqual(ctx.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
