"""Uji pemetaan metode perhitungan dan format tanggal untuk API Aladhan.

Memastikan kunci metode (kemenag/isna/makkah/karachi/tehran) diubah menjadi
kode angka Aladhan sebelum dikirim, dan tanggal dalam format YYYY-MM-DD diubah
menjadi DD-MM-YYYY sesuai dokumentasi Aladhan (path /v1/timings/DD-MM-YYYY).
"""

import unittest
from unittest.mock import Mock, patch

from backend.utils.constants import (
    ALADHAN_METHOD_IDS as BE_METHOD_IDS,
    DEFAULT_CALC_METHOD as BE_DEFAULT,
    metode_ke_id as be_metode_ke_id,
)
from utils.constants import (
    ALADHAN_METHOD_IDS as KV_METHOD_IDS,
    DEFAULT_CALC_METHOD as KV_DEFAULT,
    metode_ke_id as kv_metode_ke_id,
)

TIMINGS = {
    "code": 200,
    "data": {
        "timings": {
            "Fajr": "04:06",
            "Dhuhr": "11:45",
            "Asr": "15:11",
            "Maghrib": "17:59",
            "Isha": "19:15",
        }
    },
}


def _buat_respons_mock():
    resp = Mock()
    resp.json.return_value = TIMINGS
    resp.raise_for_status.return_value = None
    return resp


class TestPetaMetodeBackend(unittest.TestCase):
    def test_kode_metode_backend(self):
        self.assertEqual(BE_METHOD_IDS["kemenag"], 20)
        self.assertEqual(BE_METHOD_IDS["isna"], 2)
        self.assertEqual(BE_METHOD_IDS["makkah"], 4)
        self.assertEqual(BE_METHOD_IDS["karachi"], 1)
        self.assertEqual(BE_METHOD_IDS["tehran"], 7)
        # mwml adalah alias lama untuk Kemenag (data database lama)
        self.assertEqual(BE_METHOD_IDS["mwml"], 20)

    def test_default_kemenag(self):
        self.assertEqual(BE_DEFAULT, "kemenag")

    def test_metode_ke_id_backend(self):
        self.assertEqual(be_metode_ke_id("kemenag"), 20)
        self.assertEqual(be_metode_ke_id("isna"), 2)
        self.assertEqual(be_metode_ke_id("mwml"), 20)  # alias
        self.assertEqual(be_metode_ke_id(None), 20)
        self.assertEqual(be_metode_ke_id("tidak-ada"), 20)  # fallback Kemenag

    @patch("backend.services.prayer_service.requests.get")
    def test_get_timings_kirim_method_angka_dan_tanggal_ddmmyyyy(self, mock_get):
        from backend.services.prayer_service import PrayerService

        mock_get.return_value = _buat_respons_mock()
        svc = PrayerService()
        data = svc.get_timings("-6.2", "106.8", "kemenag", "2026-12-08")
        self.assertIsNotNone(data)
        self.assertEqual(data["subuh"], "04:06")

        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["params"]["method"], 20)
        self.assertEqual(kwargs["params"]["latitude"], "-6.2")
        self.assertEqual(kwargs["params"]["longitude"], "106.8")
        # Tanggal sebagai path DD-MM-YYYY, bukan query YYYY-MM-DD
        self.assertEqual(mock_get.call_args[0][0], "https://api.aladhan.com/v1/timings/08-12-2026")

    @patch("backend.services.prayer_service.requests.get")
    def test_get_timings_isna_berbeda_dari_kemenag(self, mock_get):
        from backend.services.prayer_service import PrayerService

        mock_get.return_value = _buat_respons_mock()
        svc = PrayerService()
        svc.get_timings("-6.2", "106.8", "isna", "2026-12-08")
        self.assertEqual(mock_get.call_args.kwargs["params"]["method"], 2)

    @patch("backend.services.prayer_service.requests.get")
    def test_get_timings_tanpa_tanggal_pakai_url_dasar(self, mock_get):
        from backend.services.prayer_service import PrayerService

        mock_get.return_value = _buat_respons_mock()
        svc = PrayerService()
        svc.get_timings("-6.2", "106.8", "kemenag")
        self.assertEqual(mock_get.call_args[0][0], "https://api.aladhan.com/v1/timings")
        self.assertEqual(mock_get.call_args.kwargs["params"]["method"], 20)


class TestPetaMetodeKivy(unittest.TestCase):
    def test_kode_metode_kivy_sama_dengan_backend(self):
        self.assertEqual(KV_METHOD_IDS, BE_METHOD_IDS)
        self.assertEqual(KV_DEFAULT, "kemenag")

    def test_metode_ke_id_kivy(self):
        self.assertEqual(kv_metode_ke_id("kemenag"), 20)
        self.assertEqual(kv_metode_ke_id("isna"), 2)
        self.assertEqual(kv_metode_ke_id("mwml"), 20)
        self.assertEqual(kv_metode_ke_id("tidak-ada"), 20)

    @patch("services.prayer_service.requests.get")
    def test_get_timings_kirim_method_angka_dan_tanggal_ddmmyyyy(self, mock_get):
        from services.prayer_service import PrayerService

        mock_get.return_value = _buat_respons_mock()
        svc = PrayerService()
        data = svc.get_timings("-6.2", "106.8", "isna", "2026-12-08")
        self.assertIsNotNone(data)

        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["params"]["method"], 2)
        self.assertEqual(mock_get.call_args[0][0], "https://api.aladhan.com/v1/timings/08-12-2026")


class TestValidasiMetodeRouter(unittest.TestCase):
    def setUp(self):
        from backend.routers.prayer import validasi_metode

        self.validasi_metode = validasi_metode

    def test_metode_dikenal_tidak_me_raise(self):
        for metode in ["kemenag", "isna", "makkah", "karachi", "tehran", "mwml"]:
            try:
                self.validasi_metode(metode)
            except Exception as exc:
                self.fail(f"metode {metode!r} tidak boleh me-raise: {exc}")

    def test_metode_tidak_dikenal_kembalikan_422(self):
        from fastapi import HTTPException

        with self.assertRaises(HTTPException) as ctx:
            self.validasi_metode("abc")
        self.assertEqual(ctx.exception.status_code, 422)


if __name__ == "__main__":
    unittest.main()
