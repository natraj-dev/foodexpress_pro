import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import AuthLayout from "../../components/layout/AuthLayout";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Button from "../../components/ui/Button";
import { useAuth } from "../../context/AuthContext";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const ROLE_HOME = {
  CUSTOMER: "/",
  RESTAURANT_OWNER: "/restaurant/onboarding",
  DELIVERY_PARTNER: "/delivery/dashboard",
};

export default function Register() {
  const { register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    role: params.get("role") || "CUSTOMER",
    vehicle_type: "",
    vehicle_number: "",
    referral_code: params.get("ref") || "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  async function onSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const payload = { ...form };
      if (payload.role !== "DELIVERY_PARTNER") {
        delete payload.vehicle_type;
        delete payload.vehicle_number;
      }
      if (!payload.phone) delete payload.phone;
      if (!payload.referral_code) delete payload.referral_code;
      else payload.referral_code = payload.referral_code.trim().toUpperCase();
      const user = await register(payload);
      toast.success("Account created! Check the server console for your verification link (dev mode).");
      navigate(ROLE_HOME[user.role] || "/", { replace: true });
    } catch (err) {
      setError(apiErrorMessage(err, "Could not create your account."));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout title="Create your account" subtitle="Order food, run a kitchen, or deliver — pick your role.">
      <form onSubmit={onSubmit} className="space-y-4">
        <Select label="I am a..." value={form.role} onChange={(e) => update("role", e.target.value)}>
          <option value="CUSTOMER">Customer — I want to order food</option>
          <option value="RESTAURANT_OWNER">Restaurant Owner — I want to sell food</option>
          <option value="DELIVERY_PARTNER">Delivery Partner — I want to deliver</option>
        </Select>
        <Input label="Full name" required value={form.full_name} onChange={(e) => update("full_name", e.target.value)} placeholder="Jordan Rivera" />
        <Input label="Email address" type="email" required value={form.email} onChange={(e) => update("email", e.target.value)} placeholder="you@example.com" />
        <Input label="Phone (optional)" value={form.phone} onChange={(e) => update("phone", e.target.value)} placeholder="+91 98765 43210" />
        <Input
          label="Password"
          type="password"
          required
          minLength={8}
          value={form.password}
          onChange={(e) => update("password", e.target.value)}
          hint="At least 8 characters."
        />
        {form.role === "DELIVERY_PARTNER" && (
          <div className="grid grid-cols-2 gap-3">
            <Select label="Vehicle type" value={form.vehicle_type} onChange={(e) => update("vehicle_type", e.target.value)}>
              <option value="">Select</option>
              <option value="BIKE">Bike</option>
              <option value="SCOOTER">Scooter</option>
              <option value="BICYCLE">Bicycle</option>
              <option value="CAR">Car</option>
            </Select>
            <Input label="Vehicle number" value={form.vehicle_number} onChange={(e) => update("vehicle_number", e.target.value)} placeholder="KA-01-AB-1234" />
          </div>
        )}
        {form.role === "CUSTOMER" && (
          <Input label="Referral code (optional)" value={form.referral_code} onChange={(e) => update("referral_code", e.target.value)} placeholder="e.g. AB12CD34" hint="Both you and your friend get a wallet bonus on your first order." />
        )}
        {error && <p className="text-sm text-maroon bg-maroon-light rounded-lg px-3 py-2">{error}</p>}
        <Button type="submit" loading={loading} className="w-full" size="lg">Create account</Button>
      </form>
      <p className="text-sm text-slate-muted mt-6 text-center">
        Already have an account? <Link to="/login" className="text-ember font-semibold">Log in</Link>
      </p>
    </AuthLayout>
  );
}
