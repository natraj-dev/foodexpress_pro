import { useEffect, useState } from "react";
import { deliveryApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Button from "../../components/ui/Button";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Profile() {
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    deliveryApi.myProfile().then(({ data }) => setForm(data));
  }
  useEffect(load, []);

  async function save(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await deliveryApi.updateProfile({
        vehicle_type: form.vehicle_type,
        vehicle_number: form.vehicle_number,
        license_number: form.license_number,
      });
      toast.success("Profile updated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (!form) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-lg">
      <h1 className="font-display text-2xl text-ink mb-1">Profile & vehicle</h1>
      <div className="mb-6">
        <Badge tone={form.is_verified ? "basil" : "saffron"}>{form.is_verified ? "Verified" : "Pending verification"}</Badge>
      </div>
      <Card as="form" onSubmit={save}>
        <div className="space-y-3">
          <Input label="Name" value={form.user.full_name} disabled className="opacity-60" />
          <Input label="Email" value={form.user.email} disabled className="opacity-60" />
          <Select label="Vehicle type" value={form.vehicle_type || ""} onChange={(e) => setForm({ ...form, vehicle_type: e.target.value })}>
            <option value="">Select</option>
            <option value="BIKE">Bike</option>
            <option value="SCOOTER">Scooter</option>
            <option value="BICYCLE">Bicycle</option>
            <option value="CAR">Car</option>
          </Select>
          <Input label="Vehicle number" value={form.vehicle_number || ""} onChange={(e) => setForm({ ...form, vehicle_number: e.target.value })} />
          <Input label="License number" value={form.license_number || ""} onChange={(e) => setForm({ ...form, license_number: e.target.value })} />
        </div>
        <div className="flex gap-6 mt-4 text-sm">
          <div><span className="text-slate-muted">Rating: </span><strong className="text-ink">{form.rating_avg.toFixed(1)} ★</strong></div>
          <div><span className="text-slate-muted">Total deliveries: </span><strong className="text-ink">{form.total_deliveries}</strong></div>
        </div>
        <Button type="submit" className="mt-5" loading={saving}>Save changes</Button>
      </Card>
    </div>
  );
}
