import requests
import math
import datetime
from PIL import Image, ImageDraw, ImageFont
import os
import uuid
import base64
from io import BytesIO

def geocode(address):
    url = f"https://nominatim.openstreetmap.org/search?q={address}&format=json"
    headers = {'User-Agent': 'HOS-App/1.0'}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if data:
            return float(data[0]['lat']), float(data[0]['lon'])
    return None, None

def get_route(coords):
    # coords is list of (lat, lon)
    # OSRM expects lon,lat
    coords_str = ";".join([f"{lon},{lat}" for lat, lon in coords])
    url = f"http://router.project-osrm.org/route/v1/driving/{coords_str}?overview=full&geometries=geojson"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if data.get('routes'):
            route = data['routes'][0]
            distance = route['distance'] / 1609.34 # meters to miles
            duration = route['duration'] / 3600.0 # seconds to hours
            geometry = route['geometry']
            return distance, duration, geometry
    return 0, 0, None

def calculate_log_sheets(current_cycle, logs_data):
    # logs_data is list of dicts: {'type': 'OFF_DUTY'|'SLEEPER'|'DRIVING'|'ON_DUTY', 'duration': hours}
    
    # Render onto blank-paper-log.png
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    log_img_path = os.path.join(base_dir, 'docs', 'blank-paper-log.png')
    
    Y_OFF_DUTY = 192
    Y_SLEEPER = 209
    Y_DRIVING = 226
    Y_ON_DUTY = 244
    
    X_START = 22
    X_END = 454
    PIXELS_PER_HOUR = (X_END - X_START) / 24.0
    
    maps = {
        'OFF_DUTY': Y_OFF_DUTY,
        'SLEEPER': Y_SLEEPER,
        'DRIVING': Y_DRIVING,
        'ON_DUTY': Y_ON_DUTY
    }
    
    sheets = []
    
    current_time_in_day = 0 # starts at midnight
    
    current_img = Image.open(log_img_path).copy()
    draw = ImageDraw.Draw(current_img)
    last_y = None
    last_x = X_START
    
    for event in logs_data:
        duration = event['duration']
        etype = event['type']
        
        while duration > 0:
            time_left_in_day = 24.0 - current_time_in_day
            segment_duration = min(duration, time_left_in_day)
            
            x1 = X_START + current_time_in_day * PIXELS_PER_HOUR
            x2 = x1 + segment_duration * PIXELS_PER_HOUR
            y = maps[etype]
            
            # draw vertical line if transferring
            if last_y is not None and last_y != y and current_time_in_day != 0:
                draw.line([(x1, last_y), (x1, y)], fill="red", width=2)
            
            # draw horizontal line
            draw.line([(x1, y), (x2, y)], fill="red", width=3)
            
            last_y = y
            last_x = x2
            
            current_time_in_day += segment_duration
            duration -= segment_duration
            
            if current_time_in_day >= 24.0: # Day ends, prepare next sheet
                buffered = BytesIO()
                current_img.save(buffered, format="PNG")
                img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
                sheets.append("data:image/png;base64," + img_str)
                
                current_img = Image.open(log_img_path).copy()
                draw = ImageDraw.Draw(current_img)
                current_time_in_day = 0
                last_x = X_START
                last_y = maps[etype] # start at same line

    # Save the last sheet if it has content
    if current_time_in_day > 0:
        buffered = BytesIO()
        current_img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        sheets.append("data:image/png;base64," + img_str)

    return sheets

def generate_hos_plan(pickup_dur, dropoff_dur, distance_total, duration_total, initial_cycle_used):
    # Very simplified HOS logic planner
    # Property, 70hr/8days.
    # Fueling: 1000 miles (approx 15-20 hours of driving). Say every 15 hours of driving.
    events = []
    
    cycle_duty = initial_cycle_used
    shift_duty = 0
    driving_shift = 0
    unbroken_driving = 0
    miles_since_fuel = 0
    
    avg_speed = distance_total / duration_total if duration_total > 0 else 60
    
    # 1 hr at pickup ON_DUTY
    events.append({'type': 'ON_DUTY', 'duration': 1.0, 'desc': 'Pickup'})
    cycle_duty += 1.0
    shift_duty += 1.0
    
    time_left = duration_total
    dist_left = distance_total
    
    while time_left > 0:
        # Determine constraints
        max_drive = 11.0 - driving_shift
        max_shift_drive = 14.0 - shift_duty
        max_unbroken = 8.0 - unbroken_driving
        max_cycle = 70.0 - cycle_duty
        
        # Drive time until fuel (assuming 1000 miles)
        dist_to_fuel = 1000 - miles_since_fuel
        time_to_fuel = dist_to_fuel / avg_speed
        
        allowed_drive = min([time_left, max_drive, max_shift_drive, max_unbroken, max_cycle, time_to_fuel])
        
        if allowed_drive > 0:
            events.append({'type': 'DRIVING', 'duration': allowed_drive, 'desc': 'Driving'})
            time_left -= allowed_drive
            driving_shift += allowed_drive
            shift_duty += allowed_drive
            unbroken_driving += allowed_drive
            cycle_duty += allowed_drive
            miles_since_fuel += allowed_drive * avg_speed
            dist_left -= allowed_drive * avg_speed
        
        # Check why we stopped
        if time_left <= 0:
            break
            
        # If we need 34 hr reset
        if cycle_duty >= 70.0:
            events.append({'type': 'OFF_DUTY', 'duration': 34.0, 'desc': '34-Hour Restart'})
            cycle_duty = 0
            shift_duty = 0
            driving_shift = 0
            unbroken_driving = 0
            continue
            
        # If we need fuel
        if miles_since_fuel >= 1000 or (time_to_fuel <= allowed_drive and time_to_fuel < time_left):
            events.append({'type': 'ON_DUTY', 'duration': 0.5, 'desc': 'Fueling'})
            miles_since_fuel = 0
            shift_duty += 0.5
            cycle_duty += 0.5
            unbroken_driving = 0
            
            # if fueling pushes shift out of bounds, take 10 hr
            if cycle_duty >= 70.0:
                events.append({'type': 'OFF_DUTY', 'duration': 34.0, 'desc': '34-Hour Restart'})
                cycle_duty = 0
                shift_duty = 0
                driving_shift = 0
                unbroken_driving = 0
            elif shift_duty >= 14.0:
                events.append({'type': 'OFF_DUTY', 'duration': 10.0, 'desc': '10-Hour Shift Break'})
                shift_duty = 0
                driving_shift = 0
                unbroken_driving = 0
            continue
            
        # If we need 30 min break
        if unbroken_driving >= 8.0:
            events.append({'type': 'OFF_DUTY', 'duration': 0.5, 'desc': '30-Minute Break'})
            unbroken_driving = 0
            shift_duty += 0.5 # Wait, OFF_DUTY doesn't pause the 14-hour clock, so shift_duty continues elapsing!
            # so shift_duty += 0.5 is correct because shift window is elapsed time
            continue
            
        # If we need 10 hr break
        if driving_shift >= 11.0 or shift_duty >= 14.0:
            events.append({'type': 'OFF_DUTY', 'duration': 10.0, 'desc': '10-Hour Shift Break'})
            shift_duty = 0
            driving_shift = 0
            unbroken_driving = 0
            continue
            
    # 1 hr at dropoff ON_DUTY
    events.append({'type': 'ON_DUTY', 'duration': 1.0, 'desc': 'Dropoff'})

    return events

def plan(data):
    curr = data.get('current_location')
    pickup = data.get('pickup_location')
    dropoff = data.get('dropoff_location')
    cycle = float(data.get('current_cycle_used_hrs', 0))
    
    cl = geocode(curr)
    pl = geocode(pickup)
    dl = geocode(dropoff)
    
    coords = []
    if cl[0]: coords.append(cl)
    if pl[0]: coords.append(pl)
    if dl[0]: coords.append(dl)
    
    if len(coords) < 2:
        return {"error": "Could not geocode one or more locations"}
        
    dist, dur, geo = get_route(coords)
    
    events = generate_hos_plan(1.0, 1.0, dist, dur, cycle)
    sheets = calculate_log_sheets(cycle, events)
    
    return {
        "distance_miles": round(dist, 2),
        "duration_hours": round(dur, 2),
        "events": events,
        "log_sheets": sheets, # Base64 images
        "geometry": geo
    }
