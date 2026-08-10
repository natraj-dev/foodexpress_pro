import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { reservationApi, restaurantApi } from "../../api/endpoints";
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

const STATUS_TONE = { PENDING: "saffron", CONFIRMED: "basil", CANCELLED: "maroon", COMPLETED: "neutral", NO_SHOW: "maroon" };

export default function Reservations() {
  const [reservations, setReservations] = useState([]);
  const [restaurants, setRestaurants] = useState([]);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [bookOpen, setBookOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({ restaurant_id: "", table_id: "", reservation_date: "", reservation_time: "", party_size: 2, special_requests: "" });
  const toast = useToast();

  function load() {
    setLoading(true);
    reservationApi.my().then(({ data }) => setReservations(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  useEffect(() => {
    if (bookOpen) restaurantApi.list().then(({ data }) => setRestaurants(data));
  }, [bookOpen]);

  useEffect(() => {
    if (form.restaurant_id) {
      reservationApi.listTables(form.restaurant_id).then(({ data }) => setTables(data));
    } else {
      setTables([]);
    }
  }, [form.restaurant_id]);

  async function submitBooking(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await reservationApi.book({
        restaurant_id: Number(form.restaurant_id),
        table_id: form.table_id ? Number(form.table_id) : null,
        reservation_date: form.reservation_date,
        reservation_time: form.reservation_time,
        party_size: Number(form.party_size),
        special_requests: form.special_requests || undefined,
      });
      toast.success("Table reserved!");
      setBookOpen(false);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not book this table."));
    } finally {
      setSaving(false);
    }
  }

  async function cancel(id) {
    await reservationApi.cancel(id);
    toast.success("Reservation cancelled.");
    load();
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Table reservations</h1>
        <Button onClick={() => setBookOpen(true)}>+ Book a table</Button>
      </div>

      {reservations.length === 0 ? (
        <EmptyState icon="🍽️" title="No reservations yet" />
      ) : (
        <div className="space-y-3">
          {reservations.map((r) => (
            <Card key={r.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-ink">{r.reservation_date} at {r.reservation_time}</p>
                <p className="text-xs text-slate-muted">Party of {r.party_size} {r.confirmation_code && `· Code: ${r.confirmation_code}`}</p>
              </div>
              <div className="flex items-center gap-3">
                <Badge tone={STATUS_TONE[r.status]}>{r.status.replace("_", " ")}</Badge>
                {["PENDING", "CONFIRMED"].includes(r.status) && <button onClick={() => cancel(r.id)} className="text-xs font-semibold text-maroon">Cancel</button>}
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={bookOpen} onClose={() => setBookOpen(false)} title="Book a table">
        <form onSubmit={submitBooking} className="space-y-3">
          <Select label="Restaurant" required value={form.restaurant_id} onChange={(e) => setForm({ ...form, restaurant_id: e.target.value, table_id: "" })}>
            <option value="">Select a restaurant</option>
            {restaurants.map((r) => (
              <option key={r.id} value={r.id}>{r.name}</option>
            ))}
          </Select>
          {tables.length > 0 && (
            <Select label="Table (optional)" value={form.table_id} onChange={(e) => setForm({ ...form, table_id: e.target.value })}>
              <option value="">Any available table</option>
              {tables.map((t) => (
                <option key={t.id} value={t.id}>Table {t.table_number} (seats {t.capacity})</option>
              ))}
            </Select>
          )}
          <div className="grid grid-cols-2 gap-3">
            <Input label="Date" type="date" required value={form.reservation_date} onChange={(e) => setForm({ ...form, reservation_date: e.target.value })} />
            <Input label="Time" type="time" required value={form.reservation_time} onChange={(e) => setForm({ ...form, reservation_time: e.target.value })} />
          </div>
          <Input label="Party size" type="number" min="1" required value={form.party_size} onChange={(e) => setForm({ ...form, party_size: e.target.value })} />
          <Textarea label="Special requests (optional)" value={form.special_requests} onChange={(e) => setForm({ ...form, special_requests: e.target.value })} />
          <Button type="submit" className="w-full" loading={saving}>Book table</Button>
        </form>
      </Modal>
    </div>
  );
}
