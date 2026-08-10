import { useEffect, useState } from "react";
import { deliveryApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function DeliveryPartners() {
  const [partners, setPartners] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const toast = useToast();

  function load() {
    setLoading(true);
    deliveryApi.adminPending().then(({ data }) => setPartners(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function verify(id) {
    setBusyId(id);
    try {
      await deliveryApi.verify(id);
      toast.success("Delivery partner verified.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Delivery partner verification</h1>
      {partners.length === 0 ? (
        <EmptyState icon="✅" title="No pending partners" description="All delivery partners have been verified." />
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {partners.map((p) => (
            <Card key={p.id} className="flex items-center justify-between">
              <div>
                <p className="font-semibold text-ink">{p.user.full_name}</p>
                <p className="text-xs text-slate-muted">{p.user.email}</p>
                <p className="text-xs text-slate-faint mt-1">{p.vehicle_type || "No vehicle set"} · {p.vehicle_number || "—"}</p>
              </div>
              <Button size="sm" variant="success" loading={busyId === p.id} onClick={() => verify(p.id)}>Verify</Button>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
