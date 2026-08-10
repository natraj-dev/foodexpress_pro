import { useEffect, useState } from "react";
import { couponApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const EMPTY = { code: "", description: "", coupon_type: "PERCENTAGE", value: "", max_discount_amount: "", min_order_value: "0", valid_until: "", usage_limit_per_user: "1" };

export default function Coupons() {
  const { activeRestaurant } = useRestaurant();
  const [coupons, setCoupons] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    couponApi.list(activeRestaurant.id).then(({ data }) => setCoupons(data)).finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function saveCoupon(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await couponApi.create({
        ...form,
        scope: "RESTAURANT_SPECIFIC",
        restaurant_id: activeRestaurant.id,
        value: parseFloat(form.value) || 0,
        max_discount_amount: form.max_discount_amount ? parseFloat(form.max_discount_amount) : null,
        min_order_value: parseFloat(form.min_order_value) || 0,
        usage_limit_per_user: parseInt(form.usage_limit_per_user, 10) || 1,
        valid_until: new Date(form.valid_until).toISOString(),
      });
      toast.success("Coupon created.");
      setModalOpen(false);
      setForm(EMPTY);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function deactivate(id) {
    await couponApi.deactivate(id);
    toast.success("Coupon deactivated.");
    load();
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to manage coupons" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Coupons</h1>
        <Button onClick={() => setModalOpen(true)}>+ New coupon</Button>
      </div>

      {coupons.length === 0 ? (
        <EmptyState icon="🏷️" title="No coupons yet" description="Create discount codes to attract customers." />
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {coupons.map((c) => (
            <Card key={c.id}>
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-ink">{c.code}</span>
                <Badge tone={c.is_active ? "basil" : "neutral"}>{c.is_active ? "Active" : "Inactive"}</Badge>
              </div>
              <p className="text-sm text-slate-muted mt-1">
                {c.coupon_type === "PERCENTAGE" ? `${c.value}% off` : c.coupon_type === "FLAT" ? `₹${c.value} off` : "Free delivery"}
                {c.min_order_value > 0 && ` on orders above ₹${c.min_order_value}`}
              </p>
              <p className="text-xs text-slate-faint mt-1">Valid until {new Date(c.valid_until).toLocaleDateString()} · Used {c.times_used}x</p>
              {c.is_active && <button onClick={() => deactivate(c.id)} className="text-xs font-semibold text-maroon mt-2">Deactivate</button>}
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="New coupon">
        <form onSubmit={saveCoupon} className="space-y-3">
          <Input label="Coupon code" required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value.toUpperCase() })} placeholder="WELCOME50" />
          <Input label="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Select label="Type" value={form.coupon_type} onChange={(e) => setForm({ ...form, coupon_type: e.target.value })}>
              <option value="PERCENTAGE">Percentage off</option>
              <option value="FLAT">Flat amount off</option>
              <option value="FREE_DELIVERY">Free delivery</option>
            </Select>
            <Input label={form.coupon_type === "PERCENTAGE" ? "Percent (%)" : "Amount (₹)"} type="number" value={form.value} onChange={(e) => setForm({ ...form, value: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Max discount (₹, optional)" type="number" value={form.max_discount_amount} onChange={(e) => setForm({ ...form, max_discount_amount: e.target.value })} />
            <Input label="Min order value (₹)" type="number" value={form.min_order_value} onChange={(e) => setForm({ ...form, min_order_value: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Valid until" type="date" required value={form.valid_until} onChange={(e) => setForm({ ...form, valid_until: e.target.value })} />
            <Input label="Uses per customer" type="number" value={form.usage_limit_per_user} onChange={(e) => setForm({ ...form, usage_limit_per_user: e.target.value })} />
          </div>
          <Button type="submit" className="w-full" loading={saving}>Create coupon</Button>
        </form>
      </Modal>
    </div>
  );
}
