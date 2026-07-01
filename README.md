# Redis Caching Exercise — Weather API

Implementasi caching sederhana dengan Redis untuk mengurangi response time API yang lambat.

---

## Struktur Project

```
redis-cache-exercise/
├── docker-compose.yml   # Setup Redis
├── requirements.txt
├── weather_api.py        # Fungsi get_weather() dengan caching
├── test_cache.py          # Script testing perbandingan waktu
├── cache_report.md        # Dokumentasi lengkap + jawaban pertanyaan
└── README.md
```

---

## Cara Menjalankan

**1. Jalankan Redis lewat Docker**
```bash
docker compose up -d
```

Verifikasi Redis jalan:
```bash
docker compose exec redis redis-cli ping
# Output: PONG
```

**2. Install dependencies Python**
```bash
pip install -r requirements.txt
```

**3. Jalankan test**
```bash
python test_cache.py
```

Hasil yang diharapkan: panggilan pertama ~2 detik (cache miss), panggilan kedua mendekati 0 detik (cache hit).

---

## Cara Kerja Caching

`get_weather(city)` di `weather_api.py` menerapkan **Cache-Aside Pattern**:

1. Cek dulu apakah data kota tersebut ada di Redis (`GET weather:<city>`)
2. Kalau ada → langsung return dari cache (cepat, tidak panggil API)
3. Kalau tidak ada → jalankan kode asli (sleep 2 detik + request API), simpan hasilnya ke Redis dengan TTL 5 menit (`SET ... EX 300`), lalu return hasilnya

Detail lengkap, output test, Redis commands yang dipakai, dan jawaban pertanyaan ada di **`cache_report.md`**.

---

## Verifikasi Manual via Redis CLI

```bash
docker compose exec redis redis-cli

KEYS weather:*
GET weather:jakarta
TTL weather:jakarta
```

---
