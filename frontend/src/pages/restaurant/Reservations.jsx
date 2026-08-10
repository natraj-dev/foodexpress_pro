import { useEffect, useState } from "react";
import { reservationApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { PENDING: "saffron", CONFIRMED: "basil", CANCELLED: "maroon", COMPLETED: "neutral", NO_SHOW: "maroon" };

export default function Reservations() {
  const { activeRestaurant } = useRestaurant();
  const [reservations, setReservations] = useState([]);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [tableModalOpen, setTableModalOpen] = useState(false);
  const [tableForm, setTableForm] = useState({ table_number: "", capacity: 2 });
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    Promise.all([reservationApi.forRestaurant(activeRestaurant.id), reservationApi.listTables(activeRestaurant.id)])
      .then(([r, t]) => {
        setReservations(r.data);
        setTables(t.data);
      })
      .finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function updateStatus(id, status) {
    try {
      await reservationApi.updateStatus(id, status);
      toast.success("Reservation updated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  async function addTable(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await reservationApi.createTable(activeRestaurant.id, { table_number: tableForm.table_number, capacity: Number(tableForm.capacity) });
      toast.success("Table added.");
      setTableModalOpen(false);
      setTableForm({ table_number: "", capacity: 2 });
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to manage reservations" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Table reservations</h1>
        <Button variant="subtle" onClick={() => setTableModalOpen(true)}>+ Add table</Button>
      </div>

      <div className="flex flex-wrap gap-2 mb-6">
        {tables.map((t) => (
          <Badge key={t.id} tone="neutral">Table {t.table_number} · seats {t.capacity}</Badge>
        ))}
        {tables.length === 0 && <p className="text-sm text-slate-faint">No tables set up yet -- add some so guests can pick a specific table.</p>}
      </div>

      {reservations.length === 0 ? (
        <EmptyState icon="🍽️" title="No reservations yet" />
      ) : (
        <div className="space-y-3">
          {reservations.map((r) => (
            <Card key={r.id} className="flex items-center justify-between flex-wrap gap-2">
              <div>
                <p className="font-semibold text-ink">{r.reservation_date} at {r.reservation_time}</p>
                <p className="text-xs text-slate-muted">Party of {r.party_size} {r.special_requests && `· "${r.special_requests}"`}</p>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone={STATUS_TONE[r.status]}>{r.status.replace("_", " ")}</Badge>
                {r.status === "PENDING" && <Button size="sm" variant="success" onClick={() => updateStatus(r.id, "CONFIRMED")}>Confirm</Button>}
                {["PENDING", "CONFIRMED"].includes(r.status) && <Button size="sm" variant="danger" onClick={() => updateStatus(r.id, "CANCELLED")}>Cancel</Button>}
                {r.status === "CONFIRMED" && <Button size="sm" variant="subtle" onClick={() => updateStatus(r.id, "COMPLETED")}>Mark completed</Button>}
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={tableModalOpen} onClose={() => setTableModalOpen(false)} title="Add a table" size="sm">
        <form onSubmit={addTable} className="space-y-3">
          <Input label="Table number/name" required value={tableForm.table_number} onChange={(e) => setTableForm({ ...tableForm, table_number: e.target.value })} placeholder="T-01" />
          <Input label="Seating capacity" type="number" min="1" required value={tableForm.capacity} onChange={(e) => setTableForm({ ...tableForm, capacity: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>Add table</Button>
        </form>
      </Modal>
    </div>
  );
}
