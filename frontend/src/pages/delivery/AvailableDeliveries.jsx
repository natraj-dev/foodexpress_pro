import { useEffect, useState } from "react";
import { deliveryApi } from "../../api/endpoints";
import { TicketCard } from "../../components/ui/TicketRail";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function AvailableDeliveries() {
  const [deliveries, setDeliveries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [acceptingId, setAcceptingId] = useState(null);
  const toast = useToast();

  function load() {
    setLoading(true);
    deliveryApi.availableDeliveries().then(({ data }) => setDeliveries(data)).finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 10000);
    return () => clearInterval(interval);
  }, []);

  async function accept(id) {
    setAcceptingId(id);
    try {
      await deliveryApi.accept(id);
      toast.success("Delivery accepted! Head to the restaurant for pickup.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setAcceptingId(null);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-1">Available deliveries</h1>
      <p className="text-sm text-slate-muted mb-6">Go online from your dashboard to see new pickups here.</p>

      {deliveries.length === 0 ? (
        <EmptyState icon="📥" title="No deliveries available right now" description="Check back shortly, or make sure you're online." />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {deliveries.map((d) => (
            <TicketCard key={d.id} tilt className="p-4">
              <div className="flex items-center justify-between font-mono text-xs text-slate-muted">
                <span>Delivery #{d.id}</span>
                <span>~{d.estimated_minutes} min</span>
              </div>
              <div className="ticket-stub-line my-3" />
              <p className="text-sm text-ink">📍 Pickup: {d.pickup_lat.toFixed(4)}, {d.pickup_lng.toFixed(4)}</p>
              <p className="text-sm text-ink mt-1">🏠 Drop: {d.drop_lat.toFixed(4)}, {d.drop_lng.toFixed(4)}</p>
              <p className="text-xs text-slate-muted mt-1">{d.distance_km} km total</p>
              <Button size="sm" className="w-full mt-3" loading={acceptingId === d.id} onClick={() => accept(d.id)}>Accept delivery</Button>
            </TicketCard>
          ))}
        </div>
      )}
    </div>
  );
}
