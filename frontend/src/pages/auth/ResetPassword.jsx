import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import AuthLayout from "../../components/layout/AuthLayout";
import Input from "../../components/ui/Input";
import Button from "../../components/ui/Button";
import { authApi } from "../../api/endpoints";
import { apiErrorMessage } from "../../api/client";
import { useToast } from "../../context/ToastContext";

export default function ResetPassword() {
  const [params] = useSearchParams();
  const token = params.get("token") || "";
  const navigate = useNavigate();
  const toast = useToast();
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function onSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await authApi.resetPassword({ token, new_password: password });
      toast.success("Password updated. Please log in.");
      navigate("/login");
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthLayout title="Set a new password" subtitle="Choose a strong password for your account.">
      {!token ? (
        <p className="text-sm text-maroon bg-maroon-light rounded-lg px-3 py-2">
          This reset link is missing its token. Please use the link from your email.
        </p>
      ) : (
        <form onSubmit={onSubmit} className="space-y-4">
          <Input label="New password" type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
          {error && <p className="text-sm text-maroon bg-maroon-light rounded-lg px-3 py-2">{error}</p>}
          <Button type="submit" loading={loading} className="w-full" size="lg">Update password</Button>
        </form>
      )}
      <p className="text-sm text-slate-muted mt-6 text-center">
        <Link to="/login" className="text-ember font-semibold">Back to login</Link>
      </p>
    </AuthLayout>
  );
}
