import { useEffect, useState } from "react";
import { restaurantApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Textarea from "../../components/ui/Textarea";
import Button from "../../components/ui/Button";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Settings() {
  const { activeRestaurant, refresh } = useRestaurant();
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  useEffect(() => {
    if (activeRestaurant) {
      setForm({
        name: activeRestaurant.name,
        description: activeRestaurant.description || "",
        cuisine_types: activeRestaurant.cuisine_types || "",
        logo_url: activeRestaurant.logo_url || "",
        banner_url: activeRestaurant.banner_url || "",
        opening_time: activeRestaurant.opening_time || "09:00",
        closing_time: activeRestaurant.closing_time || "23:00",
        delivery_radius_km: activeRestaurant.delivery_radius_km,
        address_line: activeRestaurant.address_line || "",
        city: activeRestaurant.city || "",
      });
    }
  }, [activeRestaurant]);

  async function save(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await restaurantApi.update(activeRestaurant.id, { ...form, delivery_radius_km: parseFloat(form.delivery_radius_km) });
      await refresh();
      toast.success("Restaurant profile updated.");
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  if (!activeRestaurant || !form) return <EmptyState icon="🏬" title="Select a restaurant to edit its settings" />;

  return (
    <div className="max-w-2xl">
      <h1 className="font-display text-2xl text-ink mb-6">Restaurant settings</h1>
      <Card as="form" onSubmit={save}>
        <div className="space-y-3">
          <Input label="Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <Textarea label="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <Input label="Cuisine types" value={form.cuisine_types} onChange={(e) => setForm({ ...form, cuisine_types: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Logo URL" value={form.logo_url} onChange={(e) => setForm({ ...form, logo_url: e.target.value })} />
            <Input label="Banner URL" value={form.banner_url} onChange={(e) => setForm({ ...form, banner_url: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Opening time" type="time" value={form.opening_time} onChange={(e) => setForm({ ...form, opening_time: e.target.value })} />
            <Input label="Closing time" type="time" value={form.closing_time} onChange={(e) => setForm({ ...form, closing_time: e.target.value })} />
          </div>
          <Input label="Delivery radius (km)" type="number" value={form.delivery_radius_km} onChange={(e) => setForm({ ...form, delivery_radius_km: e.target.value })} />
          <Input label="Address" value={form.address_line} onChange={(e) => setForm({ ...form, address_line: e.target.value })} />
          <Input label="City" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
        </div>
        <Button type="submit" className="mt-5" loading={saving}>Save changes</Button>
      </Card>
    </div>
  );
}
