import { useEffect, useState } from "react";
import { inventoryApi, inventoryAdvancedApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import StatCard from "../../components/ui/StatCard";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const EMPTY = { name: "", unit: "kg", current_stock: "", low_stock_threshold: "", supplier_name: "", supplier_contact: "", cost_per_unit: "" };
const EMPTY_BATCH = { quantity: "", expiry_date: "" };

export default function Inventory() {
  const { activeRestaurant } = useRestaurant();
  const [ingredients, setIngredients] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [dashboard, setDashboard] = useState(null);
  const [expiring, setExpiring] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const [restockTarget, setRestockTarget] = useState(null);
  const [restockQty, setRestockQty] = useState("");
  const [batchTarget, setBatchTarget] = useState(null);
  const [batchForm, setBatchForm] = useState(EMPTY_BATCH);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    Promise.all([
      inventoryApi.list(activeRestaurant.id),
      inventoryApi.restockSuggestions(activeRestaurant.id),
      inventoryAdvancedApi.dashboard(activeRestaurant.id),
      inventoryAdvancedApi.expiringSoon(activeRestaurant.id),
    ])
      .then(([i, s, d, e]) => {
        setIngredients(i.data);
        setSuggestions(s.data);
        setDashboard(d.data);
        setExpiring(e.data);
      })
      .finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function saveIngredient(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await inventoryApi.create(activeRestaurant.id, {
        ...form,
        current_stock: parseFloat(form.current_stock) || 0,
        low_stock_threshold: parseFloat(form.low_stock_threshold) || 0,
        cost_per_unit: parseFloat(form.cost_per_unit) || 0,
      });
      toast.success("Ingredient added.");
      setModalOpen(false);
      setForm(EMPTY);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function submitRestock(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await inventoryApi.recordMovement(restockTarget.id, { movement_type: "RESTOCK", quantity: parseFloat(restockQty), note: "Manual restock" });
      toast.success("Stock updated.");
      setRestockTarget(null);
      setRestockQty("");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function removeIngredient(id) {
    if (!window.confirm("Remove this ingredient?")) return;
    await inventoryApi.remove(id);
    load();
  }

  async function submitBatch(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await inventoryAdvancedApi.addBatch(batchTarget.id, { quantity: parseFloat(batchForm.quantity), expiry_date: batchForm.expiry_date });
      toast.success("Batch recorded.");
      setBatchTarget(null);
      setBatchForm(EMPTY_BATCH);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to manage inventory" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Inventory</h1>
        <Button onClick={() => setModalOpen(true)}>+ Add ingredient</Button>
      </div>

      {dashboard && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <StatCard label="Total ingredients" value={dashboard.total_ingredients} icon="📦" />
          <StatCard label="Low stock" value={dashboard.low_stock_count} tone="ember" icon="⚠️" />
          <StatCard label="Expiring soon" value={dashboard.expiring_soon_count} tone="saffron" icon="⏳" />
          <StatCard label="Inventory value" value={`₹${dashboard.total_inventory_value.toFixed(0)}`} tone="basil" icon="💰" />
        </div>
      )}

      {expiring.length > 0 && (
        <Card className="bg-maroon-light border-maroon/30 mb-6">
          <p className="text-sm font-semibold text-ink mb-2">⏳ Expiring within 7 days</p>
          <div className="space-y-1">
            {expiring.map((b) => (
              <p key={b.id} className="text-xs text-slate-muted">
                {b.quantity} units expiring on <strong className="text-ink">{b.expiry_date}</strong>
              </p>
            ))}
          </div>
        </Card>
      )}

      {suggestions.length > 0 && (
        <Card className="bg-saffron-light border-saffron/30 mb-6">
          <p className="text-sm font-semibold text-ink mb-2">⚠️ Low stock alerts — auto restock suggestions</p>
          <div className="space-y-1">
            {suggestions.map((s) => (
              <p key={s.ingredient_id} className="text-xs text-slate-muted">
                <strong className="text-ink">{s.name}</strong>: {s.current_stock}{s.unit} left — suggest restocking {s.suggested_restock_quantity}{s.unit}
              </p>
            ))}
          </div>
        </Card>
      )}

      {ingredients.length === 0 ? (
        <EmptyState icon="📦" title="No ingredients tracked yet" />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {ingredients.map((i) => (
            <Card key={i.id}>
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-semibold text-ink">{i.name}</p>
                  <p className="text-xs text-slate-muted">{i.current_stock} {i.unit} in stock</p>
                </div>
                {i.is_low_stock && <Badge tone="maroon">Low stock</Badge>}
              </div>
              {i.supplier_name && <p className="text-xs text-slate-faint mt-1.5">Supplier: {i.supplier_name}</p>}
              <div className="flex gap-2 mt-3">
                <Button size="sm" variant="subtle" onClick={() => { setRestockTarget(i); setRestockQty(""); }}>Restock</Button>
                <Button size="sm" variant="subtle" onClick={() => { setBatchTarget(i); setBatchForm(EMPTY_BATCH); }}>Add batch</Button>
                <Button size="sm" variant="ghost" onClick={() => removeIngredient(i.id)}>Remove</Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Add ingredient" size="sm">
        <form onSubmit={saveIngredient} className="space-y-3">
          <Input label="Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Select label="Unit" value={form.unit} onChange={(e) => setForm({ ...form, unit: e.target.value })}>
              <option value="kg">kg</option>
              <option value="g">g</option>
              <option value="l">l</option>
              <option value="ml">ml</option>
              <option value="units">units</option>
            </Select>
            <Input label="Starting stock" type="number" step="0.01" value={form.current_stock} onChange={(e) => setForm({ ...form, current_stock: e.target.value })} />
          </div>
          <Input label="Low stock threshold" type="number" step="0.01" value={form.low_stock_threshold} onChange={(e) => setForm({ ...form, low_stock_threshold: e.target.value })} />
          <Input label="Supplier name" value={form.supplier_name} onChange={(e) => setForm({ ...form, supplier_name: e.target.value })} />
          <Input label="Cost per unit (₹)" type="number" step="0.01" value={form.cost_per_unit} onChange={(e) => setForm({ ...form, cost_per_unit: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>Add ingredient</Button>
        </form>
      </Modal>

      <Modal open={!!restockTarget} onClose={() => setRestockTarget(null)} title={`Restock ${restockTarget?.name || ""}`} size="sm">
        <form onSubmit={submitRestock} className="space-y-4">
          <Input label={`Quantity to add (${restockTarget?.unit})`} type="number" step="0.01" required value={restockQty} onChange={(e) => setRestockQty(e.target.value)} />
          <Button type="submit" className="w-full" loading={saving}>Confirm restock</Button>
        </form>
      </Modal>

      <Modal open={!!batchTarget} onClose={() => setBatchTarget(null)} title={`Add batch: ${batchTarget?.name || ""}`} size="sm">
        <form onSubmit={submitBatch} className="space-y-4">
          <p className="text-xs text-slate-muted -mt-1">Tracking a batch with its own expiry date also adds to current stock.</p>
          <Input label={`Quantity (${batchTarget?.unit})`} type="number" step="0.01" required value={batchForm.quantity} onChange={(e) => setBatchForm({ ...batchForm, quantity: e.target.value })} />
          <Input label="Expiry date" type="date" required value={batchForm.expiry_date} onChange={(e) => setBatchForm({ ...batchForm, expiry_date: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>Record batch</Button>
        </form>
      </Modal>
    </div>
  );
}
