import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { dashboardApi, restaurantApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";

const STATUS_TONE = { PENDING_VERIFICATION: "saffron", APPROVED: "basil", REJECTED: "maroon", SUSPENDED: "maroon" };

export default function Dashboard() {
  const { activeRestaurant, loading: restaurantsLoading, restaurants } = useRestaurant();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  useEffect(() => {
    if (!activeRestaurant) return;
    setLoading(true);
    dashboardApi.restaurant(activeRestaurant.id).then(({ data }) => setStats(data)).finally(() => setLoading(false));
  }, [activeRestaurant]);

  async function toggleOpen() {
    await restaurantApi.toggleOpen(activeRestaurant.id);
    toast.success("Status updated.");
    window.location.reload();
  }

  if (restaurantsLoading) return <Spinner className="h-9 w-9 mt-16" />;

  if (restaurants.length === 0) {
    return (
      <EmptyState
        icon="🏬"
        title="No restaurant yet"
        description="Register your restaurant to start receiving orders."
        action={<Link to="/restaurant/onboarding"><Button>Register restaurant</Button></Link>}
      />
    );
  }

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3 mb-6">
        <div>
          <h1 className="font-display text-2xl text-ink">{activeRestaurant?.name}</h1>
          <div className="flex items-center gap-2 mt-1.5">
            <Badge tone={STATUS_TONE[activeRestaurant?.status] || "neutral"}>{activeRestaurant?.status?.replace(/_/g, " ")}</Badge>
            {activeRestaurant?.status === "APPROVED" && (
              <Badge tone={activeRestaurant?.is_open_now ? "basil" : "maroon"}>{activeRestaurant?.is_open_now ? "Open" : "Closed"}</Badge>
            )}
          </div>
        </div>
        {activeRestaurant?.status === "APPROVED" && (
          <Button variant={activeRestaurant?.is_open_now ? "danger" : "success"} onClick={toggleOpen}>
            {activeRestaurant?.is_open_now ? "Close restaurant" : "Open restaurant"}
          </Button>
        )}
      </div>

      {activeRestaurant?.status === "PENDING_VERIFICATION" && (
        <Card className="bg-saffron-light border-saffron/30 mb-6">
          <p className="text-sm text-ink">⏳ Your restaurant is pending admin verification. You'll be able to receive orders once approved.</p>
        </Card>
      )}
      {activeRestaurant?.status === "REJECTED" && (
        <Card className="bg-maroon-light border-maroon/30 mb-6">
          <p className="text-sm text-ink">Your registration was rejected: {activeRestaurant?.rejection_reason || "No reason given."}</p>
        </Card>
      )}

      {loading ? (
        <Spinner />
      ) : (
        stats && (
          <>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
              <StatCard label="Today's orders" value={stats.todays_orders} icon="🧾" />
              <StatCard label="Today's revenue" value={`₹${stats.todays_revenue.toFixed(0)}`} tone="ember" icon="💰" />
              <StatCard label="Avg rating" value={activeRestaurant?.avg_rating.toFixed(1)} tone="saffron" icon="⭐" />
              <StatCard label="Total reviews" value={activeRestaurant?.total_reviews} tone="basil" icon="💬" />
            </div>

            <div className="grid lg:grid-cols-2 gap-6">
              <Card>
                <h2 className="font-display text-lg text-ink mb-4">Popular items</h2>
                {stats.popular_items.length === 0 ? (
                  <p className="text-sm text-slate-faint">No orders yet.</p>
                ) : (
                  <div className="space-y-2">
                    {stats.popular_items.map((i) => (
                      <div key={i.id} className="flex justify-between text-sm">
                        <span className="text-ink">{i.name}</span>
                        <span className="text-slate-muted">{i.total_orders} orders</span>
                      </div>
                    ))}
                  </div>
                )}
              </Card>
              <Card>
                <h2 className="font-display text-lg text-ink mb-4">Recent reviews</h2>
                {stats.recent_reviews.length === 0 ? (
                  <p className="text-sm text-slate-faint">No reviews yet.</p>
                ) : (
                  <div className="space-y-3">
                    {stats.recent_reviews.map((r) => (
                      <div key={r.id} className="text-sm border-b border-paper-dim pb-2 last:border-0">
                        <span className="text-saffron">{"★".repeat(Math.round(r.restaurant_rating))}</span>
                        <p className="text-slate-muted mt-0.5">{r.comment || "No comment"}</p>
                      </div>
                    ))}
                  </div>
                )}
              </Card>
            </div>

            <Card className="mt-6">
              <h2 className="font-display text-lg text-ink mb-4">Sales, last 7 days</h2>
              <div className="flex items-end gap-2 h-32">
                {stats.sales_last_7_days.map((d) => {
                  const max = Math.max(...stats.sales_last_7_days.map((x) => x.revenue), 1);
                  return (
                    <div key={d.date} className="flex-1 flex flex-col items-center gap-1.5">
                      <div className="w-full bg-ember/80 rounded-t-md" style={{ height: `${(d.revenue / max) * 100}%`, minHeight: 2 }} />
                      <span className="text-[10px] text-slate-faint">{d.date.slice(5)}</span>
                    </div>
                  );
                })}
              </div>
            </Card>
          </>
        )
      )}
    </div>
  );
}
