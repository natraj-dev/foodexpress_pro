import { useEffect, useState } from "react";
import { performanceApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";

export default function Performance() {
  const { activeRestaurant } = useRestaurant();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!activeRestaurant) return;
    setLoading(true);
    performanceApi.get(activeRestaurant.id).then(({ data }) => setData(data)).finally(() => setLoading(false));
  }, [activeRestaurant]);

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to view performance" />;
  if (loading || !data) return <Spinner className="h-9 w-9 mt-16" />;

  const maxGrowth = Math.max(...data.customer_growth.map((g) => g.unique_customers), 1);

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Performance dashboard</h1>

      <div className="grid sm:grid-cols-3 gap-4 mb-8">
        <StatCard label="Daily sales" value={`₹${data.daily_sales.toFixed(0)}`} icon="📅" />
        <StatCard label="Weekly revenue" value={`₹${data.weekly_revenue.toFixed(0)}`} tone="ember" icon="📈" />
        <StatCard label="Monthly revenue" value={`₹${data.monthly_revenue.toFixed(0)}`} tone="basil" icon="🗓️" />
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Popular dishes</h2>
          {data.popular_dishes.length === 0 ? (
            <p className="text-sm text-slate-faint">No orders yet.</p>
          ) : (
            <div className="space-y-2">
              {data.popular_dishes.map((d) => (
                <div key={d.id} className="flex justify-between text-sm">
                  <span className="text-ink">{d.name}</span>
                  <span className="text-slate-muted">{d.total_orders} orders · ★{d.avg_rating.toFixed(1)}</span>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Customer growth (6 months)</h2>
          <div className="flex items-end gap-2 h-32">
            {data.customer_growth.map((g) => (
              <div key={g.month} className="flex-1 flex flex-col items-center gap-1.5">
                <div className="w-full bg-basil/80 rounded-t-md" style={{ height: `${(g.unique_customers / maxGrowth) * 100}%`, minHeight: 2 }} />
                <span className="text-[10px] text-slate-faint">{g.month.slice(5)}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
