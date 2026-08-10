import { useEffect, useState } from "react";
import { walletApi, userApi, referralApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Wallet() {
  const [wallet, setWallet] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [loyaltyPoints, setLoyaltyPoints] = useState(0);
  const [referral, setReferral] = useState(null);
  const [loading, setLoading] = useState(true);
  const [rechargeOpen, setRechargeOpen] = useState(false);
  const [amount, setAmount] = useState("");
  const [saving, setSaving] = useState(false);
  const [redeeming, setRedeeming] = useState(false);
  const toast = useToast();

  function load() {
    setLoading(true);
    Promise.all([walletApi.get(), walletApi.transactions(), userApi.getCustomerProfile(), referralApi.my()]).then(([w, t, p, r]) => {
      setWallet(w.data);
      setTransactions(t.data);
      setLoyaltyPoints(p.data.loyalty_points);
      setReferral(r.data);
    }).finally(() => setLoading(false));
  }
  useEffect(load, []);

  function copyReferralLink() {
    const link = `${window.location.origin}/register?ref=${referral.referral_code}`;
    navigator.clipboard.writeText(link);
    toast.success("Referral link copied!");
  }

  async function recharge(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await walletApi.recharge({ amount: parseFloat(amount), method: "CARD" });
      toast.success("Wallet recharged!");
      setRechargeOpen(false);
      setAmount("");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function redeemPoints() {
    setRedeeming(true);
    try {
      await walletApi.redeemPoints(loyaltyPoints);
      toast.success("Points redeemed to your wallet!");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setRedeeming(false);
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-2xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-6">Your wallet</h1>

      <Card className="bg-ink text-flour bg-grain mb-6">
        <p className="text-flour/60 text-xs uppercase tracking-wide font-semibold">Balance</p>
        <p className="font-display text-4xl mt-1">₹{wallet?.balance.toFixed(2)}</p>
        <Button variant="primary" className="mt-4" onClick={() => setRechargeOpen(true)}>+ Add money</Button>
      </Card>

      <Card className="mb-6 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-wide font-semibold text-slate-muted">Reward points</p>
          <p className="font-display text-2xl text-ink mt-0.5">{loyaltyPoints} pts</p>
          <p className="text-xs text-slate-faint mt-0.5">1 point = ₹1 wallet credit</p>
        </div>
        <Button variant="subtle" disabled={loyaltyPoints <= 0} loading={redeeming} onClick={redeemPoints}>Redeem all</Button>
      </Card>

      {referral && (
        <Card className="mb-6">
          <p className="text-xs uppercase tracking-wide font-semibold text-slate-muted">Refer & earn</p>
          <p className="text-sm text-ink mt-1">Share your code -- you and your friend each get a wallet bonus on their first order.</p>
          <div className="flex items-center gap-2 mt-3">
            <span className="font-mono font-bold text-lg text-ember bg-ember-light px-3 py-1.5 rounded-lg">{referral.referral_code}</span>
            <Button size="sm" variant="subtle" onClick={copyReferralLink}>Copy link</Button>
          </div>
          <div className="flex gap-6 mt-3 text-sm">
            <span className="text-slate-muted">Referred: <strong className="text-ink">{referral.total_referred}</strong></span>
            <span className="text-slate-muted">Rewarded: <strong className="text-ink">{referral.total_rewarded}</strong></span>
            <span className="text-slate-muted">Earned: <strong className="text-basil">₹{referral.total_earned.toFixed(2)}</strong></span>
          </div>
        </Card>
      )}

      <h2 className="font-display text-lg text-ink mb-3">Transaction history</h2>
      {transactions.length === 0 ? (
        <EmptyState icon="👛" title="No transactions yet" />
      ) : (
        <div className="space-y-2">
          {transactions.map((t) => (
            <Card key={t.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-ink">{t.description || t.type.replace(/_/g, " ")}</p>
                <p className="text-xs text-slate-faint">{new Date(t.created_at).toLocaleString()}</p>
              </div>
              <span className={`font-display ${t.amount >= 0 ? "text-basil" : "text-maroon"}`}>
                {t.amount >= 0 ? "+" : ""}₹{t.amount.toFixed(2)}
              </span>
            </Card>
          ))}
        </div>
      )}

      <Modal open={rechargeOpen} onClose={() => setRechargeOpen(false)} title="Add money to wallet" size="sm">
        <form onSubmit={recharge} className="space-y-4">
          <Input label="Amount (₹)" type="number" min="1" step="0.01" required value={amount} onChange={(e) => setAmount(e.target.value)} />
          <Button type="submit" className="w-full" loading={saving}>Add money</Button>
        </form>
      </Modal>
    </div>
  );
}
