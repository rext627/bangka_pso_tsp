import numpy as np
from pyswarms.single import GlobalBestPSO
from src.utils import compute_fitness

def vector_to_route(x):
    """Ubah vektor kontinu ke permutasi via argsort."""
    return list(np.argsort(x))

def objective_function(x, dist_matrix, time_windows=None, durations=None):
    """Hitung fitness untuk setiap partikel."""
    n_particles = x.shape[0]
    fitness = np.zeros(n_particles)
    
    for i in range(n_particles):
        route = vector_to_route(x[i])
        # Pastikan compute_fitness menangani dengan benar jika time_windows dan durations None
        fitness[i] = compute_fitness(route, dist_matrix, time_windows, durations)
    
    return fitness

def run_pso(dist_matrix, time_windows=None, durations=None,
            swarm_size=30, iters=100, dim=None):
    # konversi ke numpy array agar .shape tersedia
    dist_matrix = np.array(dist_matrix)
    if dim is None:
        dim = dist_matrix.shape[0]
    
    options = {'c1':1.5, 'c2':1.5, 'w':0.7}
    optimizer = GlobalBestPSO(n_particles=swarm_size,
                              dimensions=dim,
                              options=options)
    
    # Jalankan optimisasi
    cost, pos = optimizer.optimize(
        objective_function,
        iters,
        dist_matrix=dist_matrix,
        time_windows=time_windows,  # Jika time_windows tidak ada, akan diterima sebagai None
        durations=durations,  # Jika durations tidak ada, akan diterima sebagai None
        verbose=False
    )
    
    # Ubah hasil optimasi ke rute yang benar
    best_route = vector_to_route(pos)
    return best_route, optimizer.cost_history
