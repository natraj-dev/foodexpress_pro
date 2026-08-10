import { useState } from "react";
import { Outlet, useNavigate } from "react-router-dom";
import Sidebar from "./Sidebar";
import NotificationBell from "./NotificationBell";
import { useAuth } from "../../context/AuthContext";
import { useRestaurant } from "../../context/RestaurantContext";

export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const isOwner = user?.role === "RESTAURANT_OWNER";
  const restaurantCtx = useRestaurant();

  return (
    <div className="min-h-screen bg-flour lg:flex">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="flex-1 min-w-0">
        <header className="h-16 bg-ink text-flour flex items-center gap-3 px-4 md:px-6 sticky top-0 z-20">
          <button className="lg:hidden w-9 h-9 rounded-full hover:bg-white/10 flex items-center justify-center" onClick={() => setSidebarOpen(true)} aria-label="Open menu">
            ☰
          </button>

          {isOwner && restaurantCtx?.restaurants.length > 0 && (
            <select
              value={restaurantCtx.activeId || ""}
              onChange={(e) => restaurantCtx.selectRestaurant(Number(e.target.value))}
              className="bg-white/10 border border-white/10 rounded-full px-3 py-1.5 text-sm text-flour outline-none max-w-[200px] truncate"
            >
              {restaurantCtx.restaurants.map((r) => (
                <option key={r.id} value={r.id} className="text-ink">
                  {r.name}
                </option>
              ))}
            </select>
          )}

          <div className="ml-auto flex items-center gap-2">
            <NotificationBell />
            <div className="w-9 h-9 rounded-full bg-ember flex items-center justify-center font-bold text-sm text-white" title={user?.full_name}>
              {user?.full_name?.[0]?.toUpperCase() || "U"}
            </div>
            <button
              onClick={() => {
                logout();
                navigate("/");
              }}
              className="hidden sm:block text-xs font-semibold px-3 py-1.5 rounded-full bg-white/10 hover:bg-white/15"
            >
              Log out
            </button>
          </div>
        </header>
        <main className="p-4 md:p-6 max-w-[1400px] mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
