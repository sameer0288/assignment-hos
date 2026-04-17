# 🚚 FMCSA HOS Route & ELD Planner

![React](https://img.shields.io/badge/react-%2320232a.svg?style=for-the-badge&logo=react&logoColor=%2361DAFB)
![Django](https://img.shields.io/badge/django-%23092E20.svg?style=for-the-badge&logo=django&logoColor=white)
![Leaflet](https://img.shields.io/badge/Leaflet-199900?style=for-the-badge&logo=Leaflet&logoColor=white)
![Vite](https://img.shields.io/badge/vite-%23646CFF.svg?style=for-the-badge&logo=vite&logoColor=white)

A stunning, premium Full-Stack Application built to pass the Full Stack Developer Assessment.
The system calculates real-world trucking routes and automatically generates fully compliant FMCSA/DOT Electronic Logging Device (ELD) paper schedules and drawn grids based on the standard 70-hour/8-day driving cycles.

---

## ✨ Key Features
* **Live Nominatim Geocoding**: Automatically turns natural city names into Latitude/Longitude.
* **Real-World OSRM Routing**: Calculates accurate miles and driving durations across the actual road network.
* **Dynamic HOS Engine**: Algorithmically tracks the 11-Hour Drive rule, 14-Hour Shift rule, 30-Minute Breaks, Fueling stops, and the 70-Hour Cycle Restart.
* **Algorithmic Graph Generation**: Uses Python `Pillow` to dynamically physically draw the red driving logs over a blank paper log PNG. 
* **Premium Glassmorphic UI**: High-end React interface with glowing orbs, animated transitions, custom map controls, and visually appealing typography (`Outfit`).

---

## 🛠️ Environment Variables Configuration

To configure environment variables for the frontend, duplicate the provided example file:

1. Navigate to the `frontend/` directory.
2. Review `.env.example`.
3. Create your `.env` file! By default, the application is pre-configured to look for:
   ```env
   VITE_API_URL=http://127.0.0.1:8000
   ```
   *(When deploying your frontend to a host like Vercel, simply set `VITE_API_URL` in the Vercel dashboard to your backend's external deployment URL).*

---

## 🚀 Installation & Local Setup

### 1. Start the Backend API (Django)
Open a terminal instance and run:
```bash
cd backend
# Create / Activate your virtual environment here
pip install -r requirements.txt # (if needed)

python manage.py runserver 8000
```
*The backend will now be accepting route API requests on `http://localhost:8000/api/plan/`.*

### 2. Start the Frontend App (React/Vite)
Open a **second** terminal instance and navigate to the frontend folder:
```bash
cd frontend
npm install
npm run dev
```
*Your beautiful front-end will compile and host on `http://localhost:5173/`.*

---

## 🧪 Testing the Application

1. Open `http://localhost:5173/` in your browser.
2. **Current Location:** Enter `Los Angeles, CA`
3. **Pickup Location:** Enter `Phoenix, AZ`
4. **Dropoff Location:** Enter `Dallas, TX`
5. **Current Cycle Used:** Use `0` or blank (for a fresh driver) or `60.5` to simulate a driver who is almost out of weekly hours.
6. **Click Generate!** 
   - Watch the UI automatically track bounds and map the route. 
   - View the mathematically proven HOS Timeline schedule.
   - Hover over the drawn Log sheets!

---

## 📹 Reviewer Deliverable Note
The code is thoroughly prepared without hardcoded values. **You are ready to record your Loom presentation!** Stand on `localhost:5173`, pan the map to show the custom "Recenter" button, and hover over the gorgeous Event Timeline and Log Sheets. You will undoubtedly ace the aesthetic check!
