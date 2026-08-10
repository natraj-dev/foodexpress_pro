import { useEffect, useState } from "react";
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Filler } from "chart.js";
import { Line } from "react-chartjs-2";
import { financialApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Filler);

export default function Financial() {
  const [data, setData] = useState(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    financialApi.overview(days).then(({ data }) => setData(data)).finally(() => setLoading(false));
  }, [days]);

  if (loading || !data) return <Spinner className="h-9 w-9 mt-16" />;

  const revenueChart = {
    labels: data.daily_revenue_trend.map((d) => d.date.slice(5)),
    datasets: [{ data: data.daily_revenue_trend.map((d) => d.revenue), borderColor: "#E8432F", backgroundColor: "#E8432F22", tension: 0.3, fill: true }],
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Financial dashboard</h1>
        <Select value={days} onChange={(e) => setDays(Number(e.target.value))} className="max-w-[160px]">
          <option value={7}>Last 7 days</option>
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
        </Select>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Gross revenue" value={`₹${data.gross_revenue.toFixed(0)}`} icon="💰" />
        <StatCard label="Platform revenue (tax + delivery)" value={`₹${data.net_platform_revenue.toFixed(0)}`} tone="ember" icon="🏦" />
        <StatCard label="Tax collected" value={`₹${data.total_tax_collected.toFixed(0)}`} icon="🧾" />
        <StatCard label="Delivery charges" value={`₹${data.total_delivery_charges.toFixed(0)}`} icon="🛵" />
        <StatCard label="Discounts given" value={`₹${data.total_discounts_given.toFixed(0)}`} tone="saffron" icon="🏷️" />
        <StatCard label="Refunds processed" value={`₹${data.refunds_processed.toFixed(0)}`} tone="basil" icon="↩️" />
        <StatCard label="Refunds pending" value={`₹${data.refunds_pending.toFixed(0)}`} tone="saffron" icon="⏳" />
        <StatCard label="Wallet credits issued" value={`₹${data.wallet_credits_issued.toFixed(0)}`} icon="👛" />
      </div>

      <Card className="mb-8">
        <h2 className="font-display text-lg text-ink mb-4">Revenue trend</h2>
        <Line data={revenueChart} options={{ responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }} />
      </Card>

      <Card>
        <h2 className="font-display text-lg text-ink mb-4">Top restaurants by revenue</h2>
        <div className="space-y-2">
          {data.restaurant_revenue_breakdown.map((r) => (
            <div key={r.restaurant_id} className="flex justify-between text-sm">
              <span className="text-ink">{r.name}</span>
              <span className="text-slate-muted">₹{r.revenue.toFixed(0)}</span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
