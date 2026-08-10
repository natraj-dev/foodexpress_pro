import { useEffect, useState } from "react";
import { settingsApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Settings() {
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    settingsApi.get().then(({ data }) => setForm(data));
  }
  useEffect(load, []);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  async function save(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await settingsApi.update(form);
      toast.success("Platform settings updated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (!form) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-2xl">
      <h1 className="font-display text-2xl text-ink mb-6">Platform settings</h1>
      <form onSubmit={save} className="space-y-6">
        <Card>
          <h2 className="font-semibold text-ink mb-3">Platform configuration</h2>
          <div className="space-y-3">
            <Input label="Platform name" value={form.platform_name} onChange={(e) => update("platform_name", e.target.value)} />
            <Input label="Support email" type="email" value={form.support_email} onChange={(e) => update("support_email", e.target.value)} />
            <Input label="Support phone" value={form.support_phone || ""} onChange={(e) => update("support_phone", e.target.value)} />
            <label className="flex items-center gap-2 text-sm text-ink">
              <input type="checkbox" checked={form.maintenance_mode} onChange={(e) => update("maintenance_mode", e.target.checked)} />
              Maintenance mode
            </label>
          </div>
        </Card>

        <Card>
          <h2 className="font-semibold text-ink mb-3">Tax & delivery charges</h2>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Tax (%)" type="number" step="0.1" value={form.tax_percent} onChange={(e) => update("tax_percent", parseFloat(e.target.value))} />
            <Input label="Free delivery above (₹)" type="number" value={form.free_delivery_above || ""} onChange={(e) => update("free_delivery_above", e.target.value ? parseFloat(e.target.value) : null)} />
            <Input label="Base delivery fee (₹)" type="number" step="0.1" value={form.delivery_base_fee} onChange={(e) => update("delivery_base_fee", parseFloat(e.target.value))} />
            <Input label="Per-km delivery fee (₹)" type="number" step="0.1" value={form.delivery_per_km_fee} onChange={(e) => update("delivery_per_km_fee", parseFloat(e.target.value))} />
          </div>
        </Card>

        <Card>
          <h2 className="font-semibold text-ink mb-3">Payment gateway</h2>
          <div className="space-y-3">
            <Input label="Provider" value={form.payment_gateway_provider} onChange={(e) => update("payment_gateway_provider", e.target.value)} />
            <label className="flex items-center gap-2 text-sm text-ink">
              <input type="checkbox" checked={form.cod_enabled} onChange={(e) => update("cod_enabled", e.target.checked)} />
              Cash on Delivery enabled
            </label>
          </div>
        </Card>

        <Card>
          <h2 className="font-semibold text-ink mb-3">Notifications</h2>
          <div className="space-y-2">
            <label className="flex items-center gap-2 text-sm text-ink">
              <input type="checkbox" checked={form.email_notifications_enabled} onChange={(e) => update("email_notifications_enabled", e.target.checked)} />
              Email notifications
            </label>
            <label className="flex items-center gap-2 text-sm text-ink">
              <input type="checkbox" checked={form.sms_notifications_enabled} onChange={(e) => update("sms_notifications_enabled", e.target.checked)} />
              SMS notifications
            </label>
            <label className="flex items-center gap-2 text-sm text-ink">
              <input type="checkbox" checked={form.push_notifications_enabled} onChange={(e) => update("push_notifications_enabled", e.target.checked)} />
              Push notifications
            </label>
          </div>
        </Card>

        <Card>
          <h2 className="font-semibold text-ink mb-3">Rewards program</h2>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Referral bonus (₹)" type="number" step="0.1" value={form.referral_bonus_amount} onChange={(e) => update("referral_bonus_amount", parseFloat(e.target.value))} />
            <Input label="Cashback (%)" type="number" step="0.1" value={form.cashback_percent} onChange={(e) => update("cashback_percent", parseFloat(e.target.value))} />
          </div>
        </Card>

        <Button type="submit" size="lg" loading={saving}>Save platform settings</Button>
      </form>
    </div>
  );
}
