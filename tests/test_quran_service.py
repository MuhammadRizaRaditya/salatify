"""Test QuranService: alamat API dan pembacaan respons (tanpa jaringan asli)."""

import unittest
from unittest.mock import patch

from services.quran_service import QuranService
from utils import constants


class _Resp:
    def __init__(self, payload):
        self._p = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self._p


class TestQuranService(unittest.TestCase):
    def test_alamat_api_memakai_surat_bukan_surah(self):
        self.assertTrue(constants.API_QURAN_SURAH.endswith("/api/v2/surat"))
        self.assertIn("/api/v2/surat/", constants.API_QURAN_SURAH_DETAIL)

    def test_respons_code_message_tanpa_kunci_status_diterima(self):
        payload = {"code": 200, "message": "Berhasil", "data": [{"nomor": 1}]}
        with patch("services.quran_service.requests.get", return_value=_Resp(payload)):
            self.assertEqual(QuranService().daftar_surah(), [{"nomor": 1}])

    def test_respons_dengan_status_true_tetap_diterima(self):
        payload = {"status": True, "data": [{"nomor": 1}]}
        with patch("services.quran_service.requests.get", return_value=_Resp(payload)):
            self.assertEqual(QuranService().daftar_surah(), [{"nomor": 1}])

    def test_respons_kosong_atau_gagal_menghasilkan_none(self):
        with patch("services.quran_service.requests.get", return_value=_Resp({"status": False, "data": []})):
            self.assertIsNone(QuranService().daftar_surah())
        with patch("services.quran_service.requests.get", side_effect=Exception("offline")):
            self.assertIsNone(QuranService().daftar_surah())


if __name__ == "__main__":
    unittest.main()
