import { useEffect, useState } from "react";
import { monitoringApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Monitoring() {
  const [health, setHealth] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [backups, setBackups] = useState([]);
  const [loading, setLoading] = useState(true);
  const [backingUp, setBackingUp] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    Promise.all([monitoringApi.health(), monitoringApi.securityAlerts(), monitoringApi.listBackups()]).then(([h, a, b]) => {
      setHealth(h.data);
      setAlerts(a.data);
      setBackups(b.data);
    }).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function triggerBackup() {
    setBackingUp(true);
    try {
      await monitoringApi.triggerBackup();
      toast.success("Backup created.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setBackingUp(false);
    }
  }

  if (loading || !health) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Platform monitoring & security</h1>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="Status" value={health.status} tone={health.status === "healthy" ? "basil" : "ember"} icon="💚" />
        <StatCard label="Uptime" value={`${Math.round(health.uptime_seconds / 60)} min`} icon="⏱️" />
        <StatCard label="Total requests" value={health.total_requests} icon="📡" />
        <StatCard label="Error rate" value={`${health.error_rate_percent}%`} tone={health.error_rate_percent > 5 ? "ember" : "basil"} icon="⚠️" />
        <StatCard label="Avg response time" value={`${health.avg_response_ms}ms`} icon="⚡" />
        <StatCard label="Requests (last hour)" value={health.requests_last_hour} tone="saffron" icon="🕐" />
      </div>

      <Card className="mb-8">
        <h2 className="font-display text-lg text-ink mb-3">🔐 Security alerts</h2>
        <p className="text-xs text-slate-muted mb-3">Accounts/IPs with repeated failed login attempts in the last 24 hours.</p>
        {alerts.length === 0 ? (
          <p className="text-sm text-slate-faint">No suspicious login activity detected.</p>
        ) : (
          <div className="space-y-2">
            {alerts.map((a, idx) => (
              <div key={idx} className="flex items-center justify-between text-sm">
                <span className="text-ink">{a.identifier}</span>
                <span className="flex items-center gap-3">
                  <Badge tone="maroon">{a.failed_attempts} failed attempts</Badge>
                  <span className="text-xs text-slate-faint">{new Date(a.last_attempt).toLocaleString()}</span>
                </span>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card>
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-display text-lg text-ink">💾 Backups</h2>
          <Button size="sm" loading={backingUp} onClick={triggerBackup}>Create backup now</Button>
        </div>
        {backups.length === 0 ? (
          <EmptyState icon="💾" title="No backups yet" />
        ) : (
          <div className="space-y-2">
            {backups.map((b) => (
              <div key={b.filename} className="flex items-center justify-between text-sm">
                <span className="font-mono text-ink">{b.filename}</span>
                <span className="text-xs text-slate-faint">{(b.size_bytes / 1024).toFixed(1)} KB · {new Date(b.created).toLocaleString()}</span>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
