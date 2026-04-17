import { useState } from 'react';
import axios from 'axios';
import { MapContainer, TileLayer, Polyline, Marker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

function RecenterControl({ bounds }: { bounds: any }) {
  const map = useMap();
  return (
    <div className="leaflet-top leaflet-right" style={{ top: '70px', right: '10px' }}>
      <div className="leaflet-control custom-recenter-container">
        <a
          href="#"
          onClick={(e) => {
            e.preventDefault();
            map.fitBounds(bounds, { padding: [50, 50] });
          }}
          title="Recenter Route"
          className="custom-recenter-btn"
        >
          🎯
        </a>
      </div>
    </div>
  );
}

function App() {
  const [formData, setFormData] = useState({
    current_location: '',
    pickup_location: '',
    dropoff_location: '',
    current_cycle_used_hrs: ''
  });

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');

  const formatDuration = (hours: number) => {
    const h = Math.floor(hours);
    const m = Math.round((hours - h) * 60);
    if (h > 0 && m > 0) return `${h}h ${m}m`;
    if (h > 0) return `${h}h`;
    return `${m}m`;
  };

  const getEventBadge = (type: string) => {
    switch (type) {
      case 'DRIVING': return { color: '#3b82f6', bg: 'rgba(59, 130, 246, 0.1)', icon: '🚚' };
      case 'OFF_DUTY': return { color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)', icon: '☕' };
      case 'ON_DUTY': return { color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)', icon: '📋' };
      case 'SLEEPER': return { color: '#8b5cf6', bg: 'rgba(139, 92, 246, 0.1)', icon: '🛏️' };
      default: return { color: '#94a3b8', bg: 'rgba(148, 163, 184, 0.1)', icon: '⏱️' };
    }
  };

  const handleChange = (e: any) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e: any) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const apiUrl = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
      const res = await axios.post(`${apiUrl}/api/plan/`, {
        ...formData,
        current_cycle_used_hrs: formData.current_cycle_used_hrs ? parseFloat(formData.current_cycle_used_hrs) : 0
      });
      setResult(res.data);
    } catch (err: any) {
      setError(err.response?.data?.error || 'Something went wrong while routing.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1>HOS Route Planner</h1>
        <p>FMCSA Compliant Route and ELD Log Generator</p>
      </header>

      <div className="main-grid">
        <div className="glass-panel">
          <h2>📍 Trip Details</h2>
          <form onSubmit={handleSubmit} style={{ marginTop: '1.5rem' }}>
            <div className="form-group">
              <label>Current Location</label>
              <input type="text" name="current_location" value={formData.current_location} onChange={handleChange} className="form-input" required placeholder="e.g. Los Angeles, CA" />
            </div>
            <div className="form-group">
              <label>Pickup Location</label>
              <input type="text" name="pickup_location" value={formData.pickup_location} onChange={handleChange} className="form-input" required placeholder="e.g. Phoenix, AZ" />
            </div>
            <div className="form-group">
              <label>Dropoff Location</label>
              <input type="text" name="dropoff_location" value={formData.dropoff_location} onChange={handleChange} className="form-input" required placeholder="e.g. Dallas, TX" />
            </div>
            <div className="form-group">
              <label>Current Cycle Used (Hrs)</label>
              <input type="number" step="0.1" name="current_cycle_used_hrs" value={formData.current_cycle_used_hrs} onChange={handleChange} className="form-input" placeholder="e.g. 5.5" />
            </div>

            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? <div className="loader"></div> : 'Generate Trip Plan'}
            </button>
          </form>
          {error && <div style={{ color: '#ef4444', marginTop: '1rem' }}>{error}</div>}
        </div>

        <div className="glass-panel" style={{ display: 'flex', flexDirection: 'column' }}>
          <h2>🗺️ Route Map</h2>
          <div style={{ marginTop: '1.5rem', flex: 1 }}>
            {result?.geometry ? (
              <div className="map-container">
                <MapContainer center={[result.geometry.coordinates[0][1], result.geometry.coordinates[0][0]]} zoom={5} bounds={result.geometry.coordinates.map((c: any) => [c[1], c[0]])} style={{ height: '100%', width: '100%' }}>
                  <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
                  <Polyline positions={result.geometry.coordinates.map((c: any) => [c[1], c[0]])} color="blue" weight={4} />
                  <Marker position={[result.geometry.coordinates[0][1], result.geometry.coordinates[0][0]]}>
                    <Popup>Start / Current</Popup>
                  </Marker>
                  <Marker position={[result.geometry.coordinates[result.geometry.coordinates.length - 1][1], result.geometry.coordinates[result.geometry.coordinates.length - 1][0]]}>
                    <Popup>Dropoff</Popup>
                  </Marker>
                  <RecenterControl bounds={result.geometry.coordinates.map((c: any) => [c[1], c[0]])} />
                </MapContainer>
              </div>
            ) : (
              <div className="map-container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8' }}>
                <p>Fill out the form to see the route.</p>
              </div>
            )}
          </div>

          {result && (
            <div className="stats-grid" style={{ marginTop: '1.5rem' }}>
              <div className="stat-card">
                <div className="stat-icon">🛣️</div>
                <div className="stat-info">
                  <span className="stat-label">Total Distance</span>
                  <span className="stat-value">{result.distance_miles} <small>mi</small></span>
                </div>
              </div>
              <div className="stat-card">
                <div className="stat-icon">⏱️</div>
                <div className="stat-info">
                  <span className="stat-label">Driving Time</span>
                  <span className="stat-value">{result.duration_hours} <small>hrs</small></span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {result && (
        <div className="results-section main-grid">
          <div className="glass-panel">
            <h2>📅 HOS Schedule</h2>
            <div className="events-timeline">
              {result.events.map((ev: any, idx: number) => {
                const badge = getEventBadge(ev.type);
                return (
                  <div key={idx} className="event-item">
                    <div className="event-dot" style={{ backgroundColor: badge.color, boxShadow: `0 0 8px ${badge.color}` }}></div>
                    <div className="event-content">
                      <div className="event-header">
                        <span className="event-badge" style={{ color: badge.color, backgroundColor: badge.bg }}>
                          <span className="event-icon">{badge.icon}</span>
                          {ev.type.replace('_', ' ')}
                        </span>
                        <span className="event-dur">{formatDuration(ev.duration)}</span>
                      </div>
                      <div className="event-desc">{ev.desc}</div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="glass-panel">
            <h2>📝 Generated ELD Logs</h2>
            <div className="log-sheets-container">
              {result.log_sheets.map((sheet: string, idx: number) => (
                <div key={idx} className="log-day-wrapper">
                  <h3>🗓️ Day {idx + 1}</h3>
                  <img src={sheet} alt={`Log Sheet Day ${idx + 1}`} className="log-sheet" />
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
