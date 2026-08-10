import { useEffect, useState } from "react";
import { reportApi } from "../../api/endpoints";
import { useRestaurant } from "../../context/RestaurantContext";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

function defaultDate(daysAgo = 0) {
  const d = new Date();
  d.setDate(d.getDate() - daysAgo);
  return d.toISOString().slice(0, 10);
}

export default function Reports() {
  const { activeRestaurant } = useRestaurant();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [form, setForm] = useState({ report_type: "SALES", report_format: "PDF", period_start: defaultDate(30), period_end: defaultDate(0) });
  const toast = useToast();

  function load() {
    reportApi.list().then(({ data }) => setReports(data)).finally(() => setLoading(false));
  }
  useEffect(load, []);

  async function generate(e) {
    e.preventDefault();
    setGenerating(true);
    try {
      await reportApi.generate({ ...form, restaurant_id: activeRestaurant?.id });
      toast.success("Report generated.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">Reports & analytics</h1>
      <Card as="form" onSubmit={generate} className="mb-6">
        <h2 className="font-semibold text-ink mb-3">Generate a new report</h2>
        <div className="grid sm:grid-cols-4 gap-3">
          <Select label="Type" value={form.report_type} onChange={(e) => setForm({ ...form, report_type: e.target.value })}>
            <option value="SALES">Sales</option>
            <option value="RESTAURANT">Restaurant</option>
            <option value="CUSTOMER">Customer</option>
            <option value="INVENTORY">Inventory</option>
          </Select>
          <Select label="Format" value={form.report_format} onChange={(e) => setForm({ ...form, report_format: e.target.value })}>
            <option value="PDF">PDF</option>
            <option value="EXCEL">Excel</option>
            <option value="CSV">CSV</option>
          </Select>
          <Input label="From" type="date" value={form.period_start} onChange={(e) => setForm({ ...form, period_start: e.target.value })} />
          <Input label="To" type="date" value={form.period_end} onChange={(e) => setForm({ ...form, period_end: e.target.value })} />
        </div>
        <Button type="submit" className="mt-4" loading={generating}>Generate report</Button>
      </Card>

      <h2 className="font-display text-lg text-ink mb-3">Past reports</h2>
      {loading ? (
        <Spinner />
      ) : reports.length === 0 ? (
        <EmptyState icon="📄" title="No reports generated yet" />
      ) : (
        <div className="space-y-2">
          {reports.map((r) => (
            <Card key={r.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-ink">{r.report_type} · {r.report_format}</p>
                <p className="text-xs text-slate-faint">{r.period_start} to {r.period_end}</p>
              </div>
              <Button size="sm" variant="subtle" onClick={() => reportApi.download(r.id)}>Download</Button>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
