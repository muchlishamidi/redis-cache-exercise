import time

from weather_api import get_weather

print("=" * 50)
print("TEST REDIS CACHING - Weather API")
print("=" * 50)

# First call - should be slow (2 seconds, cache miss)
print("\n--- Panggilan 1 (diharapkan lambat) ---")
start = time.time()
result1 = get_weather("Jakarta")
time1 = time.time() - start
print(f"First call: {time1:.2f}s")
print(f"Result: {result1}")

# Second call - should be fast (< 0.1 second, cache hit)
print("\n--- Panggilan 2 (diharapkan cepat, dari cache) ---")
start = time.time()
result2 = get_weather("Jakarta")
time2 = time.time() - start
print(f"Second call (cached): {time2:.2f}s")
print(f"Result: {result2}")

# Ringkasan perbandingan
print("\n" + "=" * 50)
print("RINGKASAN")
print("=" * 50)
print(f"Panggilan 1 (tanpa cache) : {time1:.2f}s")
print(f"Panggilan 2 (dengan cache): {time2:.2f}s")
print(f"Speedup                  : {time1 / time2:.0f}x lebih cepat")

# Third call after 5 minutes - should be slow again
# (mahasiswa tidak perlu menunggu 5 menit, cukup jelaskan di cache_report.md)
print("\nCatatan: Setelah 300 detik (5 menit), cache akan otomatis expire")
print("(TTL/EXPIRE di Redis), sehingga panggilan berikutnya akan lambat")
print("lagi seperti panggilan pertama (cache miss -> panggil API ulang).")
