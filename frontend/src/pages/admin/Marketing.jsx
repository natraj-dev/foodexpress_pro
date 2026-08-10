import { useEffect, useState } from "react";
import { marketingApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Textarea from "../../components/ui/Textarea";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { DRAFT: "neutral", SCHEDULED: "saffron", SENT: "basil", CANCELLED: "maroon" };
const EMPTY = { title: "", message: "", channel: "PUSH", target_segment: "ALL_USERS", scheduled_at: "" };

export default function Marketing() {
  const [campaigns, setCampaigns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    marketingApi.list().then(({ data }) => setCampaigns(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await marketingApi.create({ ...form, scheduled_at: form.scheduled_at ? new Date(form.scheduled_at).toISOString() : undefined });
      toast.success(form.scheduled_at ? "Campaign scheduled." : "Campaign sent!");
      setModalOpen(false);
      setForm(EMPTY);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function sendNow(id) {
    try {
      await marketingApi.sendNow(id);
      toast.success("Campaign sent.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  async function cancel(id) {
    await marketingApi.cancel(id);
    toast.success("Campaign cancelled.");
    load();
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Marketing campaigns</h1>
        <Button onClick={() => setModalOpen(true)}>+ New campaign</Button>
      </div>

      {campaigns.length === 0 ? (
        <EmptyState icon="📣" title="No campaigns yet" />
      ) : (
        <div className="space-y-3">
          {campaigns.map((c) => (
            <Card key={c.id}>
              <div className="flex items-center justify-between">
                <p className="font-semibold text-ink">{c.title}</p>
                <Badge tone={STATUS_TONE[c.status]}>{c.status}</Badge>
              </div>
              <p className="text-sm text-slate-muted mt-1">{c.message}</p>
              <p className="text-xs text-slate-faint mt-2">
                {c.channel} · {c.target_segment.replace(/_/g, " ")} {c.recipient_count > 0 && `· ${c.recipient_count} recipients`}
                {c.scheduled_at && c.status === "SCHEDULED" && ` · scheduled for ${new Date(c.scheduled_at).toLocaleString()}`}
              </p>
              {c.status === "SCHEDULED" && (
                <div className="flex gap-2 mt-3">
                  <Button size="sm" onClick={() => sendNow(c.id)}>Send now</Button>
                  <Button size="sm" variant="danger" onClick={() => cancel(c.id)}>Cancel</Button>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="New campaign">
        <form onSubmit={submit} className="space-y-3">
          <Input label="Title" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <Textarea label="Message" required value={form.message} onChange={(e) => setForm({ ...form, message: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Select label="Channel" value={form.channel} onChange={(e) => setForm({ ...form, channel: e.target.value })}>
              <option value="PUSH">Push notification</option>
              <option value="EMAIL">Email</option>
              <option value="SMS">SMS</option>
            </Select>
            <Select label="Audience" value={form.target_segment} onChange={(e) => setForm({ ...form, target_segment: e.target.value })}>
              <option value="ALL_USERS">All users</option>
              <option value="CUSTOMERS">Customers</option>
              <option value="INACTIVE_CUSTOMERS">Inactive customers (30d+)</option>
              <option value="RESTAURANT_OWNERS">Restaurant owners</option>
              <option value="DELIVERY_PARTNERS">Delivery partners</option>
            </Select>
          </div>
          <Input label="Schedule for (optional -- leave blank to send immediately)" type="datetime-local" value={form.scheduled_at} onChange={(e) => setForm({ ...form, scheduled_at: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>{form.scheduled_at ? "Schedule campaign" : "Send now"}</Button>
        </form>
      </Modal>
    </div>
  );
}
