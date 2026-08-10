import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { dashboardApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Spinner from "../../components/ui/Spinner";

export default function Dashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    dashboardApi.admin().then(({ data }) => setStats(data));
  }, []);

  if (!stats) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Platform overview</h1>
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Customers" value={stats.total_customers} icon="👥" />
        <StatCard label="Restaurants" value={stats.total_restaurants} tone="ember" icon="🏬" />
        <StatCard label="Delivery partners" value={stats.total_delivery_partners} tone="saffron" icon="🛵" />
        <StatCard label="Total orders" value={stats.total_orders} tone="basil" icon="🧾" />
        <StatCard label="Platform revenue" value={`₹${stats.platform_revenue.toFixed(0)}`} tone="ember" icon="💰" />
        <StatCard label="Live orders" value={stats.live_orders} tone="saffron" icon="🔥" />
        <StatCard label="Pending restaurant approvals" value={stats.pending_restaurant_approvals} icon="⏳" />
        <StatCard label="Pending partner approvals" value={stats.pending_delivery_partner_approvals} icon="⏳" />
      </div>

      {(stats.pending_restaurant_approvals > 0 || stats.pending_delivery_partner_approvals > 0) && (
        <Card className="bg-saffron-light border-saffron/30 flex flex-wrap items-center justify-between gap-3">
          <p className="text-sm text-ink">There are pending approvals waiting for your review.</p>
          <div className="flex gap-2">
            {stats.pending_restaurant_approvals > 0 && (
              <Link to="/admin/restaurants" className="text-sm font-semibold text-ember">Review restaurants →</Link>
            )}
            {stats.pending_delivery_partner_approvals > 0 && (
              <Link to="/admin/delivery-partners" className="text-sm font-semibold text-ember">Review partners →</Link>
            )}
          </div>
        </Card>
      )}
    </div>
  );
}
