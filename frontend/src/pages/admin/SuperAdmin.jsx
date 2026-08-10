import { useEffect, useState } from "react";
import { superAdminApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { PENDING_VERIFICATION: "saffron", APPROVED: "basil", REJECTED: "maroon", SUSPENDED: "maroon" };

export default function SuperAdmin() {
  const [snapshot, setSnapshot] = useState(null);
  const [restaurants, setRestaurants] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  function load() {
    setLoading(true);
    Promise.all([superAdminApi.controlCenter(), superAdminApi.allRestaurants(statusFilter || undefined)]).then(([s, r]) => {
      setSnapshot(s.data);
      setRestaurants(r.data);
    }).finally(() => setLoading(false));
  }
  useEffect(load, [statusFilter]);

  async function suspend(id) {
    const reason = window.prompt("Reason for suspension:");
    if (!reason) return;
    try {
      await superAdminApi.suspend(id, reason);
      toast.success("Restaurant suspended.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  async function reinstate(id) {
    try {
      await superAdminApi.reinstate(id);
      toast.success("Restaurant reinstated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  if (loading || !snapshot) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Super admin control center</h1>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Pending restaurant approvals" value={snapshot.pending_restaurant_approvals} icon="⏳" />
        <StatCard label="Suspended restaurants" value={snapshot.suspended_restaurants} tone="ember" icon="🚫" />
        <StatCard label="Pending partner verifications" value={snapshot.pending_delivery_verifications} icon="🛵" />
        <StatCard label="Open support tickets" value={snapshot.open_support_tickets} tone="saffron" icon="🎫" />
        <StatCard label="Pending refunds" value={snapshot.pending_refunds} icon="↩️" />
        <StatCard label="Unassigned deliveries" value={snapshot.unassigned_deliveries} tone="ember" icon="📦" />
        <StatCard label="Active restaurants" value={snapshot.total_active_restaurants} tone="basil" icon="🏬" />
        <StatCard label="Live orders" value={snapshot.live_orders} tone="saffron" icon="🔥" />
      </div>

      <Card className="mb-8">
        <h2 className="font-display text-lg text-ink mb-3">System health</h2>
        <div className="grid sm:grid-cols-4 gap-4 text-sm">
          <div><span className="text-slate-muted">Status: </span><Badge tone={snapshot.system_health.status === "healthy" ? "basil" : "maroon"}>{snapshot.system_health.status}</Badge></div>
          <div><span className="text-slate-muted">Uptime: </span><strong className="text-ink">{Math.round(snapshot.system_health.uptime_seconds / 60)} min</strong></div>
          <div><span className="text-slate-muted">Requests: </span><strong className="text-ink">{snapshot.system_health.total_requests}</strong></div>
          <div><span className="text-slate-muted">Error rate: </span><strong className="text-ink">{snapshot.system_health.error_rate_percent}%</strong></div>
        </div>
      </Card>

      <div className="flex items-center justify-between mb-4">
        <h2 className="font-display text-lg text-ink">Manage restaurants</h2>
        <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="max-w-[220px]">
          <option value="">All statuses</option>
          <option value="APPROVED">Approved</option>
          <option value="SUSPENDED">Suspended</option>
          <option value="PENDING_VERIFICATION">Pending</option>
          <option value="REJECTED">Rejected</option>
        </Select>
      </div>
      <div className="space-y-2">
        {restaurants.map((r) => (
          <Card key={r.id} className="flex items-center justify-between">
            <div>
              <p className="font-semibold text-ink">{r.name}</p>
              <p className="text-xs text-slate-muted">{r.city}</p>
            </div>
            <div className="flex items-center gap-2">
              <Badge tone={STATUS_TONE[r.status]}>{r.status.replace(/_/g, " ")}</Badge>
              {r.status === "APPROVED" && <Button size="sm" variant="danger" onClick={() => suspend(r.id)}>Suspend</Button>}
              {r.status === "SUSPENDED" && <Button size="sm" variant="success" onClick={() => reinstate(r.id)}>Reinstate</Button>}
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
