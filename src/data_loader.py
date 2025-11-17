import pandas as pd
import osmnx as ox
import networkx as nx
import numpy as np
import pickle
from geopy.geocoders import Nominatim

# Fungsi untuk mendapatkan lokasi pengguna
def get_user_location():
    """
    Fungsi untuk mendapatkan lokasi pengguna.
    Akan mengembalikan koordinat lat, lon dari lokasi yang ditentukan (atau fallback ke Jakarta jika gagal).
    """
    geolocator = Nominatim(user_agent="myGeocoder")
    try:
        # Gantilah dengan alamat atau lokasi yang diinginkan
        location = geolocator.geocode("alamat atau lokasi Anda")  # Ganti dengan alamat atau koordinat tertentu
        
        if location is None:
            # Lokasi fallback jika geolocator gagal
            print("Lokasi tidak ditemukan, menggunakan lokasi fallback default.")
            return -6.2088, 106.8456  # Koordinat Jakarta (ganti dengan lokasi default yang diinginkan)
        
        return location.latitude, location.longitude
    except Exception as e:
        print(f"Terjadi kesalahan saat mendapatkan lokasi: {e}")
        return -6.2088, 106.8456  # Koordinat Jakarta (ganti dengan lokasi default yang diinginkan)

def load_nodes(path="data/nodes.csv"):
    """
    Fungsi untuk memuat data lokasi dari file CSV.
    """
    df = pd.read_csv(path)
    return df

def build_distance_matrix(df, graph_radius=20000):
    """
    Fungsi untuk membangun matriks jarak berdasarkan lokasi pengguna dan lokasi-lokasi dalam dataset.
    """
    coords = df[['lat', 'lon']].values
    center = coords.mean(axis=0)  # Pusatkan graph di sekitar titik tengah lokasi-lokasi yang ada
    G = ox.graph_from_point(center, dist=graph_radius, network_type='drive')
    
    # Dapatkan lokasi pengguna
    user_lat, user_lon = get_user_location()  # Menggunakan lokasi fallback jika geolocator gagal
    user_coords = [(user_lat, user_lon)]  # Lokasi pengguna
    
    # Tambahkan lokasi pengguna ke dalam daftar koordinat
    all_coords = user_coords + list(coords)
    
    # Gunakan nearest_nodes dan terima lon, lat untuk node
    nodes = [ox.nearest_nodes(G, lon, lat) for lat, lon in all_coords]
    n = len(nodes)
    D = np.zeros((n, n))  # Matriks jarak kosong
    
    # Hitung matriks jarak antara setiap node
    for i in range(n):
        for j in range(n):
            if i == j:
                D[i, j] = 0
            else:
                D[i, j] = nx.shortest_path_length(G, nodes[i], nodes[j], weight='length')
    
    return D

if __name__ == "__main__":
    df = load_nodes()
    D = build_distance_matrix(df)
    
    # Simpan matriks jarak ke file pickle untuk penggunaan lebih lanjut
    with open("data/distance_matrix.pkl", "wb") as f:
        pickle.dump(D, f)
    
    print("Built distance matrix:", D.shape)

    # Quick-check: Tampilkan bagian dari matriks jarak
    print("\nSample of D (first 3×3 block):")
    print(D[:3, :3])
    print("\nStatistics — min, max, mean:", D.min(), D.max(), D.mean())
