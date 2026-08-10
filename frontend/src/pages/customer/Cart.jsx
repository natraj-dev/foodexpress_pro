import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useCart } from "../../context/CartContext";
import { userApi, scheduledOrderApi } from "../../api/endpoints";
import Button from "../../components/ui/Button";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Cart() {
  const { cart, updateItemQuantity, removeItem, applyCoupon, removeCoupon, clearCart, loading } = useCart();
  const [couponInput, setCouponInput] = useState("");
  const [applying, setApplying] = useState(false);
  const [scheduleOpen, setScheduleOpen] = useState(false);
  const [addresses, setAddresses] = useState([]);
  const [scheduleForm, setScheduleForm] = useState({ delivery_address_id: "", scheduled_for: "", recurrence: "NONE", payment_method: "COD" });
  const [scheduling, setScheduling] = useState(false);
  const toast = useToast();
  const navigate = useNavigate();

  useEffect(() => {
    if (scheduleOpen) {
      userApi.listAddresses().then(({ data }) => {
        setAddresses(data);
        const def = data.find((a) => a.is_default) || data[0];
        if (def) setScheduleForm((f) => ({ ...f, delivery_address_id: def.id }));
      });
    }
  }, [scheduleOpen]);

  async function handleApplyCoupon() {
    if (!couponInput.trim()) return;
    setApplying(true);
    try {
      await applyCoupon(couponInput.trim().toUpperCase());
      toast.success("Coupon applied!");
    } catch (err) {
      toast.error(apiErrorMessage(err, "Invalid coupon."));
    } finally {
      setApplying(false);
    }
  }

  async function submitSchedule(e) {
    e.preventDefault();
    if (!scheduleForm.delivery_address_id) return toast.error("Please select a delivery address.");
    setScheduling(true);
    try {
      await scheduledOrderApi.create({
        restaurant_id: cart.restaurant_id,
        delivery_address_id: Number(scheduleForm.delivery_address_id),
        items: cart.items.map((i) => ({ food_item_id: i.food_item_id, quantity: i.quantity })),
        payment_method: scheduleForm.payment_method,
        scheduled_for: new Date(scheduleForm.scheduled_for).toISOString(),
        recurrence: scheduleForm.recurrence,
      });
      await clearCart();
      toast.success("Order scheduled!");
      setScheduleOpen(false);
      navigate("/scheduled-orders");
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not schedule this order."));
    } finally {
      setScheduling(false);
    }
  }

  if (!loading && cart.items.length === 0) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-16">
        <EmptyState
          icon="🛒"
          title="Your cart is empty"
          description="Browse restaurants and add something delicious."
          action={<Link to="/"><Button>Browse restaurants</Button></Link>}
        />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-1">Your cart</h1>
      <p className="text-sm text-slate-muted mb-6">Ordering from <strong>{cart.restaurant_name}</strong></p>

      <div className="space-y-3 mb-6">
        {cart.items.map((item) => (
          <Card key={item.id} className="flex items-center gap-4">
            <div className="flex-1 min-w-0">
              <p className="font-semibold text-ink truncate">{item.food_item_name}</p>
              {item.selected_add_on_names?.length > 0 && (
                <p className="text-xs text-slate-muted truncate">+ {item.selected_add_on_names.join(", ")}</p>
              )}
              <p className="text-sm text-slate-muted mt-0.5">₹{item.unit_price.toFixed(0)} each</p>
            </div>
            <div className="flex items-center gap-2 border border-paper-dim rounded-full px-1">
              <button
                onClick={() => (item.quantity > 1 ? updateItemQuantity(item.id, item.quantity - 1) : removeItem(item.id))}
                className="w-7 h-7 rounded-full hover:bg-paper text-ink font-bold"
                aria-label="Decrease quantity"
              >
                −
              </button>
              <span className="w-6 text-center text-sm font-semibold">{item.quantity}</span>
              <button
                onClick={() => updateItemQuantity(item.id, item.quantity + 1)}
                className="w-7 h-7 rounded-full hover:bg-paper text-ink font-bold"
                aria-label="Increase quantity"
              >
                +
              </button>
            </div>
            <span className="font-display text-ink w-16 text-right">₹{item.line_total.toFixed(0)}</span>
          </Card>
        ))}
      </div>

      <Card className="mb-6">
        <p className="text-sm font-semibold text-ink mb-2">Have a coupon?</p>
        {cart.coupon_code ? (
          <div className="flex items-center justify-between bg-basil-light rounded-lg px-3 py-2">
            <span className="text-sm font-semibold text-basil">{cart.coupon_code} applied</span>
            <button onClick={() => removeCoupon()} className="text-xs text-maroon font-semibold">Remove</button>
          </div>
        ) : (
          <div className="flex gap-2">
            <Input value={couponInput} onChange={(e) => setCouponInput(e.target.value)} placeholder="Enter coupon code" className="uppercase" />
            <Button variant="subtle" onClick={handleApplyCoupon} loading={applying}>Apply</Button>
          </div>
        )}
      </Card>

      <Card>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between"><span className="text-slate-muted">Subtotal</span><span>₹{cart.subtotal.toFixed(2)}</span></div>
          {cart.discount_amount > 0 && (
            <div className="flex justify-between text-basil"><span>Discount</span><span>−₹{cart.discount_amount.toFixed(2)}</span></div>
          )}
          <div className="flex justify-between"><span className="text-slate-muted">Estimated tax</span><span>₹{cart.estimated_tax.toFixed(2)}</span></div>
          <div className="flex justify-between"><span className="text-slate-muted">Delivery fee</span><span>₹{cart.estimated_delivery_fee.toFixed(2)}</span></div>
          <div className="flex justify-between font-display text-lg text-ink pt-2 border-t border-paper-dim">
            <span>Total</span><span>₹{cart.estimated_total.toFixed(2)}</span>
          </div>
        </div>
        <Button className="w-full mt-5" size="lg" onClick={() => navigate("/checkout")}>Proceed to checkout</Button>
        <Button variant="ghost" className="w-full mt-2" onClick={() => setScheduleOpen(true)}>🕒 Schedule for later instead</Button>
      </Card>

      <Modal open={scheduleOpen} onClose={() => setScheduleOpen(false)} title="Schedule this order">
        <form onSubmit={submitSchedule} className="space-y-3">
          <p className="text-xs text-slate-muted -mt-1 mb-2">Note: add-ons aren't carried over to scheduled orders.</p>
          <Select label="Delivery address" required value={scheduleForm.delivery_address_id} onChange={(e) => setScheduleForm({ ...scheduleForm, delivery_address_id: e.target.value })}>
            <option value="">Select an address</option>
            {addresses.map((a) => (
              <option key={a.id} value={a.id}>{a.label} -- {a.line1}, {a.city}</option>
            ))}
          </Select>
          <Input label="Deliver at" type="datetime-local" required value={scheduleForm.scheduled_for} onChange={(e) => setScheduleForm({ ...scheduleForm, scheduled_for: e.target.value })} />
          <Select label="Repeat" value={scheduleForm.recurrence} onChange={(e) => setScheduleForm({ ...scheduleForm, recurrence: e.target.value })}>
            <option value="NONE">Doesn't repeat</option>
            <option value="DAILY">Daily</option>
            <option value="WEEKLY">Weekly</option>
          </Select>
          <Select label="Payment method" value={scheduleForm.payment_method} onChange={(e) => setScheduleForm({ ...scheduleForm, payment_method: e.target.value })}>
            <option value="COD">Cash on Delivery</option>
            <option value="CARD">Card</option>
            <option value="UPI">UPI</option>
          </Select>
          <Button type="submit" className="w-full" loading={scheduling}>Schedule order</Button>
        </form>
      </Modal>
    </div>
  );
}
