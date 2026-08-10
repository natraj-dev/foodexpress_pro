import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { userApi, orderApi } from "../../api/endpoints";
import { useCart } from "../../context/CartContext";
import { useToast } from "../../context/ToastContext";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Textarea from "../../components/ui/Textarea";
import EmptyState from "../../components/ui/EmptyState";
import Spinner from "../../components/ui/Spinner";
import { apiErrorMessage } from "../../api/client";

const PAYMENT_METHODS = [
  { value: "CARD", label: "Credit / Debit Card", icon: "💳" },
  { value: "UPI", label: "UPI", icon: "📲" },
  { value: "NET_BANKING", label: "Net Banking", icon: "🏦" },
  { value: "WALLET", label: "FoodExpress Wallet", icon: "👛" },
  { value: "COD", label: "Cash on Delivery", icon: "💵" },
];

export default function Checkout() {
  const { cart, refreshCart } = useCart();
  const toast = useToast();
  const navigate = useNavigate();

  const [addresses, setAddresses] = useState([]);
  const [addressId, setAddressId] = useState(null);
  const [method, setMethod] = useState("CARD");
  const [instructions, setInstructions] = useState("");
  const [loading, setLoading] = useState(true);
  const [placing, setPlacing] = useState(false);

  useEffect(() => {
    userApi.listAddresses().then(({ data }) => {
      setAddresses(data);
      const def = data.find((a) => a.is_default) || data[0];
      if (def) setAddressId(def.id);
      setLoading(false);
    });
  }, []);

  async function placeOrder() {
    if (!addressId) return toast.error("Please select a delivery address.");
    setPlacing(true);
    try {
      const { data } = await orderApi.checkout({ delivery_address_id: addressId, payment_method: method, special_instructions: instructions || undefined });
      await refreshCart();
      toast.success("Order placed! Tracking it now.");
      navigate(`/orders/${data.id}`);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not place your order."));
    } finally {
      setPlacing(false);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  if (!cart.items.length) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-16">
        <EmptyState icon="🛒" title="Your cart is empty" action={<Link to="/"><Button>Browse restaurants</Button></Link>} />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-6">Checkout</h1>

      <Card className="mb-5">
        <h2 className="font-semibold text-ink mb-3">Delivery address</h2>
        {addresses.length === 0 ? (
          <EmptyState
            icon="📍"
            title="No saved addresses"
            description="Add a delivery address to continue."
            action={<Link to="/addresses"><Button size="sm">Add address</Button></Link>}
          />
        ) : (
          <div className="space-y-2">
            {addresses.map((a) => (
              <label key={a.id} className={`flex items-start gap-3 border rounded-xl p-3 cursor-pointer ${addressId === a.id ? "border-ember bg-ember-light/40" : "border-paper-dim"}`}>
                <input type="radio" name="address" checked={addressId === a.id} onChange={() => setAddressId(a.id)} className="mt-1" />
                <div>
                  <p className="text-sm font-semibold text-ink">{a.label}</p>
                  <p className="text-xs text-slate-muted">{a.line1}, {a.line2 ? `${a.line2}, ` : ""}{a.city}, {a.state} {a.postal_code}</p>
                </div>
              </label>
            ))}
            <Link to="/addresses" className="text-xs font-semibold text-ember block mt-1">+ Add another address</Link>
          </div>
        )}
      </Card>

      <Card className="mb-5">
        <h2 className="font-semibold text-ink mb-3">Payment method</h2>
        <div className="grid grid-cols-2 gap-2">
          {PAYMENT_METHODS.map((m) => (
            <label key={m.value} className={`flex items-center gap-2 border rounded-xl px-3 py-2.5 cursor-pointer ${method === m.value ? "border-ember bg-ember-light/40" : "border-paper-dim"}`}>
              <input type="radio" name="method" checked={method === m.value} onChange={() => setMethod(m.value)} />
              <span>{m.icon}</span>
              <span className="text-sm text-ink">{m.label}</span>
            </label>
          ))}
        </div>
      </Card>

      <Card className="mb-5">
        <Textarea label="Delivery instructions (optional)" value={instructions} onChange={(e) => setInstructions(e.target.value)} placeholder="e.g. Ring the bell twice, leave at the door..." />
      </Card>

      <Card>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between"><span className="text-slate-muted">Subtotal</span><span>₹{cart.subtotal.toFixed(2)}</span></div>
          {cart.discount_amount > 0 && <div className="flex justify-between text-basil"><span>Discount</span><span>−₹{cart.discount_amount.toFixed(2)}</span></div>}
          <div className="flex justify-between"><span className="text-slate-muted">Tax</span><span>₹{cart.estimated_tax.toFixed(2)}</span></div>
          <div className="flex justify-between"><span className="text-slate-muted">Delivery fee</span><span>₹{cart.estimated_delivery_fee.toFixed(2)}</span></div>
          <div className="flex justify-between font-display text-lg text-ink pt-2 border-t border-paper-dim">
            <span>Total</span><span>₹{cart.estimated_total.toFixed(2)}</span>
          </div>
        </div>
        <Button className="w-full mt-5" size="lg" loading={placing} onClick={placeOrder}>Place order</Button>
      </Card>
    </div>
  );
}
