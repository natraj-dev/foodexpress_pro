import { useEffect, useState } from "react";
import { restaurantApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Modal from "../../components/ui/Modal";
import Textarea from "../../components/ui/Textarea";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function RestaurantApprovals() {
  const [restaurants, setRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [rejectTarget, setRejectTarget] = useState(null);
  const [reason, setReason] = useState("");
  const [busyId, setBusyId] = useState(null);
  const toast = useToast();

  function load() {
    setLoading(true);
    restaurantApi.adminPending().then(({ data }) => setRestaurants(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function approve(id) {
    setBusyId(id);
    try {
      await restaurantApi.approve(id, { status: "APPROVED" });
      toast.success("Restaurant approved.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  }

  async function reject() {
    setBusyId(rejectTarget);
    try {
      await restaurantApi.approve(rejectTarget, { status: "REJECTED", rejection_reason: reason });
      toast.success("Restaurant rejected.");
      setRejectTarget(null);
      setReason("");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Restaurant approvals</h1>
      {restaurants.length === 0 ? (
        <EmptyState icon="✅" title="No pending restaurants" description="All registrations have been reviewed." />
      ) : (
        <div className="space-y-4">
          {restaurants.map((r) => (
            <Card key={r.id}>
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h3 className="font-display text-lg text-ink">{r.name}</h3>
                  <p className="text-sm text-slate-muted">{r.cuisine_types}</p>
                  <p className="text-xs text-slate-faint mt-1">{r.address_line}, {r.city}</p>
                  <p className="text-xs text-slate-faint">GST: {r.gst_number || "—"} · License: {r.license_number || "—"}</p>
                </div>
                <div className="flex gap-2 shrink-0">
                  <Button size="sm" variant="success" loading={busyId === r.id} onClick={() => approve(r.id)}>Approve</Button>
                  <Button size="sm" variant="danger" onClick={() => setRejectTarget(r.id)}>Reject</Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={!!rejectTarget} onClose={() => setRejectTarget(null)} title="Reject restaurant" size="sm">
        <Textarea label="Reason" value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g. Incomplete GST documentation" />
        <Button className="w-full mt-4" variant="danger" loading={busyId === rejectTarget} onClick={reject}>Reject</Button>
      </Modal>
    </div>
  );
}
