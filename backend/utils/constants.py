"""Konstanta shared backend SALATIFY."""

API_PRAYER_TIMES = "https://api.aladhan.com/v1/timings"
API_QURAN_SURAH = "https://equran.id/api/v2/surat"
KAABAH_LATITUDE = 21.4225
KAABAH_LONGITUDE = 39.8262
DEFAULT_CALC_METHOD = "kemenag"
CALCULATION_METHODS = {
    "kemenag": "Kementerian Agama RI",
    "isna": "ISNA (Amerika)",
    "makkah": "Majlis Ugama Makkah",
    "karachi": "Majlis Ugama Karachi",
    "tehran": "Institut Geofisik Tehran",
}

# Kode metode perhitungan untuk API Aladhan (angka, bukan string).
ALADHAN_METHOD_IDS = {
    "kemenag": 20,
    "isna": 2,
    "makkah": 4,
    "karachi": 1,
    "tehran": 7,
    # Alias lama yang masih mungkin tersimpan di database.
    "mwml": 20,
}


def metode_ke_id(metode: str | None = None) -> int:
    """Ubah kunci metode menjadi ID Aladhan; fallback ke Kemenag jika tidak diketahui."""
    if not metode:
        return ALADHAN_METHOD_IDS[DEFAULT_CALC_METHOD]
    return ALADHAN_METHOD_IDS.get(metode, ALADHAN_METHOD_IDS[DEFAULT_CALC_METHOD])
