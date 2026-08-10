import { useEffect, useState } from "react";
import { membershipApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const TIER_EMOJI = { SILVER: "🥈", GOLD: "🥇", PLATINUM: "💎" };

export default function Memberships() {
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editTarget, setEditTarget] = useState(null);
  const [form, setForm] = useState({ price: "", discount_percent: "", free_delivery: false, perks_description: "" });
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    membershipApi.listPlans().then(({ data }) => setPlans(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  function openEdit(plan) {
    setEditTarget(plan);
    setForm({ price: String(plan.price), discount_percent: String(plan.discount_percent), free_delivery: plan.free_delivery, perks_description: plan.perks_description || "" });
  }

  async function save(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await membershipApi.updatePlan(editTarget.id, {
        price: parseFloat(form.price),
        discount_percent: parseFloat(form.discount_percent),
        free_delivery: form.free_delivery,
        perks_description: form.perks_description,
      });
      toast.success("Plan updated.");
      setEditTarget(null);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Membership plans</h1>
      <div className="grid sm:grid-cols-3 gap-5">
        {plans.map((p) => (
          <Card key={p.id}>
            <div className="text-3xl mb-2">{TIER_EMOJI[p.tier]}</div>
            <h3 className="font-display text-xl text-ink">{p.tier}</h3>
            <p className="font-display text-2xl text-ember mt-1">₹{p.price.toFixed(0)}</p>
            <div className="flex gap-2 mt-2">
              <Badge tone="basil">{p.discount_percent}% off</Badge>
              {p.free_delivery && <Badge tone="saffron">Free delivery</Badge>}
            </div>
            <p className="text-xs text-slate-muted mt-2">{p.perks_description}</p>
            <Button size="sm" variant="subtle" className="w-full mt-4" onClick={() => openEdit(p)}>Edit plan</Button>
          </Card>
        ))}
      </div>

      <Modal open={!!editTarget} onClose={() => setEditTarget(null)} title={`Edit ${editTarget?.tier} plan`} size="sm">
        <form onSubmit={save} className="space-y-3">
          <Input label="Price (₹)" type="number" step="0.01" required value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} />
          <Input label="Discount (%)" type="number" step="0.1" required value={form.discount_percent} onChange={(e) => setForm({ ...form, discount_percent: e.target.value })} />
          <label className="flex items-center gap-2 text-sm text-ink">
            <input type="checkbox" checked={form.free_delivery} onChange={(e) => setForm({ ...form, free_delivery: e.target.checked })} />
            Free delivery included
          </label>
          <Input label="Perks description" value={form.perks_description} onChange={(e) => setForm({ ...form, perks_description: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>Save changes</Button>
        </form>
      </Modal>
    </div>
  );
}
