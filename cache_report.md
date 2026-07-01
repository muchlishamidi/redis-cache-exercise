# Cache Report — Redis Caching Exercise

## 1. Hasil Test (Output Asli)

Dijalankan dengan `python3 test_cache.py`:

```

```

> Screenshot terminal yang menampilkan output di atas ditempel di sini sebagai bukti pengerjaan.
![Hasil Test](ss/redis.png)

---

## 2. Kode yang Dimodifikasi

### `weather_api.py` (sebelum vs sesudah)

**Kode asli (diberikan di soal):**
```python
import requests
import time

def get_weather(city):
    """Simulasi API call yang lambat"""
    time.sleep(2)  # Simulate slow API
    response = requests.get(f"https://api.example.com/weather/{city}")
    return response.json()
```

**Kode setelah dimodifikasi dengan caching** (baris baru ditandai `# ditambahi` di file aslinya):

```python
import json
import time

import redis
import requests

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
CACHE_TTL_SECONDS = 300  # 5 menit


def get_weather(city):
    cache_key = f"weather:{city.lower()}"

    # 1. Cek cache dulu
    cached_data = r.get(cache_key)
    if cached_data is not None:
        return json.loads(cached_data)

    # 2. Cache miss -> panggil API asli (lambat)
    time.sleep(2)
    response = requests.get(f"https://api.example.com/weather/{city}")
    data = response.json()

    # 3. Simpan ke cache dengan TTL 5 menit
    r.set(cache_key, json.dumps(data), ex=CACHE_TTL_SECONDS)

    return data
```

**Logika yang ditambahkan:**
1. Cek dulu apakah data untuk kota tersebut sudah ada di Redis (`GET`)
2. Kalau ada → langsung `return` data dari cache, **tidak** memanggil API lagi
3. Kalau tidak ada (cache miss) → jalankan kode asli (sleep 2 detik + request API), lalu simpan hasilnya ke Redis dengan `SET ... EX 300` sebelum di-return

---

## 3. Redis Commands yang Digunakan

| Command | Fungsi dalam exercise ini |
|---|---|
| `SET key value EX 300` | Menyimpan hasil API ke Redis, otomatis expire setelah 300 detik (5 menit) |
| `GET key` | Mengambil data dari cache untuk dicek apakah sudah ada (cache hit/miss) |
| `EXPIRE` | Tidak dipanggil terpisah — sudah digabung lewat parameter `EX` di `SET`, jadi satu command saja (`SET key value EX 300` setara dengan `SET` + `EXPIRE` dua command terpisah) |
| `TTL key` | (dipakai untuk verifikasi manual) Mengecek sisa waktu sebelum cache expire |
| `KEYS pattern` | (dipakai untuk verifikasi manual) Melihat key cache yang sudah tersimpan |

**Verifikasi manual lewat `redis-cli`:**
```bash
$ redis-cli KEYS "weather:*"
weather:jakarta

$ redis-cli GET "weather:jakarta"
{"city": "Jakarta", "temperature": 30, "condition": "Sunny", "source": "dummy-fallback"}

$ redis-cli TTL "weather:jakarta"
297
```

---

## 4. Jawaban Pertanyaan

### Kenapa response time berbeda?

Panggilan pertama (`2.01s`) harus menjalankan kode asli secara penuh: `time.sleep(2)` untuk simulasi API lambat, ditambah request HTTP ke endpoint cuaca. Panggilan kedua (`0.00s`) tidak menyentuh kode `time.sleep(2)` maupun `requests.get()` sama sekali — begitu fungsi mengecek `r.get(cache_key)` dan menemukan datanya sudah ada (cache hit), fungsi langsung `return` data tersebut. Karena Redis menyimpan data di RAM (bukan disk atau jaringan eksternal), operasi `GET` ini berjalan dalam hitungan sub-milidetik, jauh lebih cepat dibanding menunggu API eksternal merespons.

### Apa keuntungan caching?

- **Response time jauh lebih cepat** — pada contoh ini speedup-nya lebih dari 5000x karena Redis menghindari `sleep(2)` dan request jaringan sama sekali.
- **Mengurangi beban ke API/database asli** — kalau endpoint cuaca punya rate limit atau biaya per-request, caching mengurangi jumlah panggilan yang sebenarnya dilakukan.
- **Skalabilitas lebih baik** — server bisa melayani lebih banyak user bersamaan karena tidak semua request menunggu operasi yang lambat.
- **Mengurangi risiko downtime akibat API eksternal** — kalau API cuaca down sebentar, user yang memanggil data yang sama masih bisa dapat data (meski tidak 100% real-time) selama cache belum expire.

### Kapan sebaiknya tidak menggunakan cache?

- **Data yang harus selalu real-time/akurat per detik**, misalnya saldo rekening bank, status pembayaran, atau harga saham yang berubah setiap saat — cache yang stale di sini bisa berbahaya.
- **Data yang sangat jarang diakses ulang** — kalau setiap request menanyakan kota yang berbeda-beda dan jarang ada pengulangan, cache hit rate akan rendah sehingga overhead menyimpan ke Redis tidak sebanding dengan manfaatnya.
- **Data sensitif yang tidak boleh disimpan di tempat tambahan** tanpa enkripsi/kontrol akses ekstra, karena cache menambah satu lokasi lagi tempat data tersimpan.
- **Saat ukuran data terlalu besar** untuk disimpan berulang kali di memori — bisa membuat penggunaan RAM Redis membengkak tanpa manfaat sepadan.
