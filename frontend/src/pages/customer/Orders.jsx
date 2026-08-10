import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { orderApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import Button from "../../components/ui/Button";

const STATUS_TONE = {
  PLACED: "saffron",
  ACCEPTED: "saffron",
  COOKING: "saffron",
  READY_FOR_PICKUP: "saffron",
  OUT_FOR_DELIVERY: "ember",
  DELIVERED: "basil",
  CANCELLED: "maroon",
};

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    orderApi.myOrders().then(({ data }) => setOrders(data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-6">Your orders</h1>
      {orders.length === 0 ? (
        <EmptyState icon="🧾" title="No orders yet" description="Once you place an order, it'll show up here." action={<Link to="/"><Button>Browse restaurants</Button></Link>} />
      ) : (
        <div className="space-y-3">
          {orders.map((o) => (
            <Link key={o.id} to={`/orders/${o.id}`}>
              <Card hover className="flex items-center justify-between">
                <div>
                  <p className="font-mono text-xs text-slate-faint">#{o.order_number}</p>
                  <p className="text-sm text-ink mt-1">{new Date(o.created_at).toLocaleString()}</p>
                </div>
                <div className="text-right">
                  <p className="font-display text-ink">₹{o.total_amount.toFixed(0)}</p>
                  <Badge tone={STATUS_TONE[o.status] || "neutral"} className="mt-1">{o.status.replace(/_/g, " ")}</Badge>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
