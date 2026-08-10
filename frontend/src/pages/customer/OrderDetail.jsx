import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { orderApi, deliveryApi, deliveryAdvancedApi, reviewApi } from "../../api/endpoints";
import { useToast } from "../../context/ToastContext";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import Textarea from "../../components/ui/Textarea";
import TicketRail, { TicketCard } from "../../components/ui/TicketRail";
import ChatPanel from "../../components/ChatPanel";
import { apiErrorMessage } from "../../api/client";

const CANCELLABLE = ["PLACED", "ACCEPTED", "COOKING", "READY_FOR_PICKUP"];
const ACTIVE_TRACKING = ["PLACED", "ACCEPTED", "COOKING", "READY_FOR_PICKUP", "OUT_FOR_DELIVERY"];

export default function OrderDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const toast = useToast();

  const [order, setOrder] = useState(null);
  const [delivery, setDelivery] = useState(null);
  const [loading, setLoading] = useState(true);
  const [cancelOpen, setCancelOpen] = useState(false);
  const [cancelReason, setCancelReason] = useState("");
  const [reviewOpen, setReviewOpen] = useState(false);
  const [chatTab, setChatTab] = useState(null);
  const [deliveryOtp, setDeliveryOtp] = useState(null);
  const [generatingOtp, setGeneratingOtp] = useState(false);
  const [ratings, setRatings] = useState({ restaurant_rating: 5, food_rating: 5, delivery_rating: 5, comment: "" });
  const [submitting, setSubmitting] = useState(false);

  async function load() {
    const { data } = await orderApi.get(id);
    setOrder(data);
    setLoading(false);
    if (ACTIVE_TRACKING.includes(data.status)) {
      try {
        const { data: d } = await deliveryApi.track(id);
        setDelivery(d);
      } catch {
        setDelivery(null);
      }
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 10000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  async function handleCancel() {
    setSubmitting(true);
    try {
      await orderApi.cancel(id, cancelReason || "Changed my mind.");
      toast.success("Order cancelled.");
      setCancelOpen(false);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  async function handleReorder() {
    try {
      await orderApi.reorder(id);
      toast.success("Items added to your cart.");
      navigate("/cart");
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  async function generateOtp() {
    setGeneratingOtp(true);
    try {
      const { data } = await deliveryAdvancedApi.generateOtp(delivery.id);
      setDeliveryOtp(data.otp);
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setGeneratingOtp(false);
    }
  }

  async function submitReview() {
    setSubmitting(true);
    try {
      await reviewApi.create({ order_id: Number(id), ...ratings });
      toast.success("Thanks for your review!");
      setReviewOpen(false);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not submit review."));
    } finally {
      setSubmitting(false);
    }
  }

  if (loading || !order) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <TicketCard tilt className="p-6 mb-6">
        <div className="flex items-center justify-between font-mono text-xs text-slate-muted">
          <span>#{order.order_number}</span>
          <span>{new Date(order.created_at).toLocaleString()}</span>
        </div>
        <div className="ticket-stub-line my-4" />
        <TicketRail status={order.status} />
        {delivery && order.status === "OUT_FOR_DELIVERY" && (
          <p className="text-center text-sm text-ember font-semibold mt-4">🛵 Arriving in ~{delivery.estimated_minutes} min</p>
        )}
        {delivery && order.status === "OUT_FOR_DELIVERY" && (
          <div className="mt-4 text-center">
            {deliveryOtp ? (
              <p className="text-sm text-ink">Share this code with your rider: <span className="font-mono font-bold text-lg text-ember">{deliveryOtp}</span></p>
            ) : (
              <Button size="sm" variant="subtle" loading={generatingOtp} onClick={generateOtp}>Generate delivery confirmation code</Button>
            )}
          </div>
        )}
      </TicketCard>

      <Card className="mb-5">
        <h2 className="font-semibold text-ink mb-3">Items</h2>
        <div className="space-y-2">
          {order.items.map((it) => (
            <div key={it.id} className="flex justify-between text-sm">
              <span className="text-ink">{it.quantity} × {it.food_item_name}{it.selected_add_on_names ? ` (${it.selected_add_on_names})` : ""}</span>
              <span className="text-slate-muted">₹{it.line_total.toFixed(2)}</span>
            </div>
          ))}
        </div>
        <div className="border-t border-paper-dim mt-3 pt-3 space-y-1.5 text-sm">
          <div className="flex justify-between"><span className="text-slate-muted">Subtotal</span><span>₹{order.subtotal.toFixed(2)}</span></div>
          {order.discount_amount > 0 && <div className="flex justify-between text-basil"><span>Discount</span><span>−₹{order.discount_amount.toFixed(2)}</span></div>}
          <div className="flex justify-between"><span className="text-slate-muted">Tax</span><span>₹{order.tax_amount.toFixed(2)}</span></div>
          <div className="flex justify-between"><span className="text-slate-muted">Delivery fee</span><span>₹{order.delivery_fee.toFixed(2)}</span></div>
          <div className="flex justify-between font-display text-base text-ink pt-1"><span>Total</span><span>₹{order.total_amount.toFixed(2)}</span></div>
        </div>
        <div className="flex items-center gap-2 mt-3">
          <Badge tone={order.is_paid ? "basil" : "saffron"}>{order.is_paid ? "Paid" : "Payment pending"}</Badge>
          <Badge tone="neutral">{order.payment_method}</Badge>
        </div>
      </Card>

      <div className="flex flex-wrap gap-2 mb-5">
        {CANCELLABLE.includes(order.status) && <Button variant="danger" onClick={() => setCancelOpen(true)}>Cancel order</Button>}
        {order.status === "DELIVERED" && <Button variant="success" onClick={() => setReviewOpen(true)}>Rate this order</Button>}
        <Button variant="subtle" onClick={handleReorder}>Reorder</Button>
        <Button variant="subtle" onClick={() => setChatTab(chatTab === "restaurant" ? null : "restaurant")}>💬 Chat with restaurant</Button>
        {order.status === "OUT_FOR_DELIVERY" && (
          <Button variant="subtle" onClick={() => setChatTab(chatTab === "delivery" ? null : "delivery")}>💬 Chat with rider</Button>
        )}
      </div>

      {chatTab === "restaurant" && <ChatPanel threadType="CUSTOMER_RESTAURANT" orderId={Number(id)} emptyText="Message the restaurant about this order." />}
      {chatTab === "delivery" && <ChatPanel threadType="CUSTOMER_DELIVERY" orderId={Number(id)} emptyText="Message your delivery partner." />}

      <Modal open={cancelOpen} onClose={() => setCancelOpen(false)} title="Cancel this order?" size="sm">
        <Textarea label="Reason (optional)" value={cancelReason} onChange={(e) => setCancelReason(e.target.value)} placeholder="Let us know why..." />
        <div className="flex gap-3 mt-4">
          <Button variant="subtle" className="flex-1" onClick={() => setCancelOpen(false)}>Keep order</Button>
          <Button variant="danger" className="flex-1" loading={submitting} onClick={handleCancel}>Cancel order</Button>
        </div>
      </Modal>

      <Modal open={reviewOpen} onClose={() => setReviewOpen(false)} title="Rate your order" size="sm">
        <div className="space-y-4">
          {["restaurant_rating", "food_rating", "delivery_rating"].map((field) => (
            <div key={field}>
              <label className="text-sm font-semibold text-ink capitalize block mb-1">{field.replace("_", " ")}</label>
              <div className="flex gap-1">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button key={n} onClick={() => setRatings((r) => ({ ...r, [field]: n }))} className="text-2xl" aria-label={`${n} stars`}>
                    {n <= ratings[field] ? "★" : "☆"}
                  </button>
                ))}
              </div>
            </div>
          ))}
          <Textarea label="Comment (optional)" value={ratings.comment} onChange={(e) => setRatings((r) => ({ ...r, comment: e.target.value }))} />
          <Button className="w-full" loading={submitting} onClick={submitReview}>Submit review</Button>
        </div>
      </Modal>
    </div>
  );
}
