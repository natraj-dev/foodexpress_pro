import { useEffect, useState } from "react";
import { branchApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const EMPTY = { branch_name: "", branch_manager_name: "", branch_manager_phone: "", address_line: "", city: "", latitude: "", longitude: "" };

export default function Branches() {
  const { activeRestaurant } = useRestaurant();
  const [branches, setBranches] = useState([]);
  const [performance, setPerformance] = useState({});
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    branchApi.list(activeRestaurant.id).then(({ data }) => {
      setBranches(data);
      data.forEach((b) => {
        branchApi.performance(activeRestaurant.id, b.id).then(({ data: p }) => setPerformance((prev) => ({ ...prev, [b.id]: p })));
      });
    }).finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function saveBranch(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await branchApi.create(activeRestaurant.id, { ...form, latitude: parseFloat(form.latitude) || 0, longitude: parseFloat(form.longitude) || 0 });
      toast.success("Branch added.");
      setModalOpen(false);
      setForm(EMPTY);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function removeBranch(id) {
    if (!window.confirm("Remove this branch?")) return;
    await branchApi.remove(activeRestaurant.id, id);
    load();
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to manage branches" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Branches</h1>
        <Button onClick={() => setModalOpen(true)}>+ Add branch</Button>
      </div>

      {branches.length === 0 ? (
        <EmptyState icon="🏬" title="No branches yet" description="Add branches to manage a multi-location operation centrally." />
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {branches.map((b) => (
            <Card key={b.id}>
              <p className="font-semibold text-ink">{b.branch_name}</p>
              <p className="text-xs text-slate-muted mt-1">{b.address_line}, {b.city}</p>
              {b.branch_manager_name && <p className="text-xs text-slate-faint mt-1">Manager: {b.branch_manager_name} {b.branch_manager_phone && `· ${b.branch_manager_phone}`}</p>}
              {performance[b.id] && (
                <div className="flex gap-4 mt-3 text-sm">
                  <span className="text-ink"><strong>{performance[b.id].total_orders}</strong> orders</span>
                  <span className="text-ink"><strong>₹{performance[b.id].total_revenue.toFixed(0)}</strong> revenue</span>
                </div>
              )}
              <button onClick={() => removeBranch(b.id)} className="text-xs font-semibold text-maroon mt-3">Remove branch</button>
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Add branch">
        <form onSubmit={saveBranch} className="space-y-3">
          <Input label="Branch name" required value={form.branch_name} onChange={(e) => setForm({ ...form, branch_name: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Manager name" value={form.branch_manager_name} onChange={(e) => setForm({ ...form, branch_manager_name: e.target.value })} />
            <Input label="Manager phone" value={form.branch_manager_phone} onChange={(e) => setForm({ ...form, branch_manager_phone: e.target.value })} />
          </div>
          <Input label="Address" required value={form.address_line} onChange={(e) => setForm({ ...form, address_line: e.target.value })} />
          <Input label="City" required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Latitude" type="number" step="any" required value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} />
            <Input label="Longitude" type="number" step="any" required value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} />
          </div>
          <Button type="submit" className="w-full" loading={saving}>Add branch</Button>
        </form>
      </Modal>
    </div>
  );
}
