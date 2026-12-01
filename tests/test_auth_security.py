"""Test keamanan autentikasi backend (JWT, SECRET_KEY, PBKDF2).

Ditulis dengan unittest agar ikut berjalan lewat `python -m unittest discover -s tests`.
"""

import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

os.environ["SALATIFY_ENV"] = "development"
os.environ["SALATIFY_SECRET_KEY"] = "test-dev-key-must-be-at-least-32-chars-long!"

import jwt as pyjwt
from fastapi import HTTPException
from passlib.hash import pbkdf2_sha256
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend import auth
from backend.auth import (
    _get_secret_key,
    create_access_token,
    decode_token,
    get_current_user,
    hash_password,
    verify_password,
)
from backend.database import Base


class TestToken(unittest.TestCase):
    def test_token_valid_menghasilkan_payload(self):
        hasil = decode_token(create_access_token({"sub": "1"}))
        self.assertIsNotNone(hasil)
        self.assertEqual(hasil["sub"], "1")

    def test_tanda_tangan_salah_ditolak(self):
        token = create_access_token({"sub": "1"})
        self.assertIsNone(decode_token(token + "x"))

    def test_token_dari_kunci_lain_ditolak(self):
        asing = pyjwt.encode(
            {"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
            "kunci-penyerang-yang-berbeda-1234567890",
            algorithm="HS256",
        )
        self.assertIsNone(decode_token(asing))

    def test_token_kadaluarsa_ditolak(self):
        token = create_access_token({"sub": "1"}, expires_delta=timedelta(seconds=-10))
        self.assertIsNone(decode_token(token))

    def test_token_tanpa_exp_ditolak(self):
        tanpa_exp = pyjwt.encode({"sub": "1"}, auth.SECRET_KEY, algorithm="HS256")
        self.assertIsNone(decode_token(tanpa_exp))


class TestGetCurrentUser(unittest.TestCase):
    def test_sub_non_numerik_menghasilkan_401_bukan_500(self):
        token = create_access_token({"sub": "abc"})
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(token=token, db=None)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_token_rusak_menghasilkan_401(self):
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(token="bukan-token", db=None)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_pengguna_tidak_ada_menghasilkan_401(self):
        engine = create_engine("sqlite://")
        Base.metadata.create_all(engine)
        sesi = sessionmaker(bind=engine)()
        try:
            token = create_access_token({"sub": "999"})
            with self.assertRaises(HTTPException) as ctx:
                get_current_user(token=token, db=sesi)
            self.assertEqual(ctx.exception.status_code, 401)
        finally:
            sesi.close()
            engine.dispose()


class TestPassword(unittest.TestCase):
    def test_hash_baru_memakai_600000_putaran_dan_terverifikasi(self):
        h = hash_password("rahasia-123")
        self.assertIn("$600000$", h)
        self.assertTrue(verify_password("rahasia-123", h))
        self.assertFalse(verify_password("salah", h))

    def test_hash_lama_putaran_default_tetap_bisa_diverifikasi(self):
        lama = pbkdf2_sha256.hash("rahasia-123")
        self.assertNotIn("$600000$", lama)
        self.assertTrue(verify_password("rahasia-123", lama))


class TestSecretKey(unittest.TestCase):
    def test_produksi_tanpa_key_menolak_start(self):
        with patch.dict(os.environ, {"SALATIFY_ENV": "production"}, clear=False):
            os.environ.pop("SALATIFY_SECRET_KEY", None)
            with self.assertRaises(RuntimeError):
                _get_secret_key()

    def test_produksi_key_terlalu_pendek_ditolak(self):
        with patch.dict(os.environ, {"SALATIFY_ENV": "production", "SALATIFY_SECRET_KEY": "pendek"}):
            with self.assertRaises(RuntimeError):
                _get_secret_key()

    def test_produksi_key_kuat_diterima(self):
        kuat = "k" * 40
        with patch.dict(os.environ, {"SALATIFY_ENV": "production", "SALATIFY_SECRET_KEY": kuat}):
            self.assertEqual(_get_secret_key(), kuat)


if __name__ == "__main__":
    unittest.main()
