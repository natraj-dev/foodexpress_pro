import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { scheduledOrderApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { SCHEDULED: "saffron", PROCESSING: "saffron", PLACED: "basil", FAILED: "maroon", CANCELLED: "neutral" };

export default function ScheduledOrders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  function load() {
    setLoading(true);
    scheduledOrderApi.my().then(({ data }) => setOrders(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function cancel(id) {
    try {
      await scheduledOrderApi.cancel(id);
      toast.success("Scheduled order cancelled.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-1">Scheduled orders</h1>
      <p className="text-sm text-slate-muted mb-6">Add items to your cart, then choose "Schedule for later" at checkout.</p>

      {orders.length === 0 ? (
        <EmptyState icon="🕒" title="No scheduled orders" description="Orders you schedule for later will show up here." action={<Link to="/"><Button>Browse restaurants</Button></Link>} />
      ) : (
        <div className="space-y-3">
          {orders.map((o) => (
            <Card key={o.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-ink">{new Date(o.scheduled_for).toLocaleString()}</p>
                <p className="text-xs text-slate-muted mt-0.5">
                  {o.recurrence !== "NONE" ? `Repeats ${o.recurrence.toLowerCase()}` : "One-time"} · {o.payment_method}
                </p>
                {o.failure_reason && <p className="text-xs text-maroon mt-1">{o.failure_reason}</p>}
              </div>
              <div className="flex items-center gap-3">
                <Badge tone={STATUS_TONE[o.status]}>{o.status}</Badge>
                {o.status === "SCHEDULED" && <button onClick={() => cancel(o.id)} className="text-xs font-semibold text-maroon">Cancel</button>}
                {o.created_order_id && <Link to={`/orders/${o.created_order_id}`} className="text-xs font-semibold text-ember">View order</Link>}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
