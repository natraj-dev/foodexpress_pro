import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { groupOrderApi, restaurantApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const STATUS_TONE = { OPEN: "basil", LOCKED: "saffron", PLACED: "ember", CANCELLED: "neutral" };

export default function GroupOrders() {
  const [groups, setGroups] = useState([]);
  const [restaurants, setRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [joinOpen, setJoinOpen] = useState(false);
  const [restaurantId, setRestaurantId] = useState("");
  const [joinCode, setJoinCode] = useState("");
  const [saving, setSaving] = useState(false);
  const toast = useToast();
  const navigate = useNavigate();

  function load() {
    setLoading(true);
    groupOrderApi.my().then(({ data }) => setGroups(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  useEffect(() => {
    if (createOpen) restaurantApi.list().then(({ data }) => setRestaurants(data));
  }, [createOpen]);

  async function createGroup(e) {
    e.preventDefault();
    setSaving(true);
    try {
      const { data } = await groupOrderApi.create({ restaurant_id: Number(restaurantId) });
      toast.success("Group order created!");
      navigate(`/group-orders/${data.id}`);
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function joinGroup(e) {
    e.preventDefault();
    setSaving(true);
    try {
      const { data } = await groupOrderApi.join(joinCode.trim().toUpperCase());
      toast.success("Joined group order!");
      navigate(`/group-orders/${data.id}`);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Invalid join code."));
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-3xl mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Group orders</h1>
        <div className="flex gap-2">
          <Button variant="subtle" onClick={() => setJoinOpen(true)}>Join with code</Button>
          <Button onClick={() => setCreateOpen(true)}>+ Start a group order</Button>
        </div>
      </div>

      {groups.length === 0 ? (
        <EmptyState icon="👥" title="No group orders yet" description="Start one and invite friends to order together." />
      ) : (
        <div className="space-y-3">
          {groups.map((g) => (
            <Link key={g.id} to={`/group-orders/${g.id}`}>
              <Card hover className="flex items-center justify-between">
                <div>
                  <p className="font-semibold text-ink">{g.restaurant_name}</p>
                  <p className="text-xs text-slate-muted">Code: <span className="font-mono">{g.join_code}</span> · {g.members.length} joined</p>
                </div>
                <div className="text-right">
                  <p className="font-display text-ink">₹{g.grand_total.toFixed(0)}</p>
                  <Badge tone={STATUS_TONE[g.status]}>{g.status}</Badge>
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}

      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Start a group order" size="sm">
        <form onSubmit={createGroup} className="space-y-4">
          <Select label="Restaurant" required value={restaurantId} onChange={(e) => setRestaurantId(e.target.value)}>
            <option value="">Select a restaurant</option>
            {restaurants.map((r) => (
              <option key={r.id} value={r.id}>{r.name}</option>
            ))}
          </Select>
          <Button type="submit" className="w-full" loading={saving}>Create</Button>
        </form>
      </Modal>

      <Modal open={joinOpen} onClose={() => setJoinOpen(false)} title="Join a group order" size="sm">
        <form onSubmit={joinGroup} className="space-y-4">
          <Input label="Join code" required value={joinCode} onChange={(e) => setJoinCode(e.target.value)} placeholder="e.g. AB12CD" className="uppercase font-mono" />
          <Button type="submit" className="w-full" loading={saving}>Join</Button>
        </form>
      </Modal>
    </div>
  );
}
