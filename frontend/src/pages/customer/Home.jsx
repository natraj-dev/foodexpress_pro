import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { restaurantApi, aiApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import RatingStars from "../../components/ui/RatingStars";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import Button from "../../components/ui/Button";
import { useAuth } from "../../context/AuthContext";

const CUISINES = ["North Indian", "South Indian", "Chinese", "Italian", "Mexican", "Continental", "Desserts", "Beverages"];

export default function Home() {
  const { user } = useAuth();
  const [restaurants, setRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [cuisine, setCuisine] = useState("");
  const [recs, setRecs] = useState(null);

  useEffect(() => {
    setLoading(true);
    restaurantApi
      .list(cuisine ? { cuisine } : {})
      .then(({ data }) => setRestaurants(data))
      .finally(() => setLoading(false));
  }, [cuisine]);

  useEffect(() => {
    if (user?.role === "CUSTOMER") {
      aiApi.recommendations().then(({ data }) => setRecs(data)).catch(() => {});
    }
  }, [user]);

  return (
    <div>
      <section className="bg-ink bg-grain text-flour">
        <div className="max-w-7xl mx-auto px-4 md:px-6 py-14 md:py-20">
          <p className="font-display text-4xl md:text-5xl leading-tight max-w-2xl">
            Hungry? Your favorite kitchens are <span className="italic text-ember">firing up</span> right now.
          </p>
          <p className="text-flour/60 mt-4 max-w-lg">
            Browse restaurants near you, track your order live from ticket to table, and pay however you like.
          </p>
        </div>
      </section>

      <div className="max-w-7xl mx-auto px-4 md:px-6 -mt-8">
        <Card className="flex flex-wrap gap-2 !p-3">
          <button
            onClick={() => setCuisine("")}
            className={`px-3.5 py-1.5 rounded-full text-sm font-semibold ${cuisine === "" ? "bg-ink text-flour" : "bg-paper text-ink hover:bg-paper-dim"}`}
          >
            All cuisines
          </button>
          {CUISINES.map((c) => (
            <button
              key={c}
              onClick={() => setCuisine(c)}
              className={`px-3.5 py-1.5 rounded-full text-sm font-semibold ${cuisine === c ? "bg-ink text-flour" : "bg-paper text-ink hover:bg-paper-dim"}`}
            >
              {c}
            </button>
          ))}
        </Card>
      </div>

      {recs?.ai_note && (
        <div className="max-w-7xl mx-auto px-4 md:px-6 mt-6">
          <div className="ticket notch-flour p-4 flex items-start gap-3">
            <span className="text-xl">🤖</span>
            <div>
              <p className="text-xs font-bold uppercase tracking-wide text-ember mb-0.5">Picked for you</p>
              <p className="text-sm text-ink">{recs.ai_note}</p>
            </div>
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-4 md:px-6 py-8">
        <h2 className="font-display text-2xl text-ink mb-4">Restaurants near you</h2>
        {loading ? (
          <Spinner />
        ) : restaurants.length === 0 ? (
          <EmptyState icon="🍽️" title="No restaurants found" description="Try a different cuisine filter, or check back soon." />
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {restaurants.map((r) => (
              <Link key={r.id} to={`/restaurants/${r.id}`}>
                <Card hover padded={false} className="overflow-hidden h-full">
                  <div className="h-36 bg-paper-dim relative">
                    {r.banner_url ? (
                      <img src={r.banner_url} alt={r.name} className="w-full h-full object-cover" />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-4xl">🍲</div>
                    )}
                    {r.is_featured && <Badge tone="saffron" className="absolute top-2 left-2">Featured</Badge>}
                    {!r.is_open_now && (
                      <div className="absolute inset-0 bg-ink/60 flex items-center justify-center">
                        <Badge tone="maroon">Closed now</Badge>
                      </div>
                    )}
                  </div>
                  <div className="p-4">
                    <h3 className="font-display text-lg text-ink truncate">{r.name}</h3>
                    <p className="text-xs text-slate-muted truncate mt-0.5">{r.cuisine_types || "Multi-cuisine"}</p>
                    <div className="flex items-center justify-between mt-2.5">
                      <RatingStars value={r.avg_rating} size="text-xs" />
                      <span className="text-xs text-slate-faint">{r.total_reviews} reviews</span>
                    </div>
                  </div>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </div>

      {!user && (
        <div className="max-w-7xl mx-auto px-4 md:px-6 pb-14">
          <Card className="bg-ink text-flour bg-grain !p-8 flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <h3 className="font-display text-2xl">Own a restaurant or ride for a living?</h3>
              <p className="text-flour/60 text-sm mt-1">Join FoodExpress Pro as a partner and start earning.</p>
            </div>
            <div className="flex gap-3">
              <Link to="/register?role=RESTAURANT_OWNER"><Button variant="primary">Register restaurant</Button></Link>
              <Link to="/register?role=DELIVERY_PARTNER"><Button variant="dark">Become a rider</Button></Link>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
