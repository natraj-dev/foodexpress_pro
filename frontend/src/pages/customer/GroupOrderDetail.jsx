import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { groupOrderApi, menuApi, userApi } from "../../api/endpoints";
import { useAuth } from "../../context/AuthContext";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import DietMark from "../../components/ui/DietMark";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { OPEN: "basil", LOCKED: "saffron", PLACED: "ember", CANCELLED: "neutral" };

export default function GroupOrderDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();

  const [group, setGroup] = useState(null);
  const [items, setItems] = useState([]);
  const [addresses, setAddresses] = useState([]);
  const [addressId, setAddressId] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  function load() {
    setLoading(true);
    groupOrderApi.get(id).then(({ data }) => {
      setGroup(data);
      return menuApi.listFoodItems(data.restaurant_id, { available_only: true });
    }).then(({ data }) => setItems(data)).finally(() => setLoading(false));
  }
  useEffect(load, [id]);

  useEffect(() => {
    userApi.listAddresses().then(({ data }) => setAddresses(data));
  }, []);

  async function addItem(foodItemId) {
    setBusy(true);
    try {
      const { data } = await groupOrderApi.addItem(id, { food_item_id: foodItemId, quantity: 1 });
      setGroup(data);
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function removeItem(itemId) {
    const { data } = await groupOrderApi.removeItem(id, itemId);
    setGroup(data);
  }

  async function finalize() {
    const { data } = await groupOrderApi.finalize(id);
    setGroup(data);
    toast.success("Your selection is finalized.");
  }

  async function lockGroup() {
    const { data } = await groupOrderApi.lock(id);
    setGroup(data);
  }

  async function placeOrder() {
    if (!addressId) return toast.error("Select a delivery address first.");
    setBusy(true);
    try {
      const { data } = await groupOrderApi.place(id, "CARD", addressId);
      setGroup(data);
      toast.success("Group order placed!");
      if (data.order_id) navigate(`/orders/${data.order_id}`);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not place the group order."));
    } finally {
      setBusy(false);
    }
  }

  if (loading || !group) return <Spinner className="h-9 w-9 mt-16" />;

  const currentUserMember = group.members.find((m) => m.display_name === user.full_name) || group.members[0];
  const amHost = currentUserMember?.is_host;

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center justify-between mb-2">
        <h1 className="font-display text-2xl text-ink">{group.restaurant_name}</h1>
        <Badge tone={STATUS_TONE[group.status]}>{group.status}</Badge>
      </div>
      <p className="text-sm text-slate-muted mb-6">
        Share join code <span className="font-mono font-bold text-ember">{group.join_code}</span> so friends can add their own items.
      </p>

      {group.status === "OPEN" && (
        <Card className="mb-6">
          <h2 className="font-semibold text-ink mb-3">Add items to your selection</h2>
          <div className="grid sm:grid-cols-2 gap-2 max-h-72 overflow-y-auto">
            {items.map((item) => (
              <button
                key={item.id}
                disabled={busy}
                onClick={() => addItem(item.id)}
                className="flex items-center justify-between border border-paper-dim rounded-lg px-3 py-2 text-left hover:border-ember disabled:opacity-50"
              >
                <span className="flex items-center gap-1.5 text-sm text-ink"><DietMark type={item.food_type} />{item.name}</span>
                <span className="text-xs text-slate-muted">₹{item.price.toFixed(0)}</span>
              </button>
            ))}
          </div>
        </Card>
      )}

      <div className="space-y-3 mb-6">
        {group.members.map((m) => (
          <Card key={m.id}>
            <div className="flex items-center justify-between mb-2">
              <span className="font-semibold text-ink">{m.display_name} {m.is_host && <span className="text-xs text-ember">(host)</span>}</span>
              <div className="flex items-center gap-2">
                {m.has_finalized && <Badge tone="basil">Finalized</Badge>}
                <span className="text-sm text-slate-muted">₹{m.subtotal.toFixed(0)}</span>
              </div>
            </div>
            {m.items.length === 0 ? (
              <p className="text-xs text-slate-faint">No items added yet.</p>
            ) : (
              <div className="space-y-1">
                {m.items.map((it) => (
                  <div key={it.id} className="flex items-center justify-between text-sm">
                    <span className="text-ink">{it.quantity} × {it.food_item_name}</span>
                    <span className="flex items-center gap-2 text-slate-muted">
                      ₹{it.line_total.toFixed(0)}
                      {group.status === "OPEN" && m.display_name === currentUserMember?.display_name && (
                        <button onClick={() => removeItem(it.id)} className="text-maroon text-xs">✕</button>
                      )}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </Card>
        ))}
      </div>

      <Card>
        <div className="flex justify-between font-display text-lg text-ink mb-4">
          <span>Grand total</span><span>₹{group.grand_total.toFixed(2)}</span>
        </div>

        {group.status === "OPEN" && !currentUserMember?.has_finalized && (
          <Button variant="subtle" className="w-full mb-2" onClick={finalize}>Finalize my selection</Button>
        )}

        {amHost && group.status === "OPEN" && (
          <Button variant="dark" className="w-full mb-2" onClick={lockGroup}>Lock group order (no more additions)</Button>
        )}

        {amHost && group.status === "LOCKED" && (
          <div className="space-y-3">
            <Select label="Delivery address" value={addressId} onChange={(e) => setAddressId(e.target.value)}>
              <option value="">Select an address</option>
              {addresses.map((a) => (
                <option key={a.id} value={a.id}>{a.label} -- {a.line1}</option>
              ))}
            </Select>
            <Button className="w-full" loading={busy} onClick={placeOrder}>Place & pay for group order</Button>
          </div>
        )}

        {group.status === "PLACED" && <p className="text-sm text-basil font-semibold text-center">This group order has been placed 🎉</p>}
      </Card>
    </div>
  );
}
