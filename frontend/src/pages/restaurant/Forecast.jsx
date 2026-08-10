import { useEffect, useState } from "react";
import { demandApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Forecast() {
  const { activeRestaurant } = useRestaurant();
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const toast = useToast();

  function load() {
    if (!activeRestaurant) return;
    setLoading(true);
    demandApi.list(activeRestaurant.id).then(({ data }) => setPredictions(data)).finally(() => setLoading(false));
  }
  useEffect(load, [activeRestaurant]);

  async function generateNow() {
    setGenerating(true);
    try {
      await demandApi.generate(activeRestaurant.id);
      toast.success("Forecast generated for tomorrow.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setGenerating(false);
    }
  }

  if (!activeRestaurant) return <EmptyState icon="🏬" title="Select a restaurant to view forecasts" />;
  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="font-display text-2xl text-ink">AI demand forecast</h1>
          <p className="text-sm text-slate-muted mt-1">Based on your past orders on the same weekday. Regenerated automatically every night.</p>
        </div>
        <Button loading={generating} onClick={generateNow}>Generate for tomorrow</Button>
      </div>

      {predictions.length === 0 ? (
        <EmptyState icon="📈" title="No forecasts yet" description="Generate one, or check back after a night's automatic run." />
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {predictions.map((p) => (
            <Card key={p.id}>
              <div className="flex items-center justify-between mb-2">
                <p className="font-semibold text-ink">{new Date(p.prediction_date).toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" })}</p>
                <Badge tone={p.confidence > 0.6 ? "basil" : "saffron"}>{Math.round(p.confidence * 100)}% confidence</Badge>
              </div>
              <p className="font-display text-2xl text-ember">{p.predicted_orders} orders</p>
              {p.predicted_peak_hour !== null && <p className="text-xs text-slate-muted mt-1">Peak hour: {p.predicted_peak_hour}:00</p>}
              {p.top_predicted_items.length > 0 && (
                <p className="text-xs text-slate-muted mt-1">Likely popular: {p.top_predicted_items.map((i) => i.name).join(", ")}</p>
              )}
              {p.ai_narrative && (
                <div className="mt-3 bg-saffron-light rounded-lg p-3 text-xs text-ink flex gap-2">
                  <span>🤖</span><span>{p.ai_narrative}</span>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
