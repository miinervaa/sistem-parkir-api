"""
API Sistem Parkir — FastAPI, tanpa database.

Jalankan lokal:
    pip install -r requirements.txt
    uvicorn app.main:app --reload
    Buka http://127.0.0.1:8000/docs  dan  http://127.0.0.1:8000/ui

Aturan bisnis:
- Motor: Rp2.000 jam pertama, Rp1.000/jam berikut.
- Mobil: Rp5.000 jam pertama, Rp2.000/jam berikut.
- Durasi dibulatkan ke atas per jam (79 menit = 2 jam).
- Plat yang masih parkir tidak boleh masuk lagi (400).
- Tiket yang sudah selesai tidak boleh keluar lagi (400).
- Jam keluar harus setelah jam masuk (400).

Error: 400 aturan bisnis, 404 id tidak ada, 422 validasi, 500 error tak terduga.
"""

import os
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import database as db
from .models import Mobil, Motor, TiketParkir
from .schemas import KeluarCreate, MasukCreate

app = FastAPI(
    title="API Sistem Parkir",
    description="REST API parkir motor dan mobil dengan hitung biaya otomatis.",
    version="1.0.0",
)

_static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(_static_dir):
    app.mount("/ui", StaticFiles(directory=_static_dir, html=True), name="ui")


@app.exception_handler(Exception)
async def error_tak_terduga(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Terjadi kesalahan internal server.", "error": str(exc)},
    )


def _parse_jam(nilai: str | None, nama: str) -> datetime | None:
    if not nilai:
        return None
    try:
        return datetime.fromisoformat(nilai)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Format {nama} harus ISO datetime, mis. 2026-12-01T08:00:00.")


@app.get("/")
def root():
    return {"aplikasi": "API Sistem Parkir", "versi": "1.0.0",
            "docs": "/docs", "frontend": "/ui",
            "endpoints": ["/parkir", "/parkir/masuk", "/parkir/keluar"]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/parkir")
def list_tiket(status: str | None = None, tipe: str | None = None):
    hasil = list(db.tickets.values())
    if status:
        hasil = [t for t in hasil if t.status == status]
    if tipe:
        hasil = [t for t in hasil if t.jenis == tipe]
    return [t.to_dict() for t in hasil]


@app.get("/parkir/{tiket_id}")
def get_tiket(tiket_id: int):
    tiket = db.tickets.get(tiket_id)
    if tiket is None:
        raise HTTPException(status_code=404, detail=f"Tiket dengan id {tiket_id} tidak ditemukan.")
    return tiket.to_dict()


@app.post("/parkir/masuk", status_code=201)
def kendaraan_masuk(data: MasukCreate):
    """Masuk parkir. Demo: Mobil 08:00 -> keluar 13:00 = 5 jam = Rp13.000."""
    try:
        plat = data.plat.strip().upper()
        if not plat:
            raise HTTPException(status_code=400, detail="Plat nomor tidak boleh kosong.")
        if db.tiket_aktif(plat) is not None:
            raise HTTPException(status_code=400, detail=f"Plat {plat} masih parkir.")
        jam_masuk = _parse_jam(data.jam_masuk, "jam_masuk") or datetime.now()
        kendaraan = Motor(plat) if data.tipe == "motor" else Mobil(plat)
        tiket = TiketParkir(db.next_tiket_id(), kendaraan, jam_masuk)
        db.tickets[tiket.id] = tiket
        return tiket.to_dict()
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/parkir/keluar")
def kendaraan_keluar(data: KeluarCreate):
    try:
        tiket = db.tickets.get(data.tiket_id)
        if tiket is None:
            raise HTTPException(status_code=404, detail=f"Tiket dengan id {data.tiket_id} tidak ditemukan.")
        jam_keluar = _parse_jam(data.jam_keluar, "jam_keluar") or datetime.now()
        tiket.keluar(jam_keluar)
        return tiket.to_dict()
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
