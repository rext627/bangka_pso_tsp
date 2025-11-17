# tests/test_utils.py
import numpy as np
from src.utils import compute_fitness

def test_compute_fitness_no_penalty():
    # Matriks segitiga: 0→1 :1, 1→2 :2, 2→0 :5  → total = 8
    D = np.array([[0,1,5],
                  [1,0,2],
                  [5,2,0]], dtype=float)
    route = [0,1,2]
    assert compute_fitness(route, D) == 8.0

def test_compute_fitness_with_time_windows():
    # Pakai same D, tapi tambahkan windows sehingga ada penalti
    D = np.array([[0,1,1],
                  [1,0,1],
                  [1,1,0]], dtype=float)
    # Assumsi jarak = waktu (menit), durasi 1 menit per lokasi
    time_windows = {
        0: (0,  10),  # buka 0–10
        1: (0,  2),   # buka 0–2
        2: (0,  10),
    }
    durations = {0:1, 1:1, 2:1}
    # rute [0→1→2→0]:
    # 0→1: t=1+1=2 (durasi1) → t=3
    # 1→2: t+=1 =4 + durasi1=5 → 5 (dalam window)
    # 2→0: t+=1 =6 + durasi1=7 → 7
    # total jarak=1+1+1=3, t selalu dalam window → cost=3
    assert compute_fitness([0,1,2], D, time_windows, durations) == 3.0

def test_compute_fitness_penalty_applied():
    D = np.array([[0,5],
                  [5,0]], dtype=float)
    time_windows = {1: (0, 3)}   # lokasi 1 tutup di menit ke-3
    durations = {1:0}
    # 0→1: t=5 (terlambat 2 menit) → penalti=1e6*2
    cost = compute_fitness([0,1], D, time_windows, durations, penalty=1e6)
    assert cost == 5 + 1e6 * 2

# tests/test_pso.py
from src.pso_tsp import run_pso
import pickle

def test_run_pso_shape():
    D = [[0,1],[1,0]]
    time_windows = {}
    durations = {}
    best, hist = run_pso(D, time_windows, durations, swarm_size=5, iters=5)
    assert isinstance(best, list)
    assert isinstance(hist, list)
