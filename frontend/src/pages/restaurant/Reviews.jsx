import { useEffect, useState } from "react";
import { reviewApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Textarea from "../../components/ui/Textarea";
import RatingStars from "../../components/ui/RatingStars";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Reviews() {
  const { activeRestaurant } = useRestaurant();
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [responding, setResponding] = useState({});
  const [saving, setSaving] = useState(null);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    reviewApi.forRestaurant(activeRestaurant.id).then(({ data }) => setReviews(data)).finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function submitResponse(id) {
    setSaving(id);
    try {
      await reviewApi.respond(id, responding[id] || "");
      toast.success("Response posted.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(null);
    }
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to view reviews" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-2xl">
      <h1 className="font-display text-2xl text-ink mb-6">Customer reviews</h1>
      {reviews.length === 0 ? (
        <EmptyState icon="⭐" title="No reviews yet" />
      ) : (
        <div className="space-y-4">
          {reviews.map((r) => (
            <Card key={r.id}>
              <div className="flex items-center justify-between">
                <RatingStars value={r.restaurant_rating} />
                <span className="text-xs text-slate-faint">{new Date(r.created_at).toLocaleDateString()}</span>
              </div>
              {r.comment && <p className="text-sm text-ink mt-2">{r.comment}</p>}
              {r.owner_response ? (
                <div className="mt-3 bg-paper rounded-lg p-3 text-sm text-slate-muted">
                  <span className="font-semibold text-ink">Your response: </span>{r.owner_response}
                </div>
              ) : (
                <div className="mt-3 space-y-2">
                  <Textarea placeholder="Write a response..." value={responding[r.id] || ""} onChange={(e) => setResponding({ ...responding, [r.id]: e.target.value })} />
                  <Button size="sm" loading={saving === r.id} onClick={() => submitResponse(r.id)}>Post response</Button>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
