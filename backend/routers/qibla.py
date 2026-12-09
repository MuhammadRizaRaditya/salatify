"""Router arah kiblat."""

from fastapi import APIRouter
from backend.schemas import QiblaRequest, QiblaResponse
from backend.services.qibla_service import QiblaService
from backend.utils.constants import KAABAH_LATITUDE, KAABAH_LONGITUDE

router = APIRouter(prefix="/qibla", tags=["Arah Kiblat"])
service = QiblaService()


# 16 arah mata angin dalam bahasa Indonesia (0°=Utara, 22.5°=Utara-Timur Laut, dst.)
ARAH_16 = [
    "Utara", "Utara-Timur Laut", "Timur Laut", "Timur-Timur Laut",
    "Timur", "Timur-Daya", "Daya", "Daya-Timur",
    "Selatan", "Barat-Daya", "Barat", "Barat-Barat Daya",
    "Barat Laut", "Barat-Barat Laut", "Utara-Barat Laut", "Utara-Nbarat Laut",
]

def arah_teks(derajat: float) -> str:
    if derajat is None:
        return "--"
    index = round(derajat / 22.5) % 16
    return ARAH_16[index]


@router.post("/hitung", response_model=QiblaResponse)
def hitung_kiblat(payload: QiblaRequest):
    derajat = service.bearing_kiblat(payload.latitude, payload.longitude)
    if derajat is None:
        derajat = 0.0
    return QiblaResponse(
        derajat=derajat,
        arah=arah_teks(derajat),
        kaabah_latitude=KAABAH_LATITUDE,
        kaabah_longitude=KAABAH_LONGITUDE,
    )
