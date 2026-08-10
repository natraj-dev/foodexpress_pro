import { useEffect, useState } from "react";
import { deliveryAdvancedApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import DeliveryRouteMap from "../../components/maps/DeliveryRouteMap";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Route() {
  const [route, setRoute] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const toast = useToast();

  function loadHistory() {
    deliveryAdvancedApi
      .myRouteHistory()
      .then(({ data }) => setHistory(data))
      .catch(() => { });
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function calculateRoute() {
    setLoading(true);

    try {
      const { data } =
        await deliveryAdvancedApi.myOptimizedRoute();

      setRoute(data);
      loadHistory();

      toast.success("Optimized route calculated.");
    } catch (err) {
      toast.error(
        apiErrorMessage(
          err,
          "Could not calculate a route right now."
        )
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">

      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl text-ink">
            Optimized route
          </h1>

          <p className="text-sm text-slate-muted mt-1">
            Calculates the fastest order to hit all your
            active pickups & drops.
          </p>
        </div>

        <Button
          onClick={calculateRoute}
          loading={loading}
        >
          🗺️ Calculate route
        </Button>
      </div>

      {/* Loading */}
      {loading && (
        <Card className="flex items-center justify-center py-12">
          <Spinner />
        </Card>
      )}

      {/* Route Result */}
      {!loading && route && (
        <>
          {/* Statistics */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">

            <Card>
              <p className="text-xs text-slate-muted">
                Total distance
              </p>

              <p className="font-display text-2xl text-ink mt-1">
                {route.total_distance_km} km
              </p>
            </Card>

            <Card>
              <p className="text-xs text-slate-muted">
                Estimated time
              </p>

              <p className="font-display text-2xl text-ink mt-1">
                {route.total_estimated_minutes} min
              </p>
            </Card>

            <Card>
              <p className="text-xs text-slate-muted">
                Traffic factor
              </p>

              <p className="font-display text-2xl text-ink mt-1">
                {route.traffic_factor}×
              </p>
            </Card>

          </div>

          {/* Map */}
          <Card className="p-3">
            <div className="px-2 pb-3">
              <h2 className="font-display text-xl text-ink">
                Delivery route
              </h2>

              <p className="text-xs text-slate-muted mt-1">
                Pickup and drop-off locations for your
                optimized route.
              </p>
            </div>

            {route.stops?.length > 0 ? (
              <DeliveryRouteMap
                stops={route.stops}
                height="500px"
              />
            ) : (
              <div className="py-12 text-center">
                <div className="text-4xl mb-3">
                  🗺️
                </div>

                <p className="text-sm text-slate-muted">
                  No active deliveries to route right now.
                </p>
              </div>
            )}
          </Card>

          {/* Route Stops */}
          <Card>
            <h2 className="font-display text-lg text-ink mb-4">
              Route stops
            </h2>

            {route.stops?.length === 0 ? (
              <p className="text-sm text-slate-faint">
                No active deliveries to route right now.
              </p>
            ) : (
              <ol className="space-y-3">
                {route.stops.map((s, idx) => (
                  <li
                    key={`${s.delivery_id}-${s.stop_type}-${idx}`}
                    className="flex items-center gap-3 text-sm"
                  >
                    <span
                      className="
                        w-8 h-8 rounded-full
                        bg-ember text-white
                        flex items-center justify-center
                        text-xs font-bold shrink-0
                      "
                    >
                      {idx + 1}
                    </span>

                    <div className="min-w-0">
                      <p className="text-ink font-medium">
                        Delivery #{s.delivery_id}
                      </p>

                      <p className="text-xs text-slate-muted">
                        {Number(s.latitude).toFixed(6)},{" "}
                        {Number(s.longitude).toFixed(6)}
                      </p>
                    </div>

                    <Badge
                      tone={
                        s.stop_type === "PICKUP"
                          ? "saffron"
                          : "basil"
                      }
                    >
                      {s.stop_type}
                    </Badge>

                    <span className="text-slate-faint text-xs ml-auto">
                      {s.leg_distance_km} km leg
                    </span>
                  </li>
                ))}
              </ol>
            )}
          </Card>
        </>
      )}

      {/* Empty state before calculation */}
      {!loading && !route && (
        <Card className="py-12">
          <EmptyState
            icon="🗺️"
            title="Ready to optimize your route"
            description="Click Calculate route to find the best order for your active pickups and drops."
          />
        </Card>
      )}

      {/* Route history */}
      <div>
        <h2 className="font-display text-lg text-ink mb-3">
          Route history
        </h2>

        {history.length === 0 ? (
          <EmptyState
            icon="🗺️"
            title="No routes calculated yet"
          />
        ) : (
          <div className="space-y-2">
            {history.map((r) => (
              <Card
                key={r.id}
                className="flex items-center justify-between gap-4"
              >
                <span className="text-sm text-ink">
                  {r.stop_delivery_ids.length} stops
                </span>

                <span className="text-xs text-slate-muted text-right">
                  {r.total_distance_km} km ·{" "}
                  {r.total_estimated_minutes} min ·{" "}
                  {new Date(
                    r.created_at
                  ).toLocaleString()}
                </span>
              </Card>
            ))}
          </div>
        )}
      </div>

    </div>
  );
}