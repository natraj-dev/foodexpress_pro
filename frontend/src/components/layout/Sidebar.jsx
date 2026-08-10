import { NavLink } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

const NAV = {
  RESTAURANT_OWNER: [
    { to: "/restaurant/dashboard", label: "Dashboard", icon: "📊" },
    { to: "/restaurant/kitchen", label: "Kitchen Orders", icon: "🍳" },
    { to: "/restaurant/menu", label: "Menu Management", icon: "📋" },
    { to: "/restaurant/inventory", label: "Inventory", icon: "📦" },
    { to: "/restaurant/branches", label: "Branches", icon: "🏬" },
    { to: "/restaurant/staff", label: "Staff", icon: "👨‍🍳" },
    { to: "/restaurant/reservations", label: "Reservations", icon: "🍽️" },
    { to: "/restaurant/forecast", label: "AI Forecast", icon: "📈" },
    { to: "/restaurant/performance", label: "Performance", icon: "🚀" },
    { to: "/restaurant/coupons", label: "Coupons", icon: "🏷️" },
    { to: "/restaurant/reviews", label: "Reviews", icon: "⭐" },
    { to: "/restaurant/reports", label: "Reports", icon: "🧾" },
    { to: "/restaurant/settings", label: "Restaurant Settings", icon: "⚙️" },
  ],
  DELIVERY_PARTNER: [
    { to: "/delivery/dashboard", label: "Dashboard", icon: "📊" },
    { to: "/delivery/available", label: "Available Deliveries", icon: "📥" },
    { to: "/delivery/my-deliveries", label: "My Deliveries", icon: "🛵" },
    { to: "/delivery/route", label: "Optimized Route", icon: "🗺️" },
    { to: "/delivery/earnings", label: "Earnings", icon: "💰" },
    { to: "/delivery/profile", label: "Profile & Vehicle", icon: "🪪" },
  ],
  ADMIN: [
    { to: "/admin/dashboard", label: "Dashboard", icon: "📊" },
    { to: "/admin/control-center", label: "Control Center", icon: "🎛️" },
    { to: "/admin/restaurants", label: "Restaurant Approvals", icon: "🏬" },
    { to: "/admin/delivery-partners", label: "Delivery Partners", icon: "🛵" },
    { to: "/admin/users", label: "Users", icon: "👥" },
    { to: "/admin/orders", label: "Live Orders", icon: "🧾" },
    { to: "/admin/refunds", label: "Refunds", icon: "↩️" },
    { to: "/admin/support", label: "Support Tickets", icon: "🎫" },
    { to: "/admin/coupons", label: "Coupons", icon: "🏷️" },
    { to: "/admin/memberships", label: "Memberships", icon: "💎" },
    { to: "/admin/marketing", label: "Marketing", icon: "📣" },
    { to: "/admin/financial", label: "Financial", icon: "💵" },
    { to: "/admin/reports", label: "Reports", icon: "📄" },
    { to: "/admin/analytics", label: "Business Intelligence", icon: "📈" },
    { to: "/admin/audit-logs", label: "Audit Logs", icon: "🔐" },
    { to: "/admin/monitoring", label: "Monitoring", icon: "🖥️" },
    { to: "/admin/settings", label: "Platform Settings", icon: "⚙️" },
  ],
};

export default function Sidebar({ open, onClose }) {
  const { user } = useAuth();
  const items = NAV[user?.role] || [];

  return (
    <>
      {open && <div className="fixed inset-0 bg-ink/60 z-30 lg:hidden" onClick={onClose} />}
      <aside
        className={`fixed lg:sticky top-0 left-0 h-screen w-64 bg-ink text-flour bg-grain z-40 flex flex-col transition-transform duration-200 ${
          open ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        }`}
      >
        <div className="h-16 flex items-center gap-2 px-5 border-b border-white/10 shrink-0">
          <span className="w-8 h-8 rounded-lg bg-ember flex items-center justify-center font-display font-black text-white">F</span>
          <span className="font-display text-lg">FoodExpress <span className="text-ember">Pro</span></span>
        </div>
        <nav className="flex-1 overflow-y-auto py-4 px-3 space-y-1">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                  isActive ? "bg-ember text-white" : "text-flour/80 hover:bg-white/10 hover:text-flour"
                }`
              }
            >
              <span aria-hidden="true">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="px-5 py-4 border-t border-white/10 text-xs text-flour/50">
          Signed in as <span className="text-flour/80 font-semibold">{user?.role?.replace("_", " ")}</span>
        </div>
      </aside>
    </>
  );
}
