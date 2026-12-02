"""Tes otomatis endpoint utama. Jalankan: python test_api.py"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_list_seed():
    data = client.get("/parkir").json()
    assert len(data) == 3
    assert sum(1 for t in data if t["status"] == "parkir") == 2


def test_seed_demo_mobil_13000():
    data = client.get("/parkir").json()
    demo = [t for t in data if t["plat"] == "B 9999 XYZ"][0]
    assert demo["durasi_jam"] == 5
    assert demo["total_bayar"] == 13000
    assert demo["status"] == "selesai"


def test_masuk_motor():
    r = client.post("/parkir/masuk", json={"plat": "B 1111 AAA", "tipe": "motor", "jam_masuk": "2026-12-01T09:00:00"})
    assert r.status_code == 201, r.text
    assert r.json()["jenis"] == "motor"
    assert r.json()["status"] == "parkir"


def test_masuk_plat_dobel_400():
    r = client.post("/parkir/masuk", json={"plat": "B 1111 AAA", "tipe": "motor"})
    assert r.status_code == 400


def test_keluar_mobil_demo_13000():
    # Mobil masuk 08:00, keluar 13:00 -> 5 jam x tarif mobil = 5000 + 4*2000 = 13000.
    masuk = client.post("/parkir/masuk", json={"plat": "B 2222 BBB", "tipe": "mobil", "jam_masuk": "2026-12-01T08:00:00"})
    assert masuk.status_code == 201, masuk.text
    tiket_id = masuk.json()["id"]
    r = client.post("/parkir/keluar", json={"tiket_id": tiket_id, "jam_keluar": "2026-12-01T13:00:00"})
    assert r.status_code == 200, r.text
    assert r.json()["durasi_jam"] == 5
    assert r.json()["total_bayar"] == 13000
    assert r.json()["status"] == "selesai"


def test_keluar_motor_79_menit_dibulatkan_2_jam():
    masuk = client.post("/parkir/masuk", json={"plat": "B 3333 CCC", "tipe": "motor", "jam_masuk": "2026-12-01T09:00:00"})
    tiket_id = masuk.json()["id"]
    r = client.post("/parkir/keluar", json={"tiket_id": tiket_id, "jam_keluar": "2026-12-01T10:19:00"})
    assert r.status_code == 200, r.text
    assert r.json()["durasi_jam"] == 2
    assert r.json()["total_bayar"] == 3000


def test_keluar_dua_kali_400():
    masuk = client.post("/parkir/masuk", json={"plat": "B 4444 DDD", "tipe": "motor", "jam_masuk": "2026-12-01T09:00:00"})
    tiket_id = masuk.json()["id"]
    assert client.post("/parkir/keluar", json={"tiket_id": tiket_id, "jam_keluar": "2026-12-01T10:00:00"}).status_code == 200
    r = client.post("/parkir/keluar", json={"tiket_id": tiket_id, "jam_keluar": "2026-12-01T11:00:00"})
    assert r.status_code == 400


def test_keluar_tiket_tidak_ada_404():
    assert client.post("/parkir/keluar", json={"tiket_id": 999}).status_code == 404


def test_keluar_jam_salah_400():
    masuk = client.post("/parkir/masuk", json={"plat": "B 5555 EEE", "tipe": "mobil", "jam_masuk": "2026-12-01T10:00:00"})
    tiket_id = masuk.json()["id"]
    r = client.post("/parkir/keluar", json={"tiket_id": tiket_id, "jam_keluar": "2026-12-01T09:00:00"})
    assert r.status_code == 400


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn()
            print(f"OK: {nama}")
    print("Semua tes lolos.")
