import { useEffect, useState } from "react";
import { supportApi } from "../../api/endpoints";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import Textarea from "../../components/ui/Textarea";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { OPEN: "saffron", IN_PROGRESS: "ember", RESOLVED: "basil", CLOSED: "neutral" };
const PRIORITY_TONE = { LOW: "neutral", MEDIUM: "saffron", HIGH: "ember", URGENT: "maroon" };

export default function Support() {
  const [dashboard, setDashboard] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [resolveTarget, setResolveTarget] = useState(null);
  const [resolutionNote, setResolutionNote] = useState("");
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    Promise.all([supportApi.dashboard(), supportApi.allTickets(statusFilter ? { status: statusFilter } : {})]).then(([d, t]) => {
      setDashboard(d.data);
      setTickets(t.data);
    }).finally(() => setLoading(false));
  }
  useEffect(load, [statusFilter]);

  async function updateStatus(id, status) {
    try {
      await supportApi.updateTicket(id, { status });
      toast.success("Ticket updated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  async function resolve() {
    setSaving(true);
    try {
      await supportApi.updateTicket(resolveTarget, { status: "RESOLVED", resolution_note: resolutionNote });
      toast.success("Ticket resolved.");
      setResolveTarget(null);
      setResolutionNote("");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (loading || !dashboard) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Customer support</h1>

      <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
        <StatCard label="Total tickets" value={dashboard.total_tickets} icon="🎫" />
        <StatCard label="Open" value={dashboard.open} tone="saffron" icon="📬" />
        <StatCard label="In progress" value={dashboard.in_progress} tone="ember" icon="⏳" />
        <StatCard label="Resolved" value={dashboard.resolved} tone="basil" icon="✅" />
        <StatCard label="Urgent open" value={dashboard.urgent_open} tone="ember" icon="🚨" />
      </div>

      <div className="flex items-center justify-between mb-4">
        <h2 className="font-display text-lg text-ink">All tickets</h2>
        <Select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="max-w-[200px]">
          <option value="">All statuses</option>
          <option value="OPEN">Open</option>
          <option value="IN_PROGRESS">In progress</option>
          <option value="RESOLVED">Resolved</option>
          <option value="CLOSED">Closed</option>
        </Select>
      </div>

      {tickets.length === 0 ? (
        <EmptyState icon="🎫" title="No tickets match this filter" />
      ) : (
        <div className="space-y-3">
          {tickets.map((t) => (
            <Card key={t.id}>
              <div className="flex items-center justify-between">
                <p className="font-semibold text-ink">{t.subject}</p>
                <div className="flex gap-2">
                  <Badge tone={PRIORITY_TONE[t.priority]}>{t.priority}</Badge>
                  <Badge tone={STATUS_TONE[t.status]}>{t.status.replace("_", " ")}</Badge>
                </div>
              </div>
              <p className="text-xs text-slate-faint mt-1">{new Date(t.created_at).toLocaleString()}</p>
              {t.resolution_note && <p className="text-xs text-slate-muted mt-2">Resolution: {t.resolution_note}</p>}
              {t.status !== "RESOLVED" && t.status !== "CLOSED" && (
                <div className="flex gap-2 mt-3">
                  {t.status === "OPEN" && <Button size="sm" variant="subtle" onClick={() => updateStatus(t.id, "IN_PROGRESS")}>Start working</Button>}
                  <Button size="sm" variant="success" onClick={() => { setResolveTarget(t.id); setResolutionNote(""); }}>Resolve</Button>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}

      <Modal open={!!resolveTarget} onClose={() => setResolveTarget(null)} title="Resolve ticket" size="sm">
        <Textarea label="Resolution note" required value={resolutionNote} onChange={(e) => setResolutionNote(e.target.value)} />
        <Button className="w-full mt-4" loading={saving} onClick={resolve}>Mark resolved</Button>
      </Modal>
    </div>
  );
}
