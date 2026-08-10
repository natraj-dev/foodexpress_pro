import { useEffect, useState } from "react";
import { menuApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Textarea from "../../components/ui/Textarea";
import Select from "../../components/ui/Select";
import Modal from "../../components/ui/Modal";
import Badge from "../../components/ui/Badge";
import DietMark from "../../components/ui/DietMark";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const EMPTY_ITEM = { category_id: "", name: "", description: "", price: "", food_type: "VEG", is_combo: false, spice_level: "", calories: "", image_url: "" };

export default function Menu() {
  const { activeRestaurant } = useRestaurant();
  const [categories, setCategories] = useState([]);
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [catModalOpen, setCatModalOpen] = useState(false);
  const [catName, setCatName] = useState("");
  const [itemModalOpen, setItemModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [itemForm, setItemForm] = useState(EMPTY_ITEM);
  const [saving, setSaving] = useState(false);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    Promise.all([menuApi.listCategories(activeRestaurant.id), menuApi.listFoodItems(activeRestaurant.id)])
      .then(([c, i]) => {
        setCategories(c.data);
        setItems(i.data);
      })
      .finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function saveCategory(e) {
    e.preventDefault();
    setSaving(true);
    try {
      await menuApi.createCategory(activeRestaurant.id, { name: catName, display_order: categories.length });
      toast.success("Category added.");
      setCatModalOpen(false);
      setCatName("");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function deleteCategory(id) {
    if (!window.confirm("Delete this category and all its items?")) return;
    await menuApi.deleteCategory(id);
    toast.success("Category deleted.");
    load();
  }

  function openNewItem(categoryId) {
    setEditingItem(null);
    setItemForm({ ...EMPTY_ITEM, category_id: categoryId });
    setItemModalOpen(true);
  }
  function openEditItem(item) {
    setEditingItem(item);
    setItemForm({ ...item, price: String(item.price), calories: item.calories ? String(item.calories) : "" });
    setItemModalOpen(true);
  }

  async function saveItem(e) {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        ...itemForm,
        category_id: Number(itemForm.category_id),
        price: parseFloat(itemForm.price),
        calories: itemForm.calories ? parseInt(itemForm.calories, 10) : null,
      };
      if (editingItem) {
        await menuApi.updateFoodItem(editingItem.id, payload);
      } else {
        await menuApi.createFoodItem(activeRestaurant.id, payload);
      }
      toast.success("Item saved.");
      setItemModalOpen(false);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function toggleAvailability(id) {
    await menuApi.toggleAvailability(id);
    load();
  }

  async function deleteItem(id) {
    if (!window.confirm("Delete this item?")) return;
    await menuApi.deleteFoodItem(id);
    toast.success("Item deleted.");
    load();
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to manage its menu" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Menu management</h1>
        <Button onClick={() => setCatModalOpen(true)}>+ Add category</Button>
      </div>

      {categories.length === 0 ? (
        <EmptyState icon="📋" title="No categories yet" description="Add a category like Starters or Main Course to begin." />
      ) : (
        <div className="space-y-8">
          {categories.map((cat) => {
            const catItems = items.filter((i) => i.category_id === cat.id);
            return (
              <div key={cat.id}>
                <div className="flex items-center justify-between mb-3">
                  <h2 className="font-display text-lg text-ink">{cat.name}</h2>
                  <div className="flex gap-2">
                    <Button size="sm" variant="subtle" onClick={() => openNewItem(cat.id)}>+ Add item</Button>
                    <Button size="sm" variant="ghost" onClick={() => deleteCategory(cat.id)}>Delete category</Button>
                  </div>
                </div>
                {catItems.length === 0 ? (
                  <p className="text-sm text-slate-faint">No items in this category yet.</p>
                ) : (
                  <div className="grid sm:grid-cols-2 gap-3">
                    {catItems.map((item) => (
                      <Card key={item.id} className="flex items-start justify-between">
                        <div className="min-w-0">
                          <div className="flex items-center gap-1.5">
                            <DietMark type={item.food_type} />
                            <p className="font-semibold text-ink truncate">{item.name}</p>
                          </div>
                          <p className="text-xs text-slate-muted mt-0.5">₹{item.price.toFixed(0)}</p>
                          <div className="flex gap-1.5 mt-1.5">
                            <Badge tone={item.is_available ? "basil" : "neutral"}>{item.is_available ? "Available" : "Unavailable"}</Badge>
                            {item.is_combo && <Badge tone="saffron">Combo</Badge>}
                          </div>
                        </div>
                        <div className="flex flex-col gap-1.5 shrink-0 ml-2">
                          <button onClick={() => openEditItem(item)} className="text-xs font-semibold text-ember">Edit</button>
                          <button onClick={() => toggleAvailability(item.id)} className="text-xs font-semibold text-slate-muted">Toggle</button>
                          <button onClick={() => deleteItem(item.id)} className="text-xs font-semibold text-maroon">Delete</button>
                        </div>
                      </Card>
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      <Modal open={catModalOpen} onClose={() => setCatModalOpen(false)} title="New category" size="sm">
        <form onSubmit={saveCategory} className="space-y-4">
          <Input label="Category name" required value={catName} onChange={(e) => setCatName(e.target.value)} placeholder="Starters" />
          <Button type="submit" className="w-full" loading={saving}>Add category</Button>
        </form>
      </Modal>

      <Modal open={itemModalOpen} onClose={() => setItemModalOpen(false)} title={editingItem ? "Edit item" : "New item"}>
        <form onSubmit={saveItem} className="space-y-3">
          <Select label="Category" required value={itemForm.category_id} onChange={(e) => setItemForm({ ...itemForm, category_id: e.target.value })}>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </Select>
          <Input label="Item name" required value={itemForm.name} onChange={(e) => setItemForm({ ...itemForm, name: e.target.value })} />
          <Textarea label="Description" value={itemForm.description} onChange={(e) => setItemForm({ ...itemForm, description: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Price (₹)" type="number" step="0.01" required value={itemForm.price} onChange={(e) => setItemForm({ ...itemForm, price: e.target.value })} />
            <Select label="Type" value={itemForm.food_type} onChange={(e) => setItemForm({ ...itemForm, food_type: e.target.value })}>
              <option value="VEG">Veg</option>
              <option value="NON_VEG">Non-Veg</option>
              <option value="VEGAN">Vegan</option>
              <option value="EGG">Egg</option>
            </Select>
          </div>
          <Input label="Image URL" value={itemForm.image_url || ""} onChange={(e) => setItemForm({ ...itemForm, image_url: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Spice level" value={itemForm.spice_level || ""} onChange={(e) => setItemForm({ ...itemForm, spice_level: e.target.value })} placeholder="Mild / Medium / Hot" />
            <Input label="Calories" type="number" value={itemForm.calories || ""} onChange={(e) => setItemForm({ ...itemForm, calories: e.target.value })} />
          </div>
          <label className="flex items-center gap-2 text-sm text-ink">
            <input type="checkbox" checked={itemForm.is_combo} onChange={(e) => setItemForm({ ...itemForm, is_combo: e.target.checked })} />
            This is a combo meal
          </label>
          <Button type="submit" className="w-full" loading={saving}>Save item</Button>
        </form>
      </Modal>
    </div>
  );
}
