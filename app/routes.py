import os
import numpy as np
import pandas as pd
from flask import Blueprint, render_template, request
from src.data_loader import load_nodes
from src.pso_tsp import run_pso
from src.visualize import plot_route
from src.utils import build_distance_matrix
from datetime import datetime

main_bp = Blueprint('main', __name__)
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data'))
STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')

@main_bp.route('/', methods=['GET', 'POST'])
def index():
    # Load data
    df = load_nodes(os.path.join(DATA_DIR, 'nodes.csv'))
    locations = df[['id', 'name', 'lat', 'lon']].to_dict(orient='records')

    # Form inputs
    location_choice = request.form.get('location_choice', 'manual')
    user_lat = request.form.get('user_lat')
    user_lon = request.form.get('user_lon')
    selected_ids = request.form.getlist('manual_locations') or []

    # Initialize template variables
    error_start = None
    error_manual = None
    error_auto = None
    table_html = ''
    time_table_html = ''
    best = []
    total_dist = ''
    total_time = ''
    map_file = None
    history = None
    unit = 'km'

    if request.method == 'POST':
        # Validate start location
        if location_choice == 'manual':
            start_id = request.form.get('start_location')
            if not start_id:
                error_start = "Lokasi awal harus dipilih!"
            if not selected_ids:
                error_manual = "Pilih setidaknya satu lokasi tujuan!"
            if error_start or error_manual:
                return render_template('index.html',
                                       error_start_location=error_start,
                                       error_manual_locations=error_manual,
                                       locations=locations,
                                       current_year=datetime.now().year)
            start = df[df['id'] == int(start_id)].iloc[0]
            user_lat, user_lon = start['lat'], start['lon']
        elif location_choice == 'automatic':
            if not user_lat or not user_lon:
                error_auto = "Gagal mendapatkan lokasi otomatis."
            if not selected_ids:
                error_manual = "Pilih setidaknya satu lokasi tujuan!"
            if error_auto or error_manual:
                return render_template('index.html',
                                       error_auto_location=error_auto,
                                       error_manual_locations=error_manual,
                                       locations=locations,
                                       current_year=datetime.now().year)
        else:
            error_auto = "Mode lokasi tidak valid."
            return render_template('index.html',
                                   error_auto_location=error_auto,
                                   locations=locations,
                                   current_year=datetime.now().year)

        # Process destinations
        selected_ids = [int(i) for i in selected_ids]
        sel = df[df['id'].isin(selected_ids)]
        if sel.empty:
            error_manual = "Pilih setidaknya satu lokasi tujuan!"
            return render_template('index.html',
                                   error_manual_locations=error_manual,
                                   locations=locations,
                                   current_year=datetime.now().year)

        # Build distance matrix
        coords = [(float(user_lat), float(user_lon))] + list(zip(sel['lat'], sel['lon']))
        D = build_distance_matrix(coords)

        # Distance table
        dist_df = pd.DataFrame(D,
                               index=["User"] + sel['name'].tolist(),
                               columns=["User"] + sel['name'].tolist())
        table_html = dist_df.to_html(classes="table table-bordered table-sm",
                                     float_format="%.2f", border=0)

        # Time matrix (minutes) and format HH:MM
        avg_speed = 40.0  # km/h
        T = D / avg_speed * 60.0
        fmt = np.vectorize(lambda x: f"{int(x//60):02d}:{int(x%60):02d}")
        time_df = pd.DataFrame(fmt(T),
                               index=["User"] + sel['name'].tolist(),
                               columns=["User"] + sel['name'].tolist())
        time_table_html = time_df.to_html(classes="table table-bordered table-sm",
                                          escape=False, border=0)

        # Compute total travel time
        # sum segment times from T using best route later

        # PSO parameters
        swarm = int(request.form.get('swarm_size', 30))
        iters = int(request.form.get('iterations', 100))
        runs = int(request.form.get('runs', 1))
        time_windows = {i: (int(o.split(':')[0])*60 + int(o.split(':')[1]),
                            int(c.split(':')[0])*60 + int(c.split(':')[1]))
                        for i,(o,c) in enumerate(zip(df['open_time'], df['close_time']))}
        durations = {i: df.loc[i, 'visit_duration'] for i in df.index}

        # Run PSO
        results = [run_pso(D, time_windows, durations, swarm_size=swarm, iters=iters)
                   for _ in range(runs)]
        best_route, history = results[-1]

        # Rotate to start at user
        if 0 in best_route:
            idx = best_route.index(0)
            best_route = best_route[idx:] + best_route[:idx]

        names = ["User"] + sel['name'].tolist()
        best = [names[i] for i in best_route]

        # Total distance
        total_dist = f"{sum(D[best_route[k], best_route[(k+1)%len(best_route)]] for k in range(len(best_route))):.2f} Km"

        # Total travel time
        segs = [T[best_route[k], best_route[(k+1)%len(best_route)]] for k in range(len(best_route))]
        total_min = sum(segs)
        h, m = divmod(int(total_min), 60)
        total_time = f"{h} jam {m} menit" if h else f"{m} menit"

        # Plot with timestamp to prevent cache
        import time
        import glob
        
        # Clean up old map files (keep only last 5)
        old_maps = glob.glob(os.path.join(STATIC_DIR, 'route_map_*.html'))
        old_maps.sort(key=os.path.getctime, reverse=True)
        for old_map in old_maps[5:]:  # Keep only last 5 files
            try:
                os.remove(old_map)
            except:
                pass
        
        timestamp = int(time.time())
        map_file = f'route_map_{timestamp}.html'
        plot_route(coords=coords, route=best_route,
                   map_filename=os.path.join(STATIC_DIR, map_file),
                   time_matrix=T, durations=durations,
                   names=names)

    # Render template
    return render_template('index.html',
                           best=best,
                           total_dist=total_dist,
                           total_travel_time=total_time,
                           map_file=map_file,
                           history=history,
                           table_html=table_html,
                           time_table_html=time_table_html,
                           unit=unit,
                           locations=locations,
                           current_year=datetime.now().year)
