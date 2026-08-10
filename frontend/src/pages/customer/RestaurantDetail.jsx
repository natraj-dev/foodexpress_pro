import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { restaurantApi, menuApi, reviewApi, userApi } from "../../api/endpoints";
import { useCart } from "../../context/CartContext";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import Spinner from "../../components/ui/Spinner";
import Badge from "../../components/ui/Badge";
import RatingStars from "../../components/ui/RatingStars";
import DietMark from "../../components/ui/DietMark";
import Button from "../../components/ui/Button";
import Modal from "../../components/ui/Modal";
import EmptyState from "../../components/ui/EmptyState";
import { apiErrorMessage } from "../../api/client";

export default function RestaurantDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const { cart, addItem } = useCart();
  const toast = useToast();

  const [restaurant, setRestaurant] = useState(null);
  const [categories, setCategories] = useState([]);
  const [items, setItems] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dietFilter, setDietFilter] = useState("ALL");
  const [conflictItem, setConflictItem] = useState(null);
  const [addOnModalItem, setAddOnModalItem] = useState(null);
  const [selectedAddOns, setSelectedAddOns] = useState([]);
  const [isFavorite, setIsFavorite] = useState(false);
  const [activeTab, setActiveTab] = useState("menu");

  useEffect(() => {
    setLoading(true);
    Promise.all([restaurantApi.get(id), menuApi.listCategories(id), menuApi.listFoodItems(id), reviewApi.forRestaurant(id)])
      .then(([r, c, i, rv]) => {
        setRestaurant(r.data);
        setCategories(c.data);
        setItems(i.data);
        setReviews(rv.data);
      })
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    if (user?.role === "CUSTOMER") {
      userApi.listFavorites().then(({ data }) => setIsFavorite(data.some((r) => r.id === Number(id)))).catch(() => {});
    }
  }, [id, user]);

  const filteredItems = useMemo(() => {
    if (dietFilter === "ALL") return items;
    return items.filter((i) => (dietFilter === "VEG" ? ["VEG", "VEGAN"].includes(i.food_type) : !["VEG", "VEGAN"].includes(i.food_type)));
  }, [items, dietFilter]);

  const itemsByCategory = useMemo(() => {
    const map = {};
    for (const cat of categories) map[cat.id] = { category: cat, items: [] };
    for (const item of filteredItems) {
      if (map[item.category_id]) map[item.category_id].items.push(item);
    }
    return Object.values(map).filter((g) => g.items.length > 0);
  }, [categories, filteredItems]);

  async function handleAdd(item, addOnIds = [], replaceExisting = false) {
    if (!user) {
      toast.info("Please log in to add items to your cart.");
      return;
    }
    try {
      await addItem({ food_item_id: item.id, quantity: 1, selected_add_on_ids: addOnIds }, replaceExisting);
      toast.success(`${item.name} added to cart.`);
      setAddOnModalItem(null);
      setSelectedAddOns([]);
    } catch (err) {
      if (err.response?.status === 409) {
        setConflictItem(item);
      } else {
        toast.error(apiErrorMessage(err));
      }
    }
  }

  async function toggleFavorite() {
    if (!user) return toast.info("Log in to save favorites.");
    if (isFavorite) {
      await userApi.removeFavorite(id);
      setIsFavorite(false);
    } else {
      await userApi.addFavorite(id);
      setIsFavorite(true);
      toast.success("Added to favorites.");
    }
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;
  if (!restaurant) return <EmptyState icon="🔎" title="Restaurant not found" />;

  return (
    <div>
      <div className="h-52 md:h-64 bg-paper-dim relative">
        {restaurant.banner_url ? (
          <img src={restaurant.banner_url} className="w-full h-full object-cover" alt={restaurant.name} />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-6xl">🍲</div>
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-ink/70 to-transparent" />
        <div className="absolute bottom-4 left-4 right-4 max-w-7xl mx-auto flex items-end justify-between">
          <div className="text-flour">
            <h1 className="font-display text-3xl">{restaurant.name}</h1>
            <p className="text-sm text-flour/80 mt-1">{restaurant.cuisine_types}</p>
          </div>
          <button onClick={toggleFavorite} className="w-10 h-10 rounded-full bg-white flex items-center justify-center text-lg shrink-0" aria-label="Toggle favorite">
            {isFavorite ? "❤️" : "🤍"}
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 md:px-6 py-5 flex flex-wrap items-center gap-3 border-b border-paper-dim">
        <RatingStars value={restaurant.avg_rating} />
        <span className="text-xs text-slate-faint">({restaurant.total_reviews} reviews)</span>
        <Badge tone={restaurant.is_open_now ? "basil" : "maroon"}>{restaurant.is_open_now ? "Open now" : "Closed"}</Badge>
        <span className="text-xs text-slate-muted">🕒 {restaurant.opening_time} – {restaurant.closing_time}</span>
        <span className="text-xs text-slate-muted">📍 {restaurant.city}</span>
        <div className="ml-auto flex gap-2">
          <button onClick={() => setActiveTab("menu")} className={`text-sm font-semibold px-3 py-1.5 rounded-full ${activeTab === "menu" ? "bg-ink text-flour" : "text-slate-muted"}`}>Menu</button>
          <button onClick={() => setActiveTab("reviews")} className={`text-sm font-semibold px-3 py-1.5 rounded-full ${activeTab === "reviews" ? "bg-ink text-flour" : "text-slate-muted"}`}>Reviews</button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 md:px-6 py-6">
        {activeTab === "menu" ? (
          <>
            <div className="flex gap-2 mb-6">
              {["ALL", "VEG", "NON_VEG"].map((f) => (
                <button
                  key={f}
                  onClick={() => setDietFilter(f)}
                  className={`px-3.5 py-1.5 rounded-full text-sm font-semibold flex items-center gap-1.5 ${dietFilter === f ? "bg-ink text-flour" : "bg-paper text-ink hover:bg-paper-dim"}`}
                >
                  {f === "VEG" && <DietMark type="VEG" />}
                  {f === "NON_VEG" && <DietMark type="NON_VEG" />}
                  {f === "ALL" ? "All items" : f === "VEG" ? "Veg" : "Non-Veg"}
                </button>
              ))}
            </div>

            {itemsByCategory.length === 0 ? (
              <EmptyState icon="📋" title="No items match this filter" />
            ) : (
              <div className="space-y-8">
                {itemsByCategory.map(({ category, items: catItems }) => (
                  <div key={category.id}>
                    <h2 className="font-display text-xl text-ink mb-3">{category.name}</h2>
                    <div className="grid sm:grid-cols-2 gap-4">
                      {catItems.map((item) => (
                        <div key={item.id} className="bg-white border border-paper-dim rounded-xl2 p-4 flex gap-3">
                          {item.image_url && <img src={item.image_url} className="w-20 h-20 rounded-lg object-cover shrink-0" alt={item.name} />}
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-1.5">
                              <DietMark type={item.food_type} />
                              <h3 className="font-semibold text-ink truncate">{item.name}</h3>
                            </div>
                            {item.description && <p className="text-xs text-slate-muted line-clamp-2 mt-1">{item.description}</p>}
                            <div className="flex items-center justify-between mt-2.5">
                              <span className="font-display text-ink">₹{item.price.toFixed(0)}</span>
                              {!item.is_available ? (
                                <Badge tone="neutral">Unavailable</Badge>
                              ) : item.add_ons?.length > 0 ? (
                                <Button size="sm" variant="subtle" onClick={() => { setAddOnModalItem(item); setSelectedAddOns([]); }}>
                                  Add +
                                </Button>
                              ) : (
                                <Button size="sm" variant="subtle" onClick={() => handleAdd(item)}>Add +</Button>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        ) : (
          <div className="space-y-4 max-w-2xl">
            {reviews.length === 0 ? (
              <EmptyState icon="⭐" title="No reviews yet" description="Be the first to order and review this restaurant." />
            ) : (
              reviews.map((r) => (
                <div key={r.id} className="bg-white border border-paper-dim rounded-xl2 p-4">
                  <div className="flex items-center justify-between">
                    <RatingStars value={r.restaurant_rating} size="text-xs" />
                    <span className="text-xs text-slate-faint">{new Date(r.created_at).toLocaleDateString()}</span>
                  </div>
                  {r.comment && <p className="text-sm text-ink mt-2">{r.comment}</p>}
                  {r.owner_response && (
                    <div className="mt-3 bg-paper rounded-lg p-3 text-xs text-slate-muted">
                      <span className="font-semibold text-ink">Restaurant response: </span>
                      {r.owner_response}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        )}
      </div>

      <Modal open={!!addOnModalItem} onClose={() => setAddOnModalItem(null)} title={addOnModalItem?.name} size="sm">
        {addOnModalItem && (
          <div>
            <p className="text-sm text-slate-muted mb-3">Customize with add-ons:</p>
            <div className="space-y-2 mb-5">
              {addOnModalItem.add_ons.map((a) => (
                <label key={a.id} className="flex items-center justify-between border border-paper-dim rounded-lg px-3 py-2 cursor-pointer">
                  <span className="flex items-center gap-2 text-sm text-ink">
                    <input
                      type="checkbox"
                      checked={selectedAddOns.includes(a.id)}
                      onChange={(e) =>
                        setSelectedAddOns((prev) => (e.target.checked ? [...prev, a.id] : prev.filter((id2) => id2 !== a.id)))
                      }
                    />
                    {a.name}
                  </span>
                  <span className="text-sm text-slate-muted">+₹{a.price.toFixed(0)}</span>
                </label>
              ))}
            </div>
            <Button className="w-full" onClick={() => handleAdd(addOnModalItem, selectedAddOns)}>Add to cart</Button>
          </div>
        )}
      </Modal>

      <Modal open={!!conflictItem} onClose={() => setConflictItem(null)} title="Start a new cart?" size="sm">
        <p className="text-sm text-slate-muted mb-5">
          Your cart has items from <strong>{cart.restaurant_name}</strong>. Adding from a different restaurant will clear it.
        </p>
        <div className="flex gap-3">
          <Button variant="subtle" className="flex-1" onClick={() => setConflictItem(null)}>Cancel</Button>
          <Button variant="danger" className="flex-1" onClick={() => handleAdd(conflictItem, [], true)}>Clear & add</Button>
        </div>
      </Modal>
    </div>
  );
}
