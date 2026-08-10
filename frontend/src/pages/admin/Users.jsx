import { useEffect, useState } from "react";
import { adminApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Badge from "../../components/ui/Badge";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import EmptyState from "../../components/ui/EmptyState";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Users() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [role, setRole] = useState("");
  const [search, setSearch] = useState("");
  const toast = useToast();

  function load() {
    setLoading(true);
    adminApi.listUsers({ role: role || undefined, search: search || undefined }).then(({ data }) => setUsers(data)).finally(() => setLoading(false));
  }

  useEffect(load, [role]);

  async function toggleActive(id) {
    try {
      await adminApi.toggleActive(id);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  return (
    <div>
      <h1 className="font-display text-2xl text-ink mb-6">User management</h1>
      <div className="flex flex-wrap gap-3 mb-6">
        <Input placeholder="Search name or email..." value={search} onChange={(e) => setSearch(e.target.value)} onKeyDown={(e) => e.key === "Enter" && load()} className="max-w-xs" />
        <Select value={role} onChange={(e) => setRole(e.target.value)} className="max-w-[200px]">
          <option value="">All roles</option>
          <option value="CUSTOMER">Customer</option>
          <option value="RESTAURANT_OWNER">Restaurant Owner</option>
          <option value="DELIVERY_PARTNER">Delivery Partner</option>
          <option value="ADMIN">Admin</option>
        </Select>
      </div>

      {loading ? (
        <Spinner />
      ) : users.length === 0 ? (
        <EmptyState icon="👥" title="No users found" />
      ) : (
        <div className="space-y-2">
          {users.map((u) => (
            <Card key={u.id} className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-ink">{u.full_name}</p>
                <p className="text-xs text-slate-muted">{u.email}</p>
              </div>
              <div className="flex items-center gap-3">
                <Badge tone="neutral">{u.role.replace("_", " ")}</Badge>
                <Badge tone={u.is_active ? "basil" : "maroon"}>{u.is_active ? "Active" : "Deactivated"}</Badge>
                <button onClick={() => toggleActive(u.id)} className="text-xs font-semibold text-ember">
                  {u.is_active ? "Deactivate" : "Reactivate"}
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
