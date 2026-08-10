import { useEffect, useState } from "react";
import { notificationApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";

export default function Notifications() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  function load() {
    setLoading(true);
    notificationApi.list(false).then(({ data }) => setItems(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function markAllRead() {
    await notificationApi.markAllRead();
    load();
  }

  async function markRead(id) {
    await notificationApi.markRead(id);
    load();
  }

  if (loading) return <Spinner className="h-9 w-9 mt-16" />;

  return (
    <div className="max-w-2xl mx-auto px-4 md:px-6 py-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Notifications</h1>
        {items.some((n) => !n.is_read) && <Button variant="subtle" size="sm" onClick={markAllRead}>Mark all as read</Button>}
      </div>
      {items.length === 0 ? (
        <EmptyState icon="🔔" title="You're all caught up" />
      ) : (
        <div className="space-y-2">
          {items.map((n) => (
            <Card key={n.id} className={!n.is_read ? "border-ember/40 bg-ember-light/30" : ""}>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-sm font-semibold text-ink">{n.title}</p>
                  <p className="text-sm text-slate-muted mt-0.5">{n.body}</p>
                  <p className="text-xs text-slate-faint mt-1.5">{new Date(n.created_at).toLocaleString()}</p>
                </div>
                {!n.is_read && (
                  <button onClick={() => markRead(n.id)} className="text-xs font-semibold text-ember shrink-0">Mark read</button>
                )}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
