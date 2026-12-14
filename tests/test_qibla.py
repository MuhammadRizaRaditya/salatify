"""Unit tests untuk kompas kiblat."""

import unittest
from controllers.qibla_controller import QiblaController


class TestQibla(unittest.TestCase):
    def setUp(self):
        self.ctrl = QiblaController()

    def test_bearing_jakarta(self):
        derajat = self.ctrl.hitung_bearing(-6.2, 106.8)
        self.assertIsNotNone(derajat)
        self.assertGreaterEqual(derajat, 0)
        self.assertLess(derajat, 360)

    def test_bearing_jakarta_dekat_295(self):
        derajat = self.ctrl.hitung_bearing(-6.2, 106.8)
        self.assertAlmostEqual(derajat, 295.16, delta=1.0)

    def test_arah_teks(self):
        self.assertEqual(self.ctrl.arah_teks(0), "Utara")
        self.assertEqual(self.ctrl.arah_teks(90), "Timur")
        self.assertEqual(self.ctrl.arah_teks(180), "Selatan")
        self.assertEqual(self.ctrl.arah_teks(270), "Barat")
        self.assertEqual(self.ctrl.arah_teks(None), "--")

    def test_normalisasi_sudut(self):
        self.assertEqual(self.ctrl.normalisasi_sudut(0), 0)
        self.assertEqual(self.ctrl.normalisasi_sudut(180), 180)
        # -180 % 360 = 180 (Python modulo selalu non-negatif)
        self.assertEqual(self.ctrl.normalisasi_sudut(-180), 180)
        self.assertEqual(self.ctrl.normalisasi_sudut(350), -10)
        self.assertEqual(self.ctrl.normalisasi_sudut(370), 10)
        self.assertEqual(self.ctrl.normalisasi_sudut(-370), -10)
        self.assertEqual(self.ctrl.normalisasi_sudut(190), -170)

    def test_sudut_putar_dial(self):
        # bearing 0, heading 0 -> 0
        self.assertEqual(self.ctrl.sudut_putar_dial(0, 0), 0)
        # bearing 90, heading 0 -> 90
        self.assertEqual(self.ctrl.sudut_putar_dial(90, 0), 90)
        # bearing 0, heading 90 -> -90 (jalur terpendek)
        self.assertEqual(self.ctrl.sudut_putar_dial(0, 90), -90)
        # boundary 0/360: bearing 10, heading 350 -> 20 (tidak -340)
        self.assertEqual(self.ctrl.sudut_putar_dial(10, 350), 20)
        # bearing 350, heading 10 -> -20 (tidak 340)
        self.assertEqual(self.ctrl.sudut_putar_dial(350, 10), -20)


if __name__ == "__main__":
    unittest.main()
