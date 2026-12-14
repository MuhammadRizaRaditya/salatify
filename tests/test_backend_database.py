"""Uji backend.database tanpa koneksi PostgreSQL asli."""

import os
import unittest
from unittest.mock import patch

from sqlalchemy.exc import OperationalError

import backend.database


class TestGetDatabaseUrl(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("DATABASE_URL", None)
        os.environ.pop("SALATIFY_ENV", None)

    def test_development_tanpa_database_url_menggunakan_sqlite(self):
        os.environ.pop("DATABASE_URL", None)
        os.environ["SALATIFY_ENV"] = "development"
        url = backend.database.get_database_url()
        self.assertTrue(url.startswith("sqlite:///"))
        self.assertTrue(url.endswith("salatify_dev.db"))

    def test_database_url_sqlite_digunakan_apa_adanya(self):
        with patch.dict(os.environ, {"DATABASE_URL": "sqlite:///./x.db"}, clear=False):
            self.assertEqual(backend.database.get_database_url(), "sqlite:///./x.db")

    def test_database_url_postgres_dinormalisasi(self):
        with patch.dict(
            os.environ, {"DATABASE_URL": "postgres://u:p@h:5432/d"}, clear=False
        ):
            self.assertEqual(
                backend.database.get_database_url(),
                "postgresql+psycopg2://u:p@h:5432/d",
            )

    def test_database_url_postgresql_dinormalisasi(self):
        with patch.dict(
            os.environ, {"DATABASE_URL": "postgresql://u:p@h/d"}, clear=False
        ):
            self.assertEqual(
                backend.database.get_database_url(),
                "postgresql+psycopg2://u:p@h/d",
            )

    def test_produksi_tanpa_database_url_menolak_start(self):
        from unittest import mock as _mock
        with _mock.patch.dict(os.environ, {"SALATIFY_ENV": "production"}, clear=False):
            os.environ.pop("DATABASE_URL", None)
            with self.assertRaises(RuntimeError):
                backend.database.get_database_url()

    def test_development_tanpa_database_url_memakai_sqlite_lokal(self):
        from unittest import mock as _mock
        with _mock.patch.dict(os.environ, {"SALATIFY_ENV": "development"}, clear=False):
            os.environ.pop("DATABASE_URL", None)
            self.assertTrue(backend.database.get_database_url().startswith("sqlite:///"))
    def test_init_db_operational_error_raise_runtimeerror(self):
        os.environ.pop("DATABASE_URL", None)
        os.environ.pop("SALATIFY_ENV", None)
        err = OperationalError("select 1", {}, Exception("koneksi gagal"))
        with patch.object(
            backend.database.Base.metadata, "create_all", side_effect=err
        ):
            with self.assertRaises(RuntimeError) as ctx:
                backend.database.init_db()
        self.assertIn("DATABASE_URL", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
