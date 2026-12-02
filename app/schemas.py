from typing import Literal

from pydantic import BaseModel, Field


class MasukCreate(BaseModel):
    plat: str = Field(min_length=1)
    tipe: Literal["motor", "mobil"]
    jam_masuk: str | None = None  # ISO datetime, mis. 2026-12-01T08:00:00; kosong = sekarang


class KeluarCreate(BaseModel):
    tiket_id: int
    jam_keluar: str | None = None  # ISO datetime; kosong = sekarang
