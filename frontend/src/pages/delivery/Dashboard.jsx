import { useEffect, useState } from "react";
import { dashboardApi, deliveryApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [toggling, setToggling] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    Promise.all([dashboardApi.delivery(), deliveryApi.myProfile()])
      .then(([s, p]) => {
        setStats(s.data);
        setProfile(p.data);
      })
      .finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function toggleAvailability() {
    setToggling(true);
    try {
      await deliveryApi.toggleAvailability();
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setToggling(false);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Your dashboard</h1>
        {profile?.is_verified ? (
          <Button variant={profile?.is_available ? "danger" : "success"} loading={toggling} onClick={toggleAvailability}>
            {profile?.is_available ? "Go offline" : "Go online"}
          </Button>
        ) : (
          <span className="text-xs font-semibold text-saffron bg-saffron-light px-3 py-1.5 rounded-full">Pending verification</span>
        )}
      </div>

      {!profile?.is_verified && (
        <Card className="bg-saffron-light border-saffron/30 mb-6">
          <p className="text-sm text-ink">⏳ Your profile is awaiting admin verification. You'll be able to go online once verified.</p>
        </Card>
      )}

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Assigned now" value={stats?.assigned_deliveries ?? 0} icon="🛵" />
        <StatCard label="Completed" value={stats?.completed_deliveries ?? 0} tone="basil" icon="✅" />
        <StatCard label="Total earnings" value={`₹${stats?.total_earnings?.toFixed(0) ?? 0}`} tone="ember" icon="💰" />
        <StatCard label="Your rating" value={stats?.rating_avg?.toFixed(1) ?? "5.0"} tone="saffron" icon="⭐" />
      </div>

      <Card>
        <h2 className="font-display text-lg text-ink mb-4">Deliveries, last 7 days</h2>
        <div className="flex items-end gap-2 h-32">
          {stats?.performance_last_7_days.map((d) => {
            const max = Math.max(...stats.performance_last_7_days.map((x) => x.deliveries), 1);
            return (
              <div key={d.date} className="flex-1 flex flex-col items-center gap-1.5">
                <div className="w-full bg-ember/80 rounded-t-md" style={{ height: `${(d.deliveries / max) * 100}%`, minHeight: 2 }} />
                <span className="text-[10px] text-slate-faint">{d.date.slice(5)}</span>
              </div>
            );
          })}
        </div>
      </Card>
    </div>
  );
}
