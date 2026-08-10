import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import AuthLayout from "../../components/layout/AuthLayout";
import { authApi } from "../../api/endpoints";
import { apiErrorMessage } from "../../api/client";
import Spinner from "../../components/ui/Spinner";

export default function VerifyEmail() {
  const [params] = useSearchParams();
  const token = params.get("token") || "";
  const [status, setStatus] = useState("loading");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!token) {
      setStatus("error");
      setMessage("This verification link is missing its token.");
      return;
    }
    authApi
      .verifyEmail(token)
      .then(() => setStatus("success"))
      .catch((err) => {
        setStatus("error");
        setMessage(apiErrorMessage(err));
      });
  }, [token]);

  return (
    <AuthLayout title="Email verification">
      {status === "loading" && <Spinner />}
      {status === "success" && (
        <div className="bg-basil-light text-basil rounded-xl p-4 text-sm">Your email has been verified. You're all set!</div>
      )}
      {status === "error" && <div className="bg-maroon-light text-maroon rounded-xl p-4 text-sm">{message}</div>}
      <p className="text-sm text-slate-muted mt-6 text-center">
        <Link to="/" className="text-ember font-semibold">Go to homepage</Link>
      </p>
    </AuthLayout>
  );
}
