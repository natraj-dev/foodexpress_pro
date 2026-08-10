import { useEffect, useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { userApi, authApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Button from "../../components/ui/Button";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

export default function Profile() {
  const { user, refreshMe } = useAuth();
  const toast = useToast();
  const [profileForm, setProfileForm] = useState({ full_name: user?.full_name || "", phone: user?.phone || "" });
  const [prefs, setPrefs] = useState({ dietary_preference: "", preferred_cuisines: "", default_instructions: "" });
  const [pwForm, setPwForm] = useState({ current_password: "", new_password: "" });
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPrefs, setSavingPrefs] = useState(false);
  const [savingPw, setSavingPw] = useState(false);

  useEffect(() => {
    userApi.getCustomerProfile().then(({ data }) => {
      setPrefs({
        dietary_preference: data.dietary_preference || "",
        preferred_cuisines: data.preferred_cuisines || "",
        default_instructions: data.default_instructions || "",
      });
    }).catch(() => {});
  }, []);

  async function saveProfile(e) {
    e.preventDefault();
    setSavingProfile(true);
    try {
      await userApi.updateProfile(profileForm);
      await refreshMe();
      toast.success("Profile updated.");
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSavingProfile(false);
    }
  }

  async function savePrefs(e) {
    e.preventDefault();
    setSavingPrefs(true);
    try {
      await userApi.updateCustomerProfile(prefs);
      toast.success("Preferences saved.");
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSavingPrefs(false);
    }
  }

  async function changePassword(e) {
    e.preventDefault();
    setSavingPw(true);
    try {
      await authApi.changePassword(pwForm);
      toast.success("Password changed.");
      setPwForm({ current_password: "", new_password: "" });
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSavingPw(false);
    }
  }

  return (
    <div className="max-w-2xl mx-auto px-4 md:px-6 py-8 space-y-6">
      <h1 className="font-display text-2xl text-ink">Your profile</h1>

      <Card as="form" onSubmit={saveProfile}>
        <h2 className="font-semibold text-ink mb-4">Personal details</h2>
        <div className="space-y-3">
          <Input label="Full name" value={profileForm.full_name} onChange={(e) => setProfileForm({ ...profileForm, full_name: e.target.value })} />
          <Input label="Phone" value={profileForm.phone} onChange={(e) => setProfileForm({ ...profileForm, phone: e.target.value })} />
          <Input label="Email" value={user?.email} disabled className="opacity-60" />
        </div>
        <Button type="submit" className="mt-4" loading={savingProfile}>Save changes</Button>
      </Card>

      <Card as="form" onSubmit={savePrefs}>
        <h2 className="font-semibold text-ink mb-4">Order preferences</h2>
        <div className="space-y-3">
          <Select label="Dietary preference" value={prefs.dietary_preference} onChange={(e) => setPrefs({ ...prefs, dietary_preference: e.target.value })}>
            <option value="">No preference</option>
            <option value="VEG">Vegetarian</option>
            <option value="NON_VEG">Non-Vegetarian</option>
            <option value="VEGAN">Vegan</option>
          </Select>
          <Input
            label="Preferred cuisines (comma separated)"
            value={prefs.preferred_cuisines}
            onChange={(e) => setPrefs({ ...prefs, preferred_cuisines: e.target.value })}
            placeholder="North Indian, Chinese"
          />
          <Input
            label="Default delivery instructions"
            value={prefs.default_instructions}
            onChange={(e) => setPrefs({ ...prefs, default_instructions: e.target.value })}
          />
        </div>
        <Button type="submit" className="mt-4" loading={savingPrefs}>Save preferences</Button>
      </Card>

      <Card as="form" onSubmit={changePassword}>
        <h2 className="font-semibold text-ink mb-4">Change password</h2>
        <div className="space-y-3">
          <Input label="Current password" type="password" required value={pwForm.current_password} onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })} />
          <Input label="New password" type="password" required minLength={8} value={pwForm.new_password} onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })} />
        </div>
        <Button type="submit" className="mt-4" loading={savingPw}>Update password</Button>
      </Card>
    </div>
  );
}
