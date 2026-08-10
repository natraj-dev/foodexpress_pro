import { useEffect, useState } from "react";
import { kitchenApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import { TicketCard } from "../../components/ui/TicketRail";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import Modal from "../../components/ui/Modal";
import Textarea from "../../components/ui/Textarea";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const NEXT_ACTION = {
  PLACED: [{ status: "ACCEPTED", label: "Accept", variant: "success" }, { status: "REJECTED", label: "Reject", variant: "danger" }],
  ACCEPTED: [{ status: "COOKING", label: "Start cooking", variant: "primary" }],
  COOKING: [{ status: "READY_FOR_PICKUP", label: "Mark plated & ready", variant: "primary" }],
  READY_FOR_PICKUP: [],
};

export default function Kitchen() {
  const { activeRestaurant } = useRestaurant();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [rejectTarget, setRejectTarget] = useState(null);
  const [rejectReason, setRejectReason] = useState("");
  const [busyId, setBusyId] = useState(null);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    kitchenApi.dashboard(activeRestaurant.id).then(({ data }) => setOrders(data)).finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 12000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeRestaurant]);

  async function updateStatus(orderId, status, reason) {
    setBusyId(orderId);
    try {
      await kitchenApi.updateStatus(orderId, status, reason);
      toast.success("Order updated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setBusyId(null);
      setRejectTarget(null);
      setRejectReason("");
    }
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to view kitchen orders" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Kitchen — live tickets</h1>
      {orders.length === 0 ? (
        <EmptyState icon="🍳" title="No active orders" description="New orders will appear here the moment they're placed." />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {orders.map((o) => (
            <TicketCard key={o.id} tilt className="p-4">
              <div className="flex items-center justify-between font-mono text-xs text-slate-muted">
                <span>#{o.order_number}</span>
                <span>{new Date(o.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
              </div>
              <div className="ticket-stub-line my-3" />
              <div className="space-y-1 mb-3">
                {o.items.map((it) => (
                  <p key={it.id} className="text-sm text-ink">{it.quantity} × {it.food_item_name}</p>
                ))}
              </div>
              {o.special_instructions && <p className="text-xs italic text-slate-muted mb-3">"{o.special_instructions}"</p>}
              <div className="flex flex-wrap gap-2">
                {(NEXT_ACTION[o.status] || []).map((action) => (
                  <Button
                    key={action.status}
                    size="sm"
                    variant={action.variant}
                    loading={busyId === o.id}
                    onClick={() => (action.status === "REJECTED" ? setRejectTarget(o.id) : updateStatus(o.id, action.status))}
                  >
                    {action.label}
                  </Button>
                ))}
                {o.status === "READY_FOR_PICKUP" && <span className="text-xs font-semibold text-basil">Waiting for pickup by rider</span>}
              </div>
            </TicketCard>
          ))}
        </div>
      )}

      <Modal open={!!rejectTarget} onClose={() => setRejectTarget(null)} title="Reject this order?" size="sm">
        <Textarea label="Reason" value={rejectReason} onChange={(e) => setRejectReason(e.target.value)} placeholder="e.g. Out of stock" />
        <div className="flex gap-3 mt-4">
          <Button variant="subtle" className="flex-1" onClick={() => setRejectTarget(null)}>Cancel</Button>
          <Button variant="danger" className="flex-1" onClick={() => updateStatus(rejectTarget, "REJECTED", rejectReason)}>Reject order</Button>
        </div>
      </Modal>
    </div>
  );
}
