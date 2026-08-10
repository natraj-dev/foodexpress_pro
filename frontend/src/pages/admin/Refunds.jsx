import { useEffect, useState } from "react";
import { refundApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import Textarea from "../../components/ui/Textarea";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { REQUESTED: "saffron", APPROVED: "basil", REJECTED: "maroon", PROCESSED: "basil" };

export default function Refunds() {
  const [refunds, setRefunds] = useState([]);
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);
  const [decisionTarget, setDecisionTarget] = useState(null);
  const [decisionStatus, setDecisionStatus] = useState("APPROVED");
  const [note, setNote] = useState("");
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    refundApi.all(status || undefined).then(({ data }) => setRefunds(data)).finally(() => setLoading(false));
  }
  useEffect(load, [status]);

  function openDecision(refund, decision) {
    setDecisionTarget(refund);
    setDecisionStatus(decision);
    setNote("");
  }

  async function submitDecision() {
    setSaving(true);
    try {
      await refundApi.decide(decisionTarget.id, { status: decisionStatus, admin_note: note, refunded_to: "WALLET" });
      toast.success("Refund updated.");
      setDecisionTarget(null);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Refunds & cancellations</h1>
        <Select value={status} onChange={(e) => setStatus(e.target.value)} className="max-w-[200px]">
          <option value="">All statuses</option>
          <option value="REQUESTED">Requested</option>
          <option value="APPROVED">Approved</option>
          <option value="REJECTED">Rejected</option>
          <option value="PROCESSED">Processed</option>
        </Select>
      </div>

      {loading ? (
        <Spinner />
      ) : refunds.length === 0 ? (
        <EmptyState icon="↩️" title="No refunds match this filter" />
      ) : (
        <div className="space-y-3">
          {refunds.map((r) => (
            <Card key={r.id} className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-ink">Order #{r.order_id} · ₹{r.amount.toFixed(2)}</p>
                <p className="text-xs text-slate-muted">{r.reason.replace(/_/g, " ")} — {r.reason_note || "No note"}</p>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone={STATUS_TONE[r.status]}>{r.status}</Badge>
                {r.status === "REQUESTED" && (
                  <>
                    <Button size="sm" variant="success" onClick={() => openDecision(r, "APPROVED")}>Approve</Button>
                    <Button size="sm" variant="danger" onClick={() => openDecision(r, "REJECTED")}>Reject</Button>
                  </>
                )}
                {r.status === "APPROVED" && (
                  <Button size="sm" variant="primary" onClick={() => openDecision(r, "PROCESSED")}>Mark processed (credit wallet)</Button>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={!!decisionTarget} onClose={() => setDecisionTarget(null)} title={`Confirm: ${decisionStatus}`} size="sm">
        <Textarea label="Note (optional)" value={note} onChange={(e) => setNote(e.target.value)} />
        <Button className="w-full mt-4" loading={saving} onClick={submitDecision}>Confirm</Button>
      </Modal>
    </div>
  );
}
