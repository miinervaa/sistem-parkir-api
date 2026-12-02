# API Sistem Parkir — Motor & Mobil

Proyek mikro untuk tugas Pemrograman (API) dan Docker. Simple, tanpa database: data disimpan di memori (dict Python), kembali ke seed awal saat server di-restart.

## Identitas Mahasiswa

- Nama: Muhammad Naufal Hidayat
- NIM: 2371020138
- Kelas: 7B

## Link

- Repositori GitHub: (isi setelah upload)
- Video Tutorial (Google Drive, akses "Siapa saja yang memiliki link"): (isi setelah upload)

## Yang dibuat

- **OOP (3 pilar):** Inheritance `Kendaraan` → `Motor` / `Mobil`; Encapsulation `_plat` lewat @property; Polymorphism `hitung_biaya()` berbeda per jenis.
- **Tarif:** Motor Rp2.000 jam pertama + Rp1.000/jam berikut; Mobil Rp5.000 jam pertama + Rp2.000/jam berikut. Durasi dibulatkan ke atas per jam.
- **REST API JSON:** `GET /`, `GET /health`, `GET /parkir`, `GET /parkir/{id}`, `POST /parkir/masuk`, `POST /parkir/keluar`, frontend di `/ui`, dokumentasi di `/docs`.
- **Error handling:** 400 plat masih parkir / keluar dua kali / jam keluar salah; 404 tiket tidak ada; 422 validasi; 500 global.
- **Docker:** `Dockerfile` + `docker-compose.yml`.

## Demo utama

Mobil masuk `2026-12-01T08:00:00`, keluar `2026-12-01T13:00:00` → 5 jam → Rp5.000 + 4 × Rp2.000 = **Rp13.000**.

Motor 79 menit dibulatkan jadi 2 jam → Rp2.000 + Rp1.000 = **Rp3.000**.

## Menjalankan

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# Buka http://127.0.0.1:8000/ui dan http://127.0.0.1:8000/docs
```

Tes otomatis:

```bash
python test_api.py
```

Docker:

```bash
docker build -t parkir-api .
docker run -p 8000:8000 parkir-api
# atau: docker compose up --build
```
