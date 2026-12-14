"""Router kumpulan doa."""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import KategoriDoa, Doa, FavoriteDoa, User
from backend.schemas import KategoriDoaOut, DoaOut
from backend.auth import (
    get_current_user,
    optional_oauth2_scheme,
    _user_from_token,
)

router = APIRouter(prefix="/doa", tags=["Doa"])


def _user_opsional(
    token: str | None = Depends(optional_oauth2_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    """Pengguna dari token jika ada dan valid; None jika tidak login.

    Token yang kedaluwarsa tidak menghentikan halaman publik, sehingga
    daftar doa tetap tampil untuk pengguna yang sudah keluar.
    """
    if not token:
        return None
    try:
        return _user_from_token(token, db)
    except FastAPIHTTPException:
        return None


def _favorit_ids(db: Session, user: User | None) -> set[int]:
    if user is None:
        return set()
    rows = db.query(FavoriteDoa.doa_id).filter(FavoriteDoa.user_id == user.id).all()
    return {r[0] for r in rows}


def _ke_out(d: Doa, favorit: set[int]) -> DoaOut:
    return DoaOut(
        id=d.id, kategori_id=d.kategori_id, judul=d.judul, arab=d.arab,
        latin=d.latin, terjemahan=d.terjemahan, referensi=d.referensi,
        is_favorit=d.id in favorit,
    )


@router.get("/kategori", response_model=list[KategoriDoaOut])
def daftar_kategori_public(db: Session = Depends(get_db)):
    """Endpoint publik: daftar kategori doa."""
    return db.query(KategoriDoa).all()


@router.get("", response_model=list[DoaOut])
def daftar_doa_public(
    kategori: str | None = Query(None),
    q: str | None = Query(None),
    db: Session = Depends(get_db),
    user: User | None = Depends(_user_opsional),
):
    """Endpoint publik: list doa dengan filter kategori dan pencarian."""
    query = db.query(Doa)
    if kategori:
        query = query.join(KategoriDoa).filter(KategoriDoa.nama == kategori)
    if q:
        like = f"%{q}%"
        query = query.filter((Doa.judul.ilike(like)) | (Doa.terjemahan.ilike(like)))
    favorit = _favorit_ids(db, user)
    return [_ke_out(d, favorit) for d in query.all()]


@router.get("/{doa_id}", response_model=DoaOut)
def detail_doa_public(
    doa_id: int,
    db: Session = Depends(get_db),
    user: User | None = Depends(_user_opsional),
):
    """Endpoint publik: detail doa."""
    d = db.query(Doa).filter(Doa.id == doa_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Doa tidak ditemukan.")
    return _ke_out(d, _favorit_ids(db, user))


@router.post("/{doa_id}/favorit")
def toggle_favorit_doa(
    doa_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Tambah atau hapus doa dari favorit pengguna yang sedang login."""
    d = db.query(Doa).filter(Doa.id == doa_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Doa tidak ditemukan.")

    existing = (
        db.query(FavoriteDoa)
        .filter(FavoriteDoa.user_id == user.id, FavoriteDoa.doa_id == doa_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"favorit": False, "message": "Dihapus dari favorit."}

    db.add(FavoriteDoa(user_id=user.id, doa_id=doa_id))
    db.commit()
    return {"favorit": True, "message": "Ditambahkan ke favorit."}
