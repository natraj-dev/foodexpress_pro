import { useEffect, useState } from "react";
import { staffApi } from "../../api/endpoints";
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

const EMPTY = { full_name: "", role: "WAITER", phone: "", email: "", hire_date: new Date().toISOString().slice(0, 10), hourly_rate: "" };

export default function Staff() {
  const { activeRestaurant } = useRestaurant();
  const [staff, setStaff] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    Promise.all([staffApi.list(activeRestaurant.id), staffApi.attendanceSummary(activeRestaurant.id)])
      .then(([s, sum]) => {
        setStaff(s.data);
        setSummary(sum.data);
      })
      .finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function saveStaff(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await staffApi.create(activeRestaurant.id, { ...form, hourly_rate: parseFloat(form.hourly_rate) || 0 });
      toast.success("Staff member added.");
      setModalOpen(false);
      setForm(EMPTY);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function markToday(staffId, status) {
    try {
      await staffApi.markAttendance({ staff_id: staffId, attendance_date: new Date().toISOString().slice(0, 10), status });
      toast.success("Attendance marked.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  async function deactivate(staffId) {
    if (!window.confirm("Remove this staff member?")) return;
    await staffApi.deactivate(staffId);
    load();
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to manage staff" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Staff management</h1>
        <Button onClick={() => setModalOpen(true)}>+ Add staff</Button>
      </div>

      {summary && (
        <Card className="mb-6 flex gap-6">
          <div><p className="text-xs text-slate-muted">Total staff</p><p className="font-display text-xl text-ink">{summary.total_staff}</p></div>
          <div><p className="text-xs text-slate-muted">Present today</p><p className="font-display text-xl text-basil">{summary.present}</p></div>
          <div><p className="text-xs text-slate-muted">Absent</p><p className="font-display text-xl text-maroon">{summary.absent}</p></div>
          <div><p className="text-xs text-slate-muted">On leave</p><p className="font-display text-xl text-saffron">{summary.on_leave}</p></div>
          <div><p className="text-xs text-slate-muted">Not marked</p><p className="font-display text-xl text-slate-faint">{summary.not_marked}</p></div>
        </Card>
      )}

      {staff.length === 0 ? (
        <EmptyState icon="👨‍🍳" title="No staff added yet" />
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {staff.map((s) => (
            <Card key={s.id}>
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-semibold text-ink">{s.full_name}</p>
                  <Badge tone="neutral" className="mt-1">{s.role.replace("_", " ")}</Badge>
                </div>
                <div className="text-right">
                  <p className="text-xs text-slate-muted">★ {s.performance_rating.toFixed(1)}</p>
                  <p className="text-xs text-slate-faint">₹{s.hourly_rate}/hr</p>
                </div>
              </div>
              {s.phone && <p className="text-xs text-slate-muted mt-2">{s.phone}</p>}
              <div className="flex gap-2 mt-3 flex-wrap">
                <Button size="sm" variant="success" onClick={() => markToday(s.id, "PRESENT")}>Present</Button>
                <Button size="sm" variant="danger" onClick={() => markToday(s.id, "ABSENT")}>Absent</Button>
                <Button size="sm" variant="subtle" onClick={() => markToday(s.id, "LEAVE")}>Leave</Button>
                <Button size="sm" variant="ghost" onClick={() => deactivate(s.id)}>Remove</Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title="Add staff member">
        <form onSubmit={saveStaff} className="space-y-3">
          <Input label="Full name" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
          <Select label="Role" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
            <option value="MANAGER">Manager</option>
            <option value="CHEF">Chef</option>
            <option value="KITCHEN_HELPER">Kitchen Helper</option>
            <option value="WAITER">Waiter</option>
            <option value="CASHIER">Cashier</option>
            <option value="DELIVERY_COORDINATOR">Delivery Coordinator</option>
          </Select>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            <Input label="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Hire date" type="date" required value={form.hire_date} onChange={(e) => setForm({ ...form, hire_date: e.target.value })} />
            <Input label="Hourly rate (₹)" type="number" value={form.hourly_rate} onChange={(e) => setForm({ ...form, hourly_rate: e.target.value })} />
          </div>
          <Button type="submit" className="w-full" loading={saving}>Add staff member</Button>
        </form>
      </Modal>
    </div>
  );
}
