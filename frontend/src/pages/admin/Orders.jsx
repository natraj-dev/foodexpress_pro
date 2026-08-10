import { useEffect, useState } from "react";
import { orderApi } from "../../api/endpoints";
import TicketRail, { TicketCard } from "../../components/ui/TicketRail";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);

  function load() {
    setLoading(true);
    orderApi.allOrders(status || undefined).then(({ data }) => setOrders(data)).finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 15000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status]);

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Live orders</h1>
        <Select value={status} onChange={(e) => setStatus(e.target.value)} className="max-w-[220px]">
          <option value="">All statuses</option>
          <option value="PLACED">Placed</option>
          <option value="ACCEPTED">Accepted</option>
          <option value="COOKING">Cooking</option>
          <option value="READY_FOR_PICKUP">Ready for pickup</option>
          <option value="OUT_FOR_DELIVERY">Out for delivery</option>
          <option value="DELIVERED">Delivered</option>
          <option value="CANCELLED">Cancelled</option>
        </Select>
      </div>

      {loading ? (
        <Spinner />
      ) : orders.length === 0 ? (
        <EmptyState icon="🧾" title="No orders match this filter" />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {orders.map((o) => (
            <TicketCard key={o.id} className="p-4">
              <div className="flex items-center justify-between font-mono text-xs text-slate-muted">
                <span>#{o.order_number}</span>
                <span>₹{o.total_amount.toFixed(0)}</span>
              </div>
              <div className="ticket-stub-line my-3" />
              <TicketRail status={o.status} compact />
              <p className="text-xs text-center mt-2 text-slate-muted">{o.status.replace(/_/g, " ")}</p>
            </TicketCard>
          ))}
        </div>
      )}
    </div>
  );
}
