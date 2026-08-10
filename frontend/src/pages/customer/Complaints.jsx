import { useEffect, useState } from "react";
import { supportApi, orderApi } from "../../api/endpoints";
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

export default function Complaints() {
  const [tickets, setTickets] = useState([]);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ order_id: "", category: "FOOD_QUALITY", description: "" });
  const toast = useToast();

  function load() {
    setLoading(true);
    supportApi.myTickets().then(({ data }) => setTickets(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  useEffect(() => {
    if (modalOpen) orderApi.myOrders().then(({ data }) => setOrders(data));
  }, [modalOpen]);

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await supportApi.raiseComplaint({ order_id: form.order_id ? Number(form.order_id) : undefined, category: form.category, description: form.description });
      toast.success("Complaint submitted -- our team will follow up.");
      setModalOpen(false);
      setForm({ order_id: "", category: "FOOD_QUALITY", description: "" });
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-2xl mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Complaints & support tickets</h1>
        <Button onClick={() => setModalOpen(true)}>+ Raise complaint</Button>
      </div>

      {tickets.length === 0 ? (
        <EmptyState icon="🎫" title="No tickets yet" description="Complaints you raise will be tracked here." />
      ) : (
        <div className="space-y-3">
          {tickets.map((t) => (
            <Card key={t.id}>
              <div className="flex items-center justify-between">
                <p className="font-semibold text-ink">{t.subject}</p>
                <Badge tone={STATUS_TONE[t.status]}>{t.status.replace("_", " ")}</Badge>
              </div>
              <p className="text-xs text-slate-faint mt-1">{new Date(t.created_at).toLocaleString()}</p>
              {t.resolution_note && (
                <div className="mt-3 bg-paper rounded-lg p-3 text-xs text-slate-muted">
                  <span className="font-semibold text-ink">Resolution: </span>{t.resolution_note}
                </div>
              )}
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Raise a complaint">
        <form onSubmit={submit} className="space-y-3">
          <Select label="Related order (optional)" value={form.order_id} onChange={(e) => setForm({ ...form, order_id: e.target.value })}>
            <option value="">Not related to a specific order</option>
            {orders.map((o) => (
              <option key={o.id} value={o.id}>#{o.order_number}</option>
            ))}
          </Select>
          <Select label="Category" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
            <option value="FOOD_QUALITY">Food quality</option>
            <option value="DELIVERY_DELAY">Delivery delay</option>
            <option value="WRONG_ITEM">Wrong item</option>
            <option value="MISSING_ITEM">Missing item</option>
            <option value="RIDER_BEHAVIOR">Rider behavior</option>
            <option value="PAYMENT_ISSUE">Payment issue</option>
            <option value="APP_ISSUE">App issue</option>
            <option value="OTHER">Other</option>
          </Select>
          <Textarea label="Describe what happened" required rows={4} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>Submit complaint</Button>
        </form>
      </Modal>
    </div>
  );
}
