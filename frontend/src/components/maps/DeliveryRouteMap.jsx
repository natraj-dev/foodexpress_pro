import { useMemo } from "react";
import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  Polyline,
  useMap,
} from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

// Fix Leaflet marker icons when using Vite.
const defaultIcon = new L.Icon({
  iconUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

const createNumberIcon = (number, type) => {
  const background =
    type === "PICKUP" ? "#f59e0b" : "#ef4444";

  return L.divIcon({
    className: "",
    html: `
      <div
        style="
          width: 32px;
          height: 32px;
          border-radius: 50%;
          background: ${background};
          color: white;
          border: 3px solid white;
          box-shadow: 0 2px 8px rgba(0,0,0,0.35);
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 700;
          font-size: 13px;
        "
      >
        ${number}
      </div>
    `,
    iconSize: [32, 32],
    iconAnchor: [16, 16],
    popupAnchor: [0, -18],
  });
};

function FitRouteBounds({ positions }) {
  const map = useMap();

  if (positions.length > 0) {
    const bounds = L.latLngBounds(positions);

    setTimeout(() => {
      map.fitBounds(bounds, {
        padding: [40, 40],
        maxZoom: 15,
      });
    }, 0);
  }

  return null;
}

export default function DeliveryRouteMap({
  stops = [],
  height = "500px",
}) {
  const validStops = useMemo(() => {
    return stops.filter((stop) => {
      const lat = Number(stop.latitude);
      const lng = Number(stop.longitude);

      return (
        Number.isFinite(lat) &&
        Number.isFinite(lng) &&
        lat >= -90 &&
        lat <= 90 &&
        lng >= -180 &&
        lng <= 180
      );
    });
  }, [stops]);

  const positions = useMemo(() => {
    return validStops.map((stop) => [
      Number(stop.latitude),
      Number(stop.longitude),
    ]);
  }, [validStops]);

  const center =
    positions.length > 0
      ? positions[0]
      : [10.7905, 78.7047];

  if (validStops.length === 0) {
    return (
      <div
        className="rounded-2xl border border-slate-200 bg-slate-50 flex items-center justify-center"
        style={{ height }}
      >
        <div className="text-center">
          <div className="text-4xl mb-2">🗺️</div>
          <p className="text-sm font-semibold text-slate-700">
            No location data available
          </p>
          <p className="text-xs text-slate-500 mt-1">
            Calculate a route with valid delivery coordinates.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div
      className="w-full overflow-hidden rounded-2xl border border-slate-200 shadow-sm"
      style={{ height }}
    >
      <MapContainer
        center={center}
        zoom={13}
        scrollWheelZoom
        className="w-full h-full"
        style={{ width: "100%", height: "100%" }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {/* Route line */}
        {positions.length > 1 && (
          <Polyline
            positions={positions}
            pathOptions={{
              color: "#ef4444",
              weight: 5,
              opacity: 0.8,
            }}
          />
        )}

        {/* Numbered stops */}
        {validStops.map((stop, index) => {
          const position = [
            Number(stop.latitude),
            Number(stop.longitude),
          ];

          const icon = createNumberIcon(
            index + 1,
            stop.stop_type
          );

          return (
            <Marker
              key={`${stop.delivery_id}-${stop.stop_type}-${index}`}
              position={position}
              icon={icon}
            >
              <Popup>
                <div className="min-w-[180px]">
                  <p className="font-bold text-sm">
                    Stop {index + 1}
                  </p>

                  <p className="text-sm mt-1">
                    Delivery #{stop.delivery_id}
                  </p>

                  <p className="text-xs mt-1">
                    <strong>Type:</strong>{" "}
                    {stop.stop_type}
                  </p>

                  {stop.leg_distance_km !== undefined && (
                    <p className="text-xs mt-1">
                      <strong>Leg:</strong>{" "}
                      {stop.leg_distance_km} km
                    </p>
                  )}

                  <p className="text-xs text-gray-500 mt-1">
                    {Number(stop.latitude).toFixed(6)},{" "}
                    {Number(stop.longitude).toFixed(6)}
                  </p>
                </div>
              </Popup>
            </Marker>
          );
        })}

        <FitRouteBounds positions={positions} />
      </MapContainer>
    </div>
  );
}