"""Router jadwal sholat dan preferensi."""

from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo

    WIB = ZoneInfo("Asia/Jakarta")
except Exception:  # pragma: no cover - zona waktu tidak tersedia di sistem
    WIB = timezone(timedelta(hours=7))

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import JadwalSholat, PrayerPreferences, User
from backend.auth import get_current_user
from backend.schemas import PrayerTimeOut, PrayerPreferencesIn, PrayerPreferencesOut
from backend.services.prayer_service import PrayerService
from backend.utils.constants import ALADHAN_METHOD_IDS, DEFAULT_CALC_METHOD

router = APIRouter(prefix="/prayer", tags=["Jadwal Sholat"])
service = PrayerService()


def _default_tanggal() -> str:
    return datetime.now(WIB).strftime("%Y-%m-%d")


def validasi_metode(metode: str) -> None:
    """Pastikan metode perhitungan dikenal, baru 422 jika tidak."""
    if metode not in ALADHAN_METHOD_IDS:
        raise HTTPException(
            status_code=422,
            detail=f"Metode perhitungan tidak dikenal: {metode}. Gunakan salah satu dari {', '.join(sorted(ALADHAN_METHOD_IDS))}.",
        )


def _zona_waktu(latitude: str | None, longitude: str | None) -> str | None:
    """Estimasi zona waktu dari koordinat (fallback untuk jadwal dari cache DB)."""
    if not longitude:
        return None
    try:
        lon = float(longitude)
    except ValueError:
        return None
    if lon >= 120:
        return "Asia/Jayapura"
    if lon >= 105:
        return "Asia/Makassar"
    return "Asia/Jakarta"


def _cocokkan_jadwal(query, tanggal, metode, latitude, longitude):
    """Saring baris JadwalSholat berdasarkan tanggal, metode, lokasi."""
    return query.filter(
        JadwalSholat.tanggal == tanggal,
        JadwalSholat.metode == metode,
        JadwalSholat.latitude == latitude,
        JadwalSholat.longitude == longitude,
    )


def _to_out(row: JadwalSholat, zona_waktu: str | None = None) -> PrayerTimeOut:
    return PrayerTimeOut(
        tanggal=row.tanggal,
        subuh=row.subuh, dzuhur=row.dzuhur, ashar=row.ashar,
        maghrib=row.maghrib, isya=row.isya,
        lokasi=row.lokasi, latitude=row.latitude, longitude=row.longitude,
        metode=row.metode,
        zona_waktu=zona_waktu,
    )


@router.get("/jadwal", response_model=PrayerTimeOut)
def jadwal_hari_ini(
    latitude: str = Query("-6.2"),
    longitude: str = Query("106.8"),
    metode: str = Query(DEFAULT_CALC_METHOD),
    tanggal: str | None = Query(None),
    db: Session = Depends(get_db),
):
    validasi_metode(metode)
    target = tanggal or _default_tanggal()
    lokasi = f"{latitude},{longitude}"

    data = service.get_timings(latitude, longitude, metode, target)
    if not data:
        row = (
            db.query(JadwalSholat)
            .filter(
                JadwalSholat.tanggal == target,
                JadwalSholat.metode == metode,
                JadwalSholat.latitude == latitude,
                JadwalSholat.longitude == longitude,
            )
            .first()
        )
        if not row:
            raise HTTPException(status_code=404, detail="Jadwal sholat tidak tersedia.")
        # zona_waktu tidak disimpan per baris; hitung ulang dari koordinat sebagai fallback.
        return _to_out(row, _zona_waktu(row.latitude, row.longitude))
    # simpan ke DB, cocokkan tanggal + metode + lokasi
    row = (
        db.query(JadwalSholat)
        .filter(
            JadwalSholat.tanggal == target,
            JadwalSholat.metode == metode,
            JadwalSholat.latitude == latitude,
            JadwalSholat.longitude == longitude,
        )
        .first()
    )
    if not row:
        row = JadwalSholat(
            tanggal=target, subuh=data.get("subuh"), dzuhur=data.get("dzuhur"),
            ashar=data.get("ashar"), maghrib=data.get("maghrib"), isya=data.get("isya"),
            lokasi=lokasi, latitude=latitude, longitude=longitude, metode=metode,
            diperbarui_pada=datetime.now(WIB),
        )
        db.add(row)
    else:
        row.subuh = data.get("subuh"); row.dzuhur = data.get("dzuhur")
        row.ashar = data.get("ashar"); row.maghrib = data.get("maghrib"); row.isya = data.get("isya")
        row.lokasi = lokasi; row.latitude = latitude; row.longitude = longitude; row.metode = metode
        row.diperbarui_pada = datetime.now(WIB)
    db.commit()
    db.refresh(row)
    return _to_out(row, data.get("zona_waktu"))


@router.get("/jadwal/{tanggal}", response_model=PrayerTimeOut)
def jadwal_tanggal(
    tanggal: str,
    latitude: str | None = Query(None),
    longitude: str | None = Query(None),
    metode: str | None = Query(None),
    db: Session = Depends(get_db),
):
    if metode is not None:
        validasi_metode(metode)
    query = db.query(JadwalSholat).filter(JadwalSholat.tanggal == tanggal)
    if metode is not None:
        query = query.filter(JadwalSholat.metode == metode)
    if latitude is not None:
        query = query.filter(JadwalSholat.latitude == latitude)
    if longitude is not None:
        query = query.filter(JadwalSholat.longitude == longitude)
    row = query.first()
    if not row:
        raise HTTPException(status_code=404, detail="Jadwal untuk tanggal tersebut tidak tersimpan.")
    return _to_out(row)


@router.get("/preferensi", response_model=PrayerPreferencesOut)
def get_preferensi(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    pref = db.query(PrayerPreferences).filter(PrayerPreferences.user_id == current_user.id).first()
    if not pref:
        pref = PrayerPreferences(user_id=current_user.id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return pref


@router.put("/preferensi", response_model=PrayerPreferencesOut)
def set_preferensi(
    payload: PrayerPreferencesIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.metode is not None:
        validasi_metode(payload.metode)
    pref = db.query(PrayerPreferences).filter(PrayerPreferences.user_id == current_user.id).first()
    if not pref:
        pref = PrayerPreferences(user_id=current_user.id)
        db.add(pref)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(pref, field, value)
    db.commit()
    db.refresh(pref)
    return pref
