import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import AuthLayout from "../../components/layout/AuthLayout";
import Input from "../../components/ui/Input";
import Button from "../../components/ui/Button";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const ROLE_HOME = {
  CUSTOMER: "/",
  RESTAURANT_OWNER: "/restaurant/dashboard",
  DELIVERY_PARTNER: "/delivery/dashboard",
  ADMIN: "/admin/dashboard",
};

export default function Login() {
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function onSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const user = await login(form.email, form.password);
      const target = location.state?.from?.pathname || ROLE_HOME[user.role] || "/";
      navigate(target, { replace: true });
      toast.success(`Welcome back, ${user.full_name.split(" ")[0]}!`);
    } catch (err) {
      setError(apiErrorMessage(err, "Incorrect email or password."));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout title="Welcome back" subtitle="Log in to order, manage, or deliver.">
      <form onSubmit={onSubmit} className="space-y-4">
        <Input
          label="Email address"
          type="email"
          required
          value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })}
          placeholder="you@example.com"
        />
        <Input
          label="Password"
          type="password"
          required
          value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })}
          placeholder="••••••••"
        />
        {error && <p className="text-sm text-maroon bg-maroon-light rounded-lg px-3 py-2">{error}</p>}
        <div className="flex justify-end">
          <Link to="/forgot-password" className="text-xs font-semibold text-ember">Forgot password?</Link>
        </div>
        <Button type="submit" loading={loading} className="w-full" size="lg">Log in</Button>
      </form>
      <p className="text-sm text-slate-muted mt-6 text-center">
        New to FoodExpress Pro? <Link to="/register" className="text-ember font-semibold">Create an account</Link>
      </p>
      <div className="mt-6 pt-5 border-t border-paper-dim text-xs text-slate-faint text-center">
        Demo admin: admin@foodexpresspro.com / Admin@12345
      </div>
    </AuthLayout>
  );
}
