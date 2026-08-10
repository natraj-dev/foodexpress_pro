import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { aiApi } from "../../api/endpoints";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import Card from "../../components/ui/Card";
import RatingStars from "../../components/ui/RatingStars";

export default function SearchResults() {
  const [params] = useSearchParams();
  const q = params.get("q") || "";
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!q) return;
    setLoading(true);
    aiApi
      .smartSearch(q)
      .then(({ data }) => setResults(data))
      .finally(() => setLoading(false));
  }, [q]);

  return (
    <div className="max-w-5xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-1">Results for "{q}"</h1>
      {results?.ai_summary && <p className="text-sm text-slate-muted mb-6">{results.ai_summary}</p>}

      {loading ? (
        <Spinner />
      ) : !results || (results.restaurants.length === 0 && results.food_items.length === 0) ? (
        <EmptyState icon="🔎" title="No matches found" description="Try a different search term." />
      ) : (
        <div className="space-y-8 mt-6">
          {results.restaurants.length > 0 && (
            <div>
              <h2 className="font-display text-lg text-ink mb-3">Restaurants</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                {results.restaurants.map((r) => (
                  <Link key={r.id} to={`/restaurants/${r.id}`}>
                    <Card hover>
                      <h3 className="font-semibold text-ink">{r.name}</h3>
                      <p className="text-xs text-slate-muted">{r.cuisine_types}</p>
                      <RatingStars value={r.avg_rating} size="text-xs" />
                    </Card>
                  </Link>
                ))}
              </div>
            </div>
          )}
          {results.food_items.length > 0 && (
            <div>
              <h2 className="font-display text-lg text-ink mb-3">Dishes</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                {results.food_items.map((f) => (
                  <Link key={f.id} to={`/restaurants/${f.restaurant_id}`}>
                    <Card hover className="flex items-center justify-between">
                      <span className="font-semibold text-ink">{f.name}</span>
                      <span className="text-sm text-slate-muted">₹{f.price}</span>
                    </Card>
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
