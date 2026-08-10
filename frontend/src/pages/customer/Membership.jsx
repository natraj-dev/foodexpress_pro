import { useEffect, useState } from "react";
import { membershipApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const TIER_STYLE = {
  SILVER: { tone: "neutral", emoji: "🥈" },
  GOLD: { tone: "saffron", emoji: "🥇" },
  PLATINUM: { tone: "ember", emoji: "💎" },
};

export default function Membership() {
  const [plans, setPlans] = useState([]);
  const [current, setCurrent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [subscribing, setSubscribing] = useState(null);
  const toast = useToast();

  function load() {
    setLoading(true);
    Promise.all([membershipApi.listPlans(), membershipApi.my()]).then(([p, m]) => {
      setPlans(p.data);
      setCurrent(m.data);
    }).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function subscribe(planId) {
    setSubscribing(planId);
    try {
      await membershipApi.subscribe({ plan_id: planId, payment_method: "WALLET" });
      toast.success("Membership activated!");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not subscribe. Check your wallet balance."));
    } finally {
      setSubscribing(null);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-1">Membership plans</h1>
      <p className="text-sm text-slate-muted mb-6">Save on every order with exclusive discounts and free delivery.</p>

      {current && (
        <Card className="bg-ink text-flour bg-grain mb-6">
          <p className="text-flour/60 text-xs uppercase tracking-wide font-semibold">Active plan</p>
          <p className="font-display text-2xl mt-1">{TIER_STYLE[current.plan.tier].emoji} {current.plan.tier}</p>
          <p className="text-sm text-flour/70 mt-1">Renews / expires {new Date(current.expires_at).toLocaleDateString()}</p>
        </Card>
      )}

      <div className="grid sm:grid-cols-3 gap-5">
        {plans.map((p) => {
          const style = TIER_STYLE[p.tier];
          const isCurrent = current?.plan.id === p.id;
          return (
            <Card key={p.id} className={isCurrent ? "border-2 border-ember" : ""}>
              <div className="text-3xl mb-2">{style.emoji}</div>
              <h3 className="font-display text-xl text-ink">{p.tier}</h3>
              <p className="font-display text-2xl text-ember mt-1">₹{p.price.toFixed(0)}<span className="text-sm text-slate-muted font-body">/{p.duration_days}d</span></p>
              <ul className="text-sm text-slate-muted mt-3 space-y-1.5">
                <li>• {p.discount_percent}% off every order</li>
                {p.free_delivery && <li>• Free delivery</li>}
                {p.perks_description && <li>• {p.perks_description}</li>}
              </ul>
              <Button
                className="w-full mt-4"
                variant={isCurrent ? "subtle" : "primary"}
                disabled={isCurrent}
                loading={subscribing === p.id}
                onClick={() => subscribe(p.id)}
              >
                {isCurrent ? "Current plan" : "Subscribe"}
              </Button>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
