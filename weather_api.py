import json  # ditambahi - untuk serialize/deserialize data ke Redis
import time

import redis  # ditambahi - client Redis
import requests

# ditambahi - koneksi ke Redis
# host='localhost' karena script dijalankan dari luar Docker (host machine).
# Kalau dijalankan di dalam container lain, ganti host='redis' (nama service).
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

CACHE_TTL_SECONDS = 300  # ditambahi - 5 menit, sesuai requirement soal


def get_weather(city):
    """
    Mengambil data cuaca untuk sebuah kota.

    Cache-Aside Pattern:
    1. Cek dulu apakah data sudah ada di Redis (cache hit)
    2. Kalau ada -> langsung return dari cache, tidak panggil API (cepat)
    3. Kalau tidak ada (cache miss) -> panggil API asli (lambat, simulasi
       sleep 2 detik), simpan hasilnya ke Redis dengan TTL 5 menit, lalu
       kembalikan hasilnya
    """
    cache_key = f"weather:{city.lower()}"  # ditambahi

    # ditambahi - STEP 1: Cek cache dulu
    cached_data = r.get(cache_key)
    if cached_data is not None:
        print(f"[CACHE HIT] Data '{city}' diambil dari Redis, tidak panggil API.")
        return json.loads(cached_data)

    # ditambahi - STEP 2: Cache miss -> panggil API asli (lambat)
    print(f"[CACHE MISS] Data '{city}' tidak ada di cache, memanggil API...")
    time.sleep(2)  # Simulate slow API

    # Catatan: 'https://api.example.com/weather/{city}' adalah URL contoh dari
    # soal (tidak benar-benar ada / tidak bisa diakses). Supaya script tetap
    # bisa dijalankan dan ditest end-to-end, request asli dibungkus try/except
    # dengan fallback data dummy jika gagal terhubung.
    try:
        response = requests.get(f"https://api.example.com/weather/{city}", timeout=3)
        data = response.json()
    except requests.exceptions.RequestException:
        data = {"city": city, "temperature": 30, "condition": "Sunny", "source": "dummy-fallback"}

    # ditambahi - STEP 3: Simpan hasil ke Redis dengan TTL 5 menit (EXPIRE)
    r.set(cache_key, json.dumps(data), ex=CACHE_TTL_SECONDS)

    return data
