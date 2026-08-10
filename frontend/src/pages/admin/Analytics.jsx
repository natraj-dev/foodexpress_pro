import { useEffect, useState } from "react";
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Tooltip, Legend } from "chart.js";
import { Line, Bar } from "react-chartjs-2";
import { analyticsApi, biAdvancedApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import StatCard from "../../components/ui/StatCard";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Tooltip, Legend);

const CHART_OPTIONS = { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } };

export default function Analytics() {
  const [data, setData] = useState(null);
  const [kpis, setKpis] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([analyticsApi.businessIntelligence(days), biAdvancedApi.kpis(days), biAdvancedApi.forecast(4)])
      .then(([bi, k, f]) => {
        setData(bi.data);
        setKpis(k.data);
        setForecast(f.data);
      })
      .finally(() => setLoading(false));
  }, [days]);

  if (loading || !data) return <Spinner className="h-9 w-9 mt-16" />;

  const revenueChart = {
    labels: data.revenue_trend.map((d) => d.date.slice(5)),
    datasets: [{ data: data.revenue_trend.map((d) => d.revenue), borderColor: "#E8432F", backgroundColor: "#E8432F22", tension: 0.3, fill: true }],
  };
  const ordersChart = {
    labels: data.order_trend.map((d) => d.date.slice(5)),
    datasets: [{ data: data.order_trend.map((d) => d.orders), backgroundColor: "#2F8F4E" }],
  };
  const peakHoursChart = {
    labels: data.peak_ordering_hours.map((h) => `${h.hour}:00`),
    datasets: [{ data: data.peak_ordering_hours.map((h) => h.order_count), backgroundColor: "#F2A93B" }],
  };
  const growthChart = {
    labels: data.customer_growth.map((d) => d.date.slice(5)),
    datasets: [{ data: data.customer_growth.map((d) => d.new_customers), borderColor: "#16130F", backgroundColor: "#16130F22", tension: 0.3, fill: true }],
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Business intelligence</h1>
        <Select value={days} onChange={(e) => setDays(Number(e.target.value))} className="max-w-[160px]">
          <option value={7}>Last 7 days</option>
          <option value={30}>Last 30 days</option>
          <option value={90}>Last 90 days</option>
        </Select>
      </div>

      <div className="grid sm:grid-cols-3 gap-4 mb-8">
        <StatCard label="Customer retention" value={`${data.customer_retention_rate}%`} tone="basil" icon="🔁" />
        <StatCard label="Top food item" value={data.top_selling_foods[0]?.name || "—"} icon="🍽️" />
        <StatCard label="Peak hour" value={`${data.peak_ordering_hours.reduce((a, b) => (b.order_count > a.order_count ? b : a), { order_count: -1, hour: 0 }).hour}:00`} tone="saffron" icon="⏰" />
      </div>

      {kpis && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <StatCard label="Avg order value" value={`₹${kpis.average_order_value.toFixed(0)}`} icon="🧾" />
          <StatCard label="Fulfillment rate" value={`${kpis.order_fulfillment_rate_percent}%`} tone="basil" icon="✅" />
          <StatCard label="Cancellation rate" value={`${kpis.cancellation_rate_percent}%`} tone="ember" icon="❌" />
          <StatCard label="Avg customer spend" value={`₹${kpis.avg_customer_spend_in_window.toFixed(0)}`} tone="saffron" icon="👤" />
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Revenue trend</h2>
          <Line data={revenueChart} options={CHART_OPTIONS} />
        </Card>
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Order trend</h2>
          <Bar data={ordersChart} options={CHART_OPTIONS} />
        </Card>
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Peak ordering hours</h2>
          <Bar data={peakHoursChart} options={CHART_OPTIONS} />
        </Card>
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Customer growth</h2>
          <Line data={growthChart} options={CHART_OPTIONS} />
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Top selling foods</h2>
          <div className="space-y-2">
            {data.top_selling_foods.map((f) => (
              <div key={f.food_item_id} className="flex justify-between text-sm">
                <span className="text-ink">{f.name}</span>
                <span className="text-slate-muted">{f.total_orders} sold</span>
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <h2 className="font-display text-lg text-ink mb-4">Top restaurants by revenue</h2>
          <div className="space-y-2">
            {data.restaurant_performance.map((r) => (
              <div key={r.restaurant_id} className="flex justify-between text-sm">
                <span className="text-ink">{r.name}</span>
                <span className="text-slate-muted">₹{r.revenue.toFixed(0)} · {r.orders} orders</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {forecast && (
        <Card className="mt-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display text-lg text-ink">Revenue forecast (next 4 weeks)</h2>
            <span className="text-xs font-semibold text-slate-muted">Trend: {forecast.trend}</span>
          </div>
          <div className="flex items-end gap-3 h-32">
            {forecast.forecast.map((f) => {
              const max = Math.max(...forecast.forecast.map((x) => x.predicted_revenue), 1);
              return (
                <div key={f.week} className="flex-1 flex flex-col items-center gap-1.5">
                  <div className="w-full bg-saffron/80 rounded-t-md" style={{ height: `${(f.predicted_revenue / max) * 100}%`, minHeight: 2 }} />
                  <span className="text-[10px] text-slate-faint">{f.week.slice(5)}</span>
                  <span className="text-[10px] text-ink font-semibold">₹{f.predicted_revenue.toFixed(0)}</span>
                </div>
              );
            })}
          </div>
        </Card>
      )}
    </div>
  );
}
