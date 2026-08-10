import React, { useEffect } from 'react';
import {
  MapContainer,
  TileLayer,
  Marker,
  useMapEvents,
  useMap,
} from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix Leaflet's default marker icons when using Vite.
const markerIcon = new L.Icon({
  iconUrl:
    'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  iconRetinaUrl:
    'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  shadowUrl:
    'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

/**
 * Updates the map center when the selected coordinates change.
 */
const MapCenter = ({ latitude, longitude }) => {
  const map = useMap();

  useEffect(() => {
    if (
      Number.isFinite(latitude) &&
      Number.isFinite(longitude)
    ) {
      map.setView([latitude, longitude], map.getZoom());
    }
  }, [latitude, longitude, map]);

  return null;
};

/**
 * Allows the user to click anywhere on the map
 * and select a latitude/longitude.
 */
const LocationMarker = ({ position, onLocationChange }) => {
  useMapEvents({
    click(event) {
      const { lat, lng } = event.latlng;

      onLocationChange({
        latitude: Number(lat.toFixed(6)),
        longitude: Number(lng.toFixed(6)),
      });
    },
  });

  if (!position) {
    return null;
  }

  return <Marker position={position} icon={markerIcon} />;
};

/**
 * Reusable OpenStreetMap location picker.
 *
 * Props:
 * - latitude
 * - longitude
 * - onLocationChange({ latitude, longitude })
 * - height
 * - zoom
 */
const LocationMap = ({
  latitude,
  longitude,
  onLocationChange,
  height = '350px',
  zoom = 15,
}) => {
  const parsedLatitude = Number(latitude);
  const parsedLongitude = Number(longitude);

  const hasValidLocation =
    Number.isFinite(parsedLatitude) &&
    Number.isFinite(parsedLongitude) &&
    parsedLatitude >= -90 &&
    parsedLatitude <= 90 &&
    parsedLongitude >= -180 &&
    parsedLongitude <= 180;

  // Default location: Trichy, Tamil Nadu.
  // Used only when the user hasn't selected a location yet.
  const defaultCenter = [10.7905, 78.7047];

  const center = hasValidLocation
    ? [parsedLatitude, parsedLongitude]
    : defaultCenter;

  const position = hasValidLocation
    ? [parsedLatitude, parsedLongitude]
    : null;

  return (
    <div
      className="w-full overflow-hidden rounded-xl border border-slate-700"
      style={{ height }}
    >
      <MapContainer
        center={center}
        zoom={zoom}
        scrollWheelZoom
        className="w-full h-full"
        style={{ height: '100%', width: '100%' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <MapCenter
          latitude={parsedLatitude}
          longitude={parsedLongitude}
        />

        <LocationMarker
          position={position}
          onLocationChange={onLocationChange}
        />
      </MapContainer>
    </div>
  );
};

export default LocationMap;