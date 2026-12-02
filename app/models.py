"""
Model OOP Sistem Parkir — tanpa database (data di memori).

Pilar OOP (3):
1. Encapsulation : _plat lewat @property + setter validasi (huruf besar).
2. Inheritance    : Motor dan Mobil mewarisi Kendaraan.
3. Polymorphism   : hitung_biaya() berbeda tiap tipe kendaraan, dipanggil
   lewat objek Kendaraan yang sama di class TiketParkir.
"""

import math
from datetime import datetime


class Kendaraan:
    def __init__(self, plat: str):
        self._plat = ""
        self.plat = plat
        self.tarif_jam_pertama = 0
        self.tarif_jam_berikut = 0
        self.jenis = "kendaraan"

    @property
    def plat(self) -> str:
        return self._plat

    @plat.setter
    def plat(self, nilai: str):
        nilai = (nilai or "").strip().upper()
        if not nilai:
            raise ValueError("Plat nomor tidak boleh kosong.")
        self._plat = nilai

    def hitung_biaya(self, durasi_jam: int) -> int:
        raise NotImplementedError("Method ini harus di-override oleh anak class.")

    def to_dict(self) -> dict:
        return {
            "plat": self._plat, "jenis": self.jenis,
            "tarif_jam_pertama": self.tarif_jam_pertama,
            "tarif_jam_berikut": self.tarif_jam_berikut,
        }


class Motor(Kendaraan):
    """Rp2.000 jam pertama, Rp1.000/jam berikut."""

    def __init__(self, plat: str):
        super().__init__(plat)
        self.jenis = "motor"
        self.tarif_jam_pertama = 2000
        self.tarif_jam_berikut = 1000

    def hitung_biaya(self, durasi_jam: int) -> int:
        jam = max(1, durasi_jam)
        return self.tarif_jam_pertama + (jam - 1) * self.tarif_jam_berikut


class Mobil(Kendaraan):
    """Rp5.000 jam pertama, Rp2.000/jam berikut."""

    def __init__(self, plat: str):
        super().__init__(plat)
        self.jenis = "mobil"
        self.tarif_jam_pertama = 5000
        self.tarif_jam_berikut = 2000

    def hitung_biaya(self, durasi_jam: int) -> int:
        jam = max(1, durasi_jam)
        return self.tarif_jam_pertama + (jam - 1) * self.tarif_jam_berikut


class TiketParkir:
    """Satu tiket parkir. Biaya dihitung saat keluar, durasi dibulatkan ke atas per jam."""

    def __init__(self, id_tiket: int, kendaraan: Kendaraan, jam_masuk: datetime):
        self.id = id_tiket
        self.kendaraan = kendaraan
        self.plat = kendaraan.plat
        self.jenis = kendaraan.jenis
        self.jam_masuk = jam_masuk
        self.jam_keluar = None
        self.durasi_jam = None
        self.total_bayar = 0
        self.status = "parkir"  # parkir / selesai

    def keluar(self, jam_keluar: datetime):
        if self.status != "parkir":
            raise ValueError("Tiket ini sudah selesai.")
        if jam_keluar <= self.jam_masuk:
            raise ValueError("Jam keluar harus setelah jam masuk.")
        detik = (jam_keluar - self.jam_masuk).total_seconds()
        self.durasi_jam = max(1, math.ceil(detik / 3600))
        # Polymorphism: Motor dan Mobil menghitung biaya dengan tarif berbeda.
        self.total_bayar = self.kendaraan.hitung_biaya(self.durasi_jam)
        self.jam_keluar = jam_keluar
        self.status = "selesai"
        return self

    def to_dict(self) -> dict:
        return {
            "id": self.id, "plat": self.plat, "jenis": self.jenis,
            "tarif_jam_pertama": self.kendaraan.tarif_jam_pertama,
            "tarif_jam_berikut": self.kendaraan.tarif_jam_berikut,
            "jam_masuk": self.jam_masuk.isoformat(timespec="minutes"),
            "jam_keluar": self.jam_keluar.isoformat(timespec="minutes") if self.jam_keluar else None,
            "durasi_jam": self.durasi_jam, "total_bayar": self.total_bayar,
            "status": self.status,
        }
