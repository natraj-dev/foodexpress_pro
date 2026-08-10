import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { restaurantApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Textarea from "../../components/ui/Textarea";
import Button from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const EMPTY = {
  name: "",
  description: "",
  cuisine_types: "",
  gst_number: "",
  license_number: "",
  address_line: "",
  city: "",
  latitude: "",
  longitude: "",
  opening_time: "09:00",
  closing_time: "23:00",
  delivery_radius_km: 5,
};

export default function Onboarding() {
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const { refresh } = useRestaurant();
  const toast = useToast();
  const navigate = useNavigate();

  async function submit(e) {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = { ...form, latitude: parseFloat(form.latitude) || 0, longitude: parseFloat(form.longitude) || 0, delivery_radius_km: parseFloat(form.delivery_radius_km) || 5 };
      await restaurantApi.register(payload);
      await refresh();
      toast.success("Restaurant submitted for verification! An admin will review your GST/license details shortly.");
      navigate("/restaurant/dashboard");
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="max-w-2xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-1">Register your restaurant</h1>
      <p className="text-sm text-slate-muted mb-6">Tell us about your kitchen. An admin will verify your GST & license before you go live.</p>
      <Card as="form" onSubmit={submit}>
        <div className="space-y-3">
          <Input label="Restaurant name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <Textarea label="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <Input label="Cuisine types (comma separated)" value={form.cuisine_types} onChange={(e) => setForm({ ...form, cuisine_types: e.target.value })} placeholder="North Indian, Chinese" />
          <div className="grid grid-cols-2 gap-3">
            <Input label="GST number" value={form.gst_number} onChange={(e) => setForm({ ...form, gst_number: e.target.value })} />
            <Input label="License number" value={form.license_number} onChange={(e) => setForm({ ...form, license_number: e.target.value })} />
          </div>
          <Input label="Address" required value={form.address_line} onChange={(e) => setForm({ ...form, address_line: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="City" required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
            <Input label="Delivery radius (km)" type="number" value={form.delivery_radius_km} onChange={(e) => setForm({ ...form, delivery_radius_km: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Latitude" required type="number" step="any" value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} />
            <Input label="Longitude" required type="number" step="any" value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Opening time" type="time" value={form.opening_time} onChange={(e) => setForm({ ...form, opening_time: e.target.value })} />
            <Input label="Closing time" type="time" value={form.closing_time} onChange={(e) => setForm({ ...form, closing_time: e.target.value })} />
          </div>
        </div>
        <Button type="submit" className="w-full mt-5" size="lg" loading={saving}>Submit for verification</Button>
      </Card>
    </div>
  );
}
