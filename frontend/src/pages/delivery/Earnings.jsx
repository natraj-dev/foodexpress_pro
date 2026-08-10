import { useEffect, useState } from "react";
import { earningsApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";

export default function Earnings() {
  const [summary, setSummary] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([earningsApi.mySummary(), earningsApi.myHistory()]).then(([s, h]) => {
      setSummary(s.data);
      setHistory(h.data);
    }).finally(() => setLoading(false));
  }, []);

  if (loading || !summary) return <Spinner className="h-9 w-9 mt-16" />;

  const max = Math.max(...summary.daily_breakdown.map((d) => d.total), 1);

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Earnings</h1>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Today" value={`₹${summary.today_total.toFixed(0)}`} icon="📅" />
        <StatCard label="This week" value={`₹${summary.week_total.toFixed(0)}`} tone="ember" icon="📈" />
        <StatCard label="This month" value={`₹${summary.month_total.toFixed(0)}`} tone="basil" icon="🗓️" />
        <StatCard label="Unpaid balance" value={`₹${summary.unpaid_total.toFixed(0)}`} tone="saffron" icon="💰" />
      </div>

      <Card className="mb-8">
        <h2 className="font-display text-lg text-ink mb-4">Last 7 days</h2>
        <div className="flex items-end gap-2 h-32">
          {summary.daily_breakdown.map((d) => (
            <div key={d.date} className="flex-1 flex flex-col items-center gap-1.5">
              <div className="w-full bg-ember/80 rounded-t-md" style={{ height: `${(d.total / max) * 100}%`, minHeight: 2 }} />
              <span className="text-[10px] text-slate-faint">{d.date.slice(5)}</span>
            </div>
          ))}
        </div>
      </Card>

      <h2 className="font-display text-lg text-ink mb-3">Payment history</h2>
      {history.length === 0 ? (
        <EmptyState icon="🧾" title="No earnings yet" description="Complete deliveries to start earning." />
      ) : (
        <div className="space-y-2">
          {history.map((e) => (
            <Card key={e.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-ink">Delivery #{e.delivery_id} · {e.earning_date}</p>
                <p className="text-xs text-slate-muted">Base ₹{e.base_amount} + Distance ₹{e.distance_bonus}{e.peak_hour_incentive > 0 && ` + Peak bonus ₹${e.peak_hour_incentive}`}</p>
              </div>
              <div className="text-right">
                <p className="font-display text-ink">₹{e.total_amount.toFixed(2)}</p>
                <Badge tone={e.is_paid_out ? "basil" : "saffron"}>{e.is_paid_out ? "Paid out" : "Pending payout"}</Badge>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
