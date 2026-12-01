"""Test data 114 surah, sumber audio, seeder Android, dan endpoint audio backend."""

import os
import re
import tempfile
import unittest

os.environ.setdefault("SALATIFY_ENV", "development")

from database.db import init_db, get_session, dispose_db
from database.seed import run_seed
from models.doa import Doa, KategoriDoa
from models.surah import Surah
from utils.quran_data import SURAH_DATA, AUDIO_SOURCES, kandidat_audio


class TestDataSurah(unittest.TestCase):
    def test_114_surah_berurutan_dan_total_ayat_6236(self):
        self.assertEqual(len(SURAH_DATA), 114)
        self.assertEqual([s[0] for s in SURAH_DATA], list(range(1, 115)))
        self.assertEqual(sum(s[4] for s in SURAH_DATA), 6236)

    def test_nama_arab_bukan_huruf_latin_dan_jenis_valid(self):
        for nomor, arab, latin, arti, ayat, jenis in SURAH_DATA:
            self.assertFalse(re.search(r"[A-Za-z]", arab), f"surah {nomor}: nama Arab berisi huruf Latin")
            self.assertIn(jenis, ("Makkiyah", "Madaniyah"))
            self.assertTrue(latin and arti)

    def test_surah_pertama_dan_terakhir(self):
        self.assertEqual(SURAH_DATA[0][2], "Al-Fatihah")
        self.assertEqual(SURAH_DATA[-1][2], "An-Nas")
        self.assertEqual(SURAH_DATA[-1][4], 6)


class TestSumberAudio(unittest.TestCase):
    def test_kandidat_audio_memakai_nomor_benar(self):
        urls = kandidat_audio(7)
        self.assertEqual(len(urls), len(AUDIO_SOURCES))
        self.assertTrue(all(u.startswith("https://") and u.endswith(".mp3") for u in urls))
        self.assertTrue(any(u.endswith("/007.mp3") for u in urls))

    def test_nomor_di_luar_rentang_menghasilkan_kosong(self):
        self.assertEqual(kandidat_audio(0), [])
        self.assertEqual(kandidat_audio(115), [])


class TestSeederAndroid(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        init_db(self.tmpdir)
        self.session = get_session()

    def tearDown(self):
        self.session.close()
        dispose_db()

    def test_seed_mengisi_114_surah_dan_14_kategori_doa(self):
        run_seed(self.session)
        self.assertEqual(self.session.query(Surah).count(), 114)
        self.assertEqual(self.session.query(KategoriDoa).count(), 14)
        self.assertGreaterEqual(self.session.query(Doa).count(), 14)

    def test_seed_dua_kali_tidak_menggandakan_data(self):
        run_seed(self.session)
        run_seed(self.session)
        self.assertEqual(self.session.query(Surah).count(), 114)

    def test_seed_memperbaiki_data_surah_lama_yang_keliru(self):
        self.session.add(Surah(nomor=114, nama_arab="Al-Haakim", nama_latin="Al-Haakim",
                               arti="Penegak hukum", jumlah_ayat=11, jenis="Makkiyah"))
        self.session.commit()
        run_seed(self.session)
        s = self.session.query(Surah).filter_by(nomor=114).first()
        self.assertEqual(s.nama_latin, "An-Nas")
        self.assertEqual(s.jumlah_ayat, 6)

    def test_seeder_android_tidak_mengimpor_paket_backend(self):
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database", "seed.py")
        with open(path, encoding="utf8") as f:
            isi = f.read()
        self.assertNotRegex(isi, r"(?m)^\s*(from|import)\s+backend")


class TestEndpointAudioBackend(unittest.TestCase):
    def test_endpoint_audio_mengembalikan_sumber(self):
        from backend.routers.quran import audio_surah
        hasil = audio_surah(1)
        self.assertEqual(hasil["nomor"], 1)
        self.assertEqual(len(hasil["sumber"]), len(AUDIO_SOURCES))

    def test_endpoint_audio_nomor_tidak_valid_404(self):
        from fastapi import HTTPException
        from backend.routers.quran import audio_surah
        with self.assertRaises(HTTPException) as ctx:
            audio_surah(115)
        self.assertEqual(ctx.exception.status_code, 404)

    def test_seed_backend_memakai_114_surah(self):
        import backend.seed as bseed
        self.assertEqual(len(bseed.SURAH_SEED), 114)


if __name__ == "__main__":
    unittest.main()
