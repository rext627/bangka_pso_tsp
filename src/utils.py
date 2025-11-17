import numpy as np
from math import radians, sin, cos, asin, sqrt

# Konstanta agar mudah disesuaikan
EARTH_RADIUS_KM = 6371.0
DEFAULT_PENALTY_KM_PER_MIN = 0  # penalti 0.1 km per menit keterlambatan

def compute_fitness(route, dist_matrix, time_windows=None, durations=None, penalty=DEFAULT_PENALTY_KM_PER_MIN, speed=60):
    """
    Hitung total “cost” sebuah rute (permutasi node), semua nilai dalam satuan kilometer:
      - jarak (km) antar node
      - + penalti (km) jika melanggar time windows (per menit)
    """
    total_distance = 0.0
    total_penalty  = 0.0
    t = 0  # waktu akumulasi dalam menit

    for k in range(len(route)):
        i, j = route[k], route[(k + 1) % len(route)]
        d_ij = dist_matrix[i, j]
        total_distance += d_ij
        # Menggunakan kecepatan kendaraan (misalnya 60 km/h)
        t += (d_ij / speed) * 60  # Menghitung waktu dalam menit
        
        # Jika time_windows dan durations ada, hitung penalti
        if time_windows and durations and j in time_windows:
            open_t, close_t = time_windows[j]
            t = max(t, open_t) + durations[j]
            if t > close_t:
                total_penalty += penalty * (t - close_t)

    return total_distance + total_penalty


def haversine(lat1, lon1, lat2, lon2):
    """
    Hitung jarak geodesik (km) antara dua titik (lat/lon dalam derajat) dengan formula Haversine.
    """
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return EARTH_RADIUS_KM * c


def build_distance_matrix(coords):
    """
    Bangun matriks jarak simetris (km) dari daftar koordinat lat/lon.
    Hanya menghitung satu segitiga dan mirror → O(N^2/2).
    """
    N = len(coords)
    D = np.zeros((N, N), dtype=float)
    for i in range(N):
        lat1, lon1 = coords[i]
        for j in range(i+1, N):
            d = haversine(lat1, lon1, *coords[j])
            D[i, j] = D[j, i] = d
    return D
