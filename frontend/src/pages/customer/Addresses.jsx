import { useEffect, useState } from "react";
import { userApi } from "../../api/endpoints";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import EmptyState from "../../components/ui/EmptyState";
import Spinner from "../../components/ui/Spinner";
import LocationMap from "../../components/maps/LocationMap";
import { useToast } from "../../context/ToastContext";
import { apiErrorMessage } from "../../api/client";

const EMPTY = {
  label: "Home",
  line1: "",
  line2: "",
  city: "",
  state: "",
  postal_code: "",
  latitude: "",
  longitude: "",
  is_default: false,
};

export default function Addresses() {
  const [addresses, setAddresses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);

  const toast = useToast();

  function load() {
    setLoading(true);

    userApi
      .listAddresses()
      .then(({ data }) => setAddresses(data))
      .finally(() => setLoading(false));
  }

  useEffect(load, []);

  function openNew() {
    setEditing(null);
    setForm(EMPTY);
    setModalOpen(true);
  }

  function openEdit(a) {
    setEditing(a);

    setForm({
      ...a,
      latitude: String(a.latitude ?? ""),
      longitude: String(a.longitude ?? ""),
    });

    setModalOpen(true);
  }

  function handleMapLocationChange({ latitude, longitude }) {
    setForm((prev) => ({
      ...prev,
      latitude: String(latitude),
      longitude: String(longitude),
    }));
  }

  async function save(e) {
    e.preventDefault();
    setSaving(true);

    try {
      const payload = {
        ...form,
        latitude: parseFloat(form.latitude) || 0,
        longitude: parseFloat(form.longitude) || 0,
      };

      if (editing) {
        await userApi.updateAddress(editing.id, payload);
      } else {
        await userApi.createAddress(payload);
      }

      toast.success("Address saved.");
      setModalOpen(false);
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  async function remove(id) {
    try {
      await userApi.deleteAddress(id);
      toast.success("Address removed.");
      load();
    } catch (err) {
      toast.error(apiErrorMessage(err));
    }
  }

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-ink">Your addresses</h1>
          <p className="text-sm text-slate-muted mt-1">
            Manage your saved delivery locations.
          </p>
        </div>

        <Button onClick={openNew}>+ Add address</Button>
      </div>

      {/* Address List */}
      {loading ? (
        <Spinner />
      ) : addresses.length === 0 ? (
        <EmptyState
          icon="📍"
          title="No saved addresses"
          description="Add one to speed up checkout."
        />
      ) : (
        <div className="space-y-3">
          {addresses.map((a) => (
            <Card
              key={a.id}
              className="flex items-start justify-between"
            >
              <div>
                <p className="text-sm font-semibold text-ink">
                  {a.label}

                  {a.is_default && (
                    <span className="text-xs text-ember">
                      {" "}
                      · Default
                    </span>
                  )}
                </p>

                <p className="text-xs text-slate-muted mt-1">
                  {a.line1}
                  {a.line2 ? `${a.line2}, ` : ""}
                  {a.city}, {a.state} {a.postal_code}
                </p>

                <p className="text-[11px] text-slate-muted mt-2">
                  📍 {a.latitude}, {a.longitude}
                </p>
              </div>

              <div className="flex gap-2 shrink-0">
                <button
                  onClick={() => openEdit(a)}
                  className="text-xs font-semibold text-ember"
                >
                  Edit
                </button>

                <button
                  onClick={() => remove(a.id)}
                  className="text-xs font-semibold text-maroon"
                >
                  Delete
                </button>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Address Modal */}
      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title={editing ? "Edit address" : "Add address"}
      >
        <form onSubmit={save} className="space-y-4">
          <Input
            label="Label"
            value={form.label}
            onChange={(e) =>
              setForm({
                ...form,
                label: e.target.value,
              })
            }
            placeholder="Home / Work / Other"
          />

          <Input
            label="Address line 1"
            required
            value={form.line1}
            onChange={(e) =>
              setForm({
                ...form,
                line1: e.target.value,
              })
            }
          />

          <Input
            label="Address line 2"
            value={form.line2 || ""}
            onChange={(e) =>
              setForm({
                ...form,
                line2: e.target.value,
              })
            }
          />

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="City"
              required
              value={form.city}
              onChange={(e) =>
                setForm({
                  ...form,
                  city: e.target.value,
                })
              }
            />

            <Input
              label="State"
              required
              value={form.state}
              onChange={(e) =>
                setForm({
                  ...form,
                  state: e.target.value,
                })
              }
            />
          </div>

          <Input
            label="Postal code"
            required
            value={form.postal_code}
            onChange={(e) =>
              setForm({
                ...form,
                postal_code: e.target.value,
              })
            }
          />

          {/* Map */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <div>
                <p className="text-sm font-semibold text-ink">
                  Delivery location
                </p>

                <p className="text-xs text-slate-muted mt-1">
                  Click on the map to select your exact delivery location.
                </p>
              </div>

              <span className="text-xs text-ember font-medium">
                OpenStreetMap
              </span>
            </div>

            <LocationMap
              latitude={form.latitude}
              longitude={form.longitude}
              onLocationChange={handleMapLocationChange}
              height="300px"
              zoom={15}
            />
          </div>

          {/* Coordinates */}
          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Latitude"
              required
              type="number"
              step="any"
              value={form.latitude}
              onChange={(e) =>
                setForm({
                  ...form,
                  latitude: e.target.value,
                })
              }
              placeholder="10.7905"
            />

            <Input
              label="Longitude"
              required
              type="number"
              step="any"
              value={form.longitude}
              onChange={(e) =>
                setForm({
                  ...form,
                  longitude: e.target.value,
                })
              }
              placeholder="78.7047"
            />
          </div>

          {/* Default Address */}
          <label className="flex items-center gap-2 text-sm text-ink">
            <input
              type="checkbox"
              checked={form.is_default}
              onChange={(e) =>
                setForm({
                  ...form,
                  is_default: e.target.checked,
                })
              }
            />

            Set as default address
          </label>

          <Button
            type="submit"
            className="w-full"
            loading={saving}
          >
            Save address
          </Button>
        </form>
      </Modal>
    </div>
  );
}