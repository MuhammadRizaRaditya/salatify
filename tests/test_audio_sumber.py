"""Test unduh audio multi-sumber dan alur play() (tanpa jaringan asli)."""

import os
import tempfile
import time
import unittest
from unittest.mock import patch

import requests

from database.db import init_db, get_session, dispose_db
from models.surah import Surah
from services.audio_service import AudioService, ERR_SOURCE


class _Resp:
    def __init__(self, status=200, ctype="audio/mpeg", data=b"mp3-data"):
        self.status_code = status
        self.headers = {"Content-Type": ctype}
        self._data = data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def iter_content(self, chunk_size=8192):
        yield self._data

    def json(self):
        return {}


class TestUnduhMultiSumber(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        init_db(self.tmpdir)
        self.session = get_session()
        self.session.add(Surah(nomor=1, nama_arab="الفاتحة", nama_latin="Al-Fatihah", arti="Pembukaan",
                               jumlah_ayat=7, jenis="Makkiyah", audio_url="https://rusak.example/1.mp3"))
        self.session.commit()
        self.svc = AudioService(app_user_data_dir=self.tmpdir)

    def tearDown(self):
        self.session.close()
        dispose_db()

    def test_sumber_pertama_gagal_pakai_sumber_cadangan_dan_simpan_url(self):
        def fake_get(url, **kw):
            if "rusak.example" in url:
                raise requests.ConnectionError("mati")
            return _Resp()

        with patch("services.audio_service.requests.get", side_effect=fake_get):
            ok, err = self.svc._download_file(1)
        self.assertTrue(ok, err)
        self.assertTrue(self.svc.is_downloaded(1))
        self.assertFalse(os.path.exists(self.svc.local_path(1) + ".part"))
        self.session.expire_all()
        tersimpan = self.session.query(Surah).filter_by(nomor=1).first().audio_url
        self.assertNotIn("rusak.example", tersimpan)

    def test_semua_sumber_http_404_menghasilkan_pesan_sumber(self):
        with patch("services.audio_service.requests.get", return_value=_Resp(status=404)):
            ok, err = self.svc._download_file(1)
        self.assertFalse(ok)
        self.assertEqual(err, ERR_SOURCE)
        self.assertFalse(self.svc.is_downloaded(1))

    def test_respons_html_bukan_audio_ditolak(self):
        with patch("services.audio_service.requests.get", return_value=_Resp(ctype="text/html")):
            ok, err = self.svc._download_file(1)
        self.assertFalse(ok)
        self.assertFalse(self.svc.is_downloaded(1))

    def test_play_surah_belum_terunduh_mengunduh_lalu_memutar(self):
        dimainkan = []
        with patch("services.audio_service.requests.get", return_value=_Resp()), \
             patch.object(AudioService, "_load_and_play", lambda self_, n: dimainkan.append(n)):
            self.assertTrue(self.svc.play(1))
            batas = time.time() + 10
            while not dimainkan and time.time() < batas:
                time.sleep(0.05)
        self.assertEqual(dimainkan, [1])
        self.assertTrue(self.svc.is_downloaded(1))

    def test_play_offline_menghasilkan_status_gagal(self):
        with patch("services.audio_service.requests.get", side_effect=requests.ConnectionError("offline")):
            self.svc.play(1)
            batas = time.time() + 10
            while self.svc.status != "gagal" and time.time() < batas:
                time.sleep(0.05)
        self.assertEqual(self.svc.status, "gagal")
        self.assertFalse(self.svc.playing)


if __name__ == "__main__":
    unittest.main()
