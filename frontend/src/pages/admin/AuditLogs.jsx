import { useEffect, useState } from "react";
import { auditApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";

const CATEGORY_TONE = { LOGIN: "neutral", ORDER_ACTIVITY: "saffron", PAYMENT: "basil", ADMIN_ACTION: "ember", SECURITY: "maroon" };

export default function AuditLogs() {
  const [logs, setLogs] = useState([]);
  const [category, setCategory] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    auditApi.list({ category: category || undefined, limit: 200 }).then(({ data }) => setLogs(data)).finally(() => setLoading(false));
  }, [category]);

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="font-display text-2xl text-ink">Audit logs</h1>
        <Select value={category} onChange={(e) => setCategory(e.target.value)} className="max-w-[200px]">
          <option value="">All categories</option>
          <option value="LOGIN">Login</option>
          <option value="ORDER_ACTIVITY">Order activity</option>
          <option value="PAYMENT">Payment</option>
          <option value="ADMIN_ACTION">Admin action</option>
          <option value="SECURITY">Security</option>
        </Select>
      </div>

      {loading ? (
        <Spinner />
      ) : logs.length === 0 ? (
        <EmptyState icon="🔐" title="No audit log entries" />
      ) : (
        <div className="space-y-1.5">
          {logs.map((l) => (
            <Card key={l.id} padded={false} className="px-4 py-2.5 flex items-center gap-3">
              <Badge tone={CATEGORY_TONE[l.category] || "neutral"}>{l.category.replace("_", " ")}</Badge>
              <span className="text-sm text-ink font-mono">{l.action}</span>
              {l.details && <span className="text-xs text-slate-muted truncate">{l.details}</span>}
              <span className="text-xs text-slate-faint ml-auto shrink-0">{new Date(l.created_at).toLocaleString()}</span>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
