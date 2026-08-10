import { useEffect, useState } from "react";
import { deliveryApi, deliveryAdvancedApi } from "../../api/endpoints";
import { TicketCard } from "../../components/ui/TicketRail";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import ChatPanel from "../../components/ChatPanel";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const NEXT_STATUS = { ASSIGNED: "PICKED_UP", PICKED_UP: "EN_ROUTE", EN_ROUTE: "DELIVERED" };
const NEXT_LABEL = { ASSIGNED: "Mark picked up", PICKED_UP: "Start delivering", EN_ROUTE: "Mark delivered" };
const STATUS_TONE = { ASSIGNED: "saffron", PICKED_UP: "saffron", EN_ROUTE: "ember", DELIVERED: "basil", FAILED: "maroon" };

export default function MyDeliveries() {
  const [deliveries, setDeliveries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [sharingId, setSharingId] = useState(null);
  const [chatOrderId, setChatOrderId] = useState(null);
  const [otpTarget, setOtpTarget] = useState(null);
  const [otpValue, setOtpValue] = useState("");
  const [timelineFor, setTimelineFor] = useState(null);
  const [timeline, setTimeline] = useState([]);
  const toast = useToast();

  function load() {
    setLoading(true);
    deliveryApi.myDeliveries().then(({ data }) => setDeliveries(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  useEffect(() => {
    if (!sharingId || !navigator.geolocation) return;
    const watchId = navigator.geolocation.watchPosition(
      (pos) => {
        deliveryApi.updateLocation({ latitude: pos.coords.latitude, longitude: pos.coords.longitude }).catch(() => {});
      },
      () => {},
      { enableHighAccuracy: true }
    );
    return () => navigator.geolocation.clearWatch(watchId);
  }, [sharingId]);

  async function advance(delivery, otp = null) {
    const nextStatus = NEXT_STATUS[delivery.status];
    if (!nextStatus) return;
    if (nextStatus === "DELIVERED" && otp === null) {
      setOtpTarget(delivery);
      setOtpValue("");
      return;
    }
    setBusyId(delivery.id);
    try {
      await deliveryApi.updateStatus(delivery.id, nextStatus, otp || undefined);
      toast.success(`Marked as ${nextStatus.replace(/_/g, " ").toLowerCase()}.`);
      if (nextStatus === "DELIVERED") setSharingId(null);
      setOtpTarget(null);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Incorrect OTP."));
    } finally {
      setBusyId(null);
    }
  }

  async function viewTimeline(delivery) {
    setTimelineFor(delivery.id);
    const { data } = await deliveryAdvancedApi.timeline(delivery.id);
    setTimeline(data);
  }

  const active = deliveries.filter((d) => ["ASSIGNED", "PICKED_UP", "EN_ROUTE"].includes(d.status));
  const past = deliveries.filter((d) => ["DELIVERED", "FAILED"].includes(d.status));

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">My deliveries</h1>

      {active.length === 0 ? (
        <EmptyState icon="🛵" title="No active deliveries" description="Accept a delivery from the Available Deliveries tab." />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-10">
          {active.map((d) => (
            <TicketCard key={d.id} tilt className="p-4">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs text-slate-muted">Delivery #{d.id}</span>
                <Badge tone={STATUS_TONE[d.status]}>{d.status.replace(/_/g, " ")}</Badge>
              </div>
              <div className="ticket-stub-line my-3" />
              <p className="text-sm text-ink">🏠 Drop: {d.drop_lat.toFixed(4)}, {d.drop_lng.toFixed(4)}</p>
              <p className="text-xs text-slate-muted mt-1">ETA ~{d.estimated_minutes} min · {d.distance_km} km</p>
              <div className="flex flex-wrap gap-2 mt-3">
                <Button size="sm" loading={busyId === d.id} onClick={() => advance(d)}>{NEXT_LABEL[d.status]}</Button>
                {d.status !== "ASSIGNED" && (
                  <Button size="sm" variant={sharingId === d.id ? "danger" : "subtle"} onClick={() => setSharingId(sharingId === d.id ? null : d.id)}>
                    {sharingId === d.id ? "Stop sharing GPS" : "Share live GPS"}
                  </Button>
                )}
                <Button size="sm" variant="ghost" onClick={() => setChatOrderId(chatOrderId === d.order_id ? null : d.order_id)}>💬 Chat</Button>
                <Button size="sm" variant="ghost" onClick={() => viewTimeline(d)}>🕘 Timeline</Button>
              </div>
              {chatOrderId === d.order_id && (
                <div className="mt-3">
                  <ChatPanel threadType="CUSTOMER_DELIVERY" orderId={d.order_id} emptyText="Message the customer about this delivery." />
                </div>
              )}
              {timelineFor === d.id && (
                <div className="mt-3 space-y-1.5 border-t border-paper-dim pt-3">
                  {timeline.length === 0 ? (
                    <p className="text-xs text-slate-faint">No events yet.</p>
                  ) : (
                    timeline.map((e) => (
                      <p key={e.id} className="text-xs text-slate-muted">
                        <span className="font-semibold text-ink">{e.event_type.replace(/_/g, " ")}</span> · {new Date(e.created_at).toLocaleTimeString()}
                      </p>
                    ))
                  )}
                </div>
              )}
            </TicketCard>
          ))}
        </div>
      )}

      <h2 className="font-display text-lg text-ink mb-3">Past deliveries</h2>
      {past.length === 0 ? (
        <p className="text-sm text-slate-faint">No completed deliveries yet.</p>
      ) : (
        <div className="space-y-2">
          {past.map((d) => (
            <div key={d.id} className="flex items-center justify-between bg-white border border-paper-dim rounded-xl px-4 py-3">
              <span className="text-sm text-ink">Delivery #{d.id}</span>
              <Badge tone={STATUS_TONE[d.status]}>{d.status}</Badge>
            </div>
          ))}
        </div>
      )}

      <Modal open={!!otpTarget} onClose={() => setOtpTarget(null)} title="Enter delivery OTP" size="sm">
        <p className="text-sm text-slate-muted mb-3">Ask the customer for their 4-digit confirmation code (if they generated one) to complete this delivery.</p>
        <Input label="OTP (leave blank if none was set)" value={otpValue} onChange={(e) => setOtpValue(e.target.value)} placeholder="1234" maxLength={4} />
        <Button className="w-full mt-4" loading={busyId === otpTarget?.id} onClick={() => advance(otpTarget, otpValue || "")}>Confirm delivery</Button>
      </Modal>
    </div>
  );
}
