import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { userApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import RatingStars from "../../components/ui/RatingStars";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import Button from "../../components/ui/Button";

export default function Favorites() {
  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    userApi.listFavorites().then(({ data }) => setFavorites(data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-4xl mx-auto px-4 md:px-6 py-8">
      <h1 className="font-display text-2xl text-ink mb-6">Your favorites</h1>
      {favorites.length === 0 ? (
        <EmptyState icon="❤️" title="No favorites yet" description="Tap the heart on any restaurant to save it here." action={<Link to="/"><Button>Browse restaurants</Button></Link>} />
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {favorites.map((r) => (
            <Link key={r.id} to={`/restaurants/${r.id}`}>
              <Card hover className="flex items-center gap-3">
                <div className="w-14 h-14 rounded-lg bg-paper-dim flex items-center justify-center text-2xl shrink-0">🍽️</div>
                <div className="min-w-0">
                  <p className="font-semibold text-ink truncate">{r.name}</p>
                  <RatingStars value={r.avg_rating} size="text-xs" />
                </div>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
