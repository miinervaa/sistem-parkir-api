"""Penyimpanan sementara memakai dict — tanpa database."""

from datetime import datetime

from .models import Mobil, Motor, TiketParkir

tickets: dict[int, TiketParkir] = {}

_next_tiket_id = 1


def next_tiket_id() -> int:
    global _next_tiket_id
    hasil = _next_tiket_id
    _next_tiket_id += 1
    return hasil


def tiket_aktif(plat: str):
    plat = plat.strip().upper()
    for tiket in tickets.values():
        if tiket.plat == plat and tiket.status == "parkir":
            return tiket
    return None


def seed_data():
    global _next_tiket_id
    if tickets:
        return
    # 2 kendaraan masih parkir.
    for kendaraan, jam_masuk in [
        (Motor("B 1234 ABC"), datetime(2026, 12, 1, 9, 0)),
        (Mobil("B 5678 DEF"), datetime(2026, 12, 1, 10, 30)),
    ]:
        tiket = TiketParkir(_next_tiket_id, kendaraan, jam_masuk)
        tickets[tiket.id] = tiket
        _next_tiket_id += 1
    # 1 contoh selesai — demo: Mobil 08:00 -> 13:00, 5 jam, Rp13.000.
    demo = TiketParkir(_next_tiket_id, Mobil("B 9999 XYZ"), datetime(2026, 12, 1, 8, 0))
    demo.keluar(datetime(2026, 12, 1, 13, 0))
    tickets[demo.id] = demo
    _next_tiket_id += 1


seed_data()
