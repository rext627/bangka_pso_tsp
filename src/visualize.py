import folium
import requests  # Pastikan terinstal: pip install requests


def plot_route(coords, route, map_filename="static/route_map.html",
               time_matrix=None, durations=None, names=None):
    """
    coords: list of (lat, lon)
    route: list of node-indices
    time_matrix: numpy array travel-time antar titik (menit)
    durations: dict durasi kunjungan per node (menit)
    names: list label string, misal ["User", "Tempat A", ...]
    """
    # 1. Hitung travel_times dan arrival kumulatif (menit)
    travel_times = []
    arrival = []
    t = 0
    for k, node in enumerate(route):
        if k == 0:
            travel_times.append(0)
            arrival.append(0)
        else:
            prev = route[k-1]
            seg = float(time_matrix[prev][node])
            travel_times.append(seg)
            t += seg
            arrival.append(t)
            t += durations.get(prev, 0)

    # 2. Buat peta dan marker "User" dengan warna biru
    m = folium.Map(location=coords[0], zoom_start=11)
    
    # Custom attribution text
    m.get_root().html.add_child(folium.Element("""
    <script>
        document.addEventListener('DOMContentLoaded', function() {
            var attribution = document.querySelector('.leaflet-control-attribution');
            if (attribution) {
                attribution.innerHTML = '<strong>TSP-PSO Bangka</strong> © <a href="https://smarttourbangka.my.id//bangka-tsp-pso" target="_blank">SmartTour Bangka</a>';
            }
        });
    </script>
    """))
    
    base_label = names[0] if names else "User"
    folium.Marker(
        location=coords[0],
        popup=base_label,
        tooltip=base_label,
        icon=folium.Icon(color='blue', icon='user', prefix='fa')
    ).add_to(m)

    # 3. Warna untuk setiap segmen rute (lebih kontras dan terlihat)
    route_colors = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#FF00FF', 
                   '#00FFFF', '#FF8000', '#8000FF', '#008000', '#800000',
                   '#000080', '#808000', '#800080', '#008080', '#FF0080',
                   '#80FF00', '#0080FF', '#FF8000', '#8000FF', '#00FF80']

    # 4. Warna untuk destinasi wisata (bervariasi) - akan digunakan untuk info box juga
    destination_colors = ['green', 'red', 'orange', 'purple', 'darkred', 'lightred', 
                         'beige', 'darkblue', 'darkgreen', 'cadetblue', 'darkpurple', 
                         'white', 'pink', 'lightblue', 'lightgreen', 'gray', 'black', 
                         'lightgray']
    
    # Mapping warna destinasi ke hex untuk info box
    color_mapping = {
        'green': '#28a745', 'red': '#dc3545', 'orange': '#fd7e14', 'purple': '#6f42c1',
        'darkred': '#721c24', 'lightred': '#f8d7da', 'beige': '#f5f5dc', 'darkblue': '#1e3a8a',
        'darkgreen': '#155724', 'cadetblue': '#5a9aa8', 'darkpurple': '#4a148c',
        'white': '#ffffff', 'pink': '#e83e8c', 'lightblue': '#17a2b8', 'lightgreen': '#90EE90',
        'gray': '#6c757d', 'black': '#000000', 'lightgray': '#d3d3d3'
    }

    # 5. Gambar jalur mengikuti jalan via OSRM dan tambahkan info di tengah
    for i in range(len(route)):
        a, b = route[i], route[(i+1) % len(route)]
        lat1, lon1 = coords[a]
        lat2, lon2 = coords[b]
        url = (
            f"http://router.project-osrm.org/route/v1/driving/"
            f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson"
        )
        try:
            data = requests.get(url, timeout=5).json()
            coords_seg = data['routes'][0]['geometry']['coordinates']
            segment = [(lat, lon) for lon, lat in coords_seg]
            
            # Hitung jarak dari OSRM response
            distance_km = data['routes'][0]['distance'] / 1000  # Convert to km
        except Exception:
            segment = [(lat1, lon1), (lat2, lon2)]
            # Fallback distance calculation (Euclidean)
            import math
            R = 6371  # Earth's radius in km
            lat1_rad, lon1_rad = math.radians(lat1), math.radians(lon1)
            lat2_rad, lon2_rad = math.radians(lat2), math.radians(lon2)
            dlat = lat2_rad - lat1_rad
            dlon = lon2_rad - lon1_rad
            a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
            distance_km = R * c
        
        # Pilih warna untuk segmen ini
        color_index = i % len(route_colors)
        segment_color = route_colors[color_index]
        
        # Gambar garis rute dengan warna yang berbeda dan lebih tebal
        folium.PolyLine(segment, weight=6, opacity=0.9, color=segment_color).add_to(m)
        
        # Tambahkan info jarak dan waktu di tengah segmen
        if time_matrix is not None and i < len(route) - 1:
            # Hitung titik tengah segmen
            mid_idx = len(segment) // 2
            if mid_idx < len(segment):
                mid_lat, mid_lon = segment[mid_idx]
                
                # Ambil waktu perjalanan
                travel_time = travel_times[i+1] if i+1 < len(travel_times) else 0
                
                # Format teks info
                if travel_time > 0:
                    info_text = f"{distance_km:.1f} km<br>{travel_time:.0f} min"
                else:
                    info_text = f"{distance_km:.1f} km"
                
                # Buat popup dengan info lengkap
                from_name = names[a] if names else f"Point {a}"
                to_name = names[b] if names else f"Point {b}"
                popup_text = f"<b>{from_name} → {to_name}</b><br>Jarak: {distance_km:.1f} km<br>Waktu: {travel_time:.0f} menit"
                
                # Buat tooltip dengan informasi rute
                tooltip_text = f"<b>{from_name} → {to_name}</b><br>{distance_km:.1f} km • {travel_time:.0f} min"
                
                # Tentukan warna info box berdasarkan destinasi tujuan (b)
                if b > 0:  # Bukan user
                    dest_color_index = (b - 1) % len(destination_colors)
                    dest_color_name = destination_colors[dest_color_index]
                    info_box_color = color_mapping.get(dest_color_name, '#3388ff')
                else:
                    info_box_color = '#3388ff'  # Default biru untuk user
                
                # Tambahkan marker info di tengah rute dengan warna yang sesuai destinasi
                folium.Marker(
                    location=(mid_lat, mid_lon),
                    popup=popup_text,
                    tooltip=tooltip_text,
                    icon=folium.DivIcon(
                        html=f'''
                        <div style="
                            background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(248,249,250,0.95) 100%);
                            border: 2px solid {info_box_color};
                            border-radius: 12px;
                            padding: 6px 10px;
                            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                            font-size: 10px;
                            font-weight: 600;
                            color: #2c3e50;
                            white-space: nowrap;
                            box-shadow: 0 4px 12px rgba(0,0,0,0.15), 0 2px 4px rgba(0,0,0,0.1);
                            backdrop-filter: blur(8px);
                            position: relative;
                            min-width: 60px;
                            text-align: center;
                        ">
                            <div style="
                                background: {info_box_color};
                                color: white;
                                border-radius: 8px;
                                padding: 2px 6px;
                                margin-bottom: 2px;
                                font-size: 9px;
                                font-weight: 700;
                                text-transform: uppercase;
                                letter-spacing: 0.5px;
                            ">
                                {distance_km:.1f} km
                            </div>
                            <div style="
                                color: {info_box_color};
                                font-size: 11px;
                                font-weight: 800;
                                margin-top: 1px;
                            ">
                                {travel_time:.0f}m
                            </div>
                        </div>
                        ''',
                        icon_size=(90, 45),
                        icon_anchor=(45, 22)
                    )
                ).add_to(m)

    # 6. Tambahkan marker tiap titik dengan info waktu travel & arrival
    for idx, node in enumerate(route):
        lat, lon = coords[node]
        label = names[node] if names else str(node)
        
        # Tentukan warna dan ikon berdasarkan jenis titik
        if idx == 0:  # User (sudah dibuat di atas)
            continue
        else:  # Destinasi wisata
            # Pilih warna berdasarkan urutan destinasi
            color_index = (idx - 1) % len(destination_colors)
            marker_color = destination_colors[color_index]
            marker_icon = 'map-marker'
            icon_prefix = 'fa'
        
        if time_matrix is not None:
            seg_time = travel_times[idx]
            arr = arrival[idx]
            hrs, mins = divmod(int(arr), 60)
            popup = (
                f"{idx+1}. {label}<br>"
                f"Travel: {seg_time:.0f} menit<br>"
                f"Arrival: {hrs:02d}:{mins:02d}"
            )
        else:
            popup = f"{idx+1}. {label}"
        
        folium.Marker(
            location=(lat, lon),
            popup=popup,
            tooltip=label,
            icon=folium.Icon(color=marker_color, icon=marker_icon, prefix=icon_prefix)
        ).add_to(m)

    # 7. Simpan peta
    m.save(map_filename)

    # 8. Inject click-to-set script ke dalam HTML map
    with open(map_filename, 'r', encoding='utf8') as f:
        html = f.read()
    injection = '''
<script>
  (function() {
    // Coba temukan instance Leaflet Map
    var mapInstance = Object.values(window).find(function(v) { return v instanceof L.Map; });
    if (mapInstance) {
      mapInstance.on('click', function(e) {
        var lat = e.latlng.lat;
        var lng = e.latlng.lng;
        // Kirim data ke halaman parent
        window.parent.postMessage({lat: lat, lng: lng}, '*');
      });
      console.log('Click-to-set aktif');
    } else {
      console.warn('Leaflet Map tidak ditemukan untuk click-to-set');
    }
  })();
</script>
'''
    # Inject script sebelum closing body tag
    html = html.replace('</body>', injection + '</body>')
    
    with open(map_filename, 'w', encoding='utf8') as f:
        f.write(html)
