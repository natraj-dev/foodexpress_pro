import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { useCart } from "../../context/CartContext";
import NotificationBell from "./NotificationBell";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { itemCount } = useCart();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);
  const [search, setSearch] = useState("");

  function submitSearch(e) {
    e.preventDefault();
    navigate(`/search?q=${encodeURIComponent(search)}`);
  }

  function dashboardLink() {
    if (user?.role === "RESTAURANT_OWNER") return "/restaurant/dashboard";
    if (user?.role === "DELIVERY_PARTNER") return "/delivery/dashboard";
    if (user?.role === "ADMIN") return "/admin/dashboard";
    return null;
  }

  return (
    <header className="sticky top-0 z-40 bg-ink text-flour bg-grain">
      <div className="max-w-7xl mx-auto px-4 md:px-6 h-16 flex items-center gap-4">
        <Link to="/" className="flex items-center gap-2 shrink-0">
          <span className="w-8 h-8 rounded-lg bg-ember flex items-center justify-center font-display font-black text-white">F</span>
          <span className="font-display text-lg tracking-tight hidden sm:block">FoodExpress <span className="text-ember">Pro</span></span>
        </Link>

        <form onSubmit={submitSearch} className="flex-1 max-w-md hidden md:flex">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search restaurants or dishes..."
            className="w-full rounded-full bg-white/10 border border-white/10 px-4 py-2 text-sm text-flour placeholder:text-flour/50 outline-none focus:bg-white/15"
          />
        </form>

        <nav className="ml-auto flex items-center gap-1 md:gap-2">
          {user?.role === "CUSTOMER" && (
            <>
              <Link to="/cart" className="relative w-9 h-9 rounded-full hover:bg-white/10 flex items-center justify-center" aria-label="Cart">
                🛒
                {itemCount > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 w-4 h-4 rounded-full bg-ember text-[10px] font-bold flex items-center justify-center">
                    {itemCount}
                  </span>
                )}
              </Link>
              <NotificationBell />
            </>
          )}
          {dashboardLink() && (
            <Link to={dashboardLink()} className="hidden sm:block px-3 py-1.5 text-sm font-semibold rounded-full bg-white/10 hover:bg-white/15">
              Dashboard
            </Link>
          )}

          {user ? (
            <div className="relative">
              <button
                onClick={() => setMenuOpen((v) => !v)}
                className="w-9 h-9 rounded-full bg-ember flex items-center justify-center font-bold text-sm text-white"
              >
                {user.full_name?.[0]?.toUpperCase() || "U"}
              </button>
              {menuOpen && (
                <div className="absolute right-0 mt-2 w-52 bg-white text-ink rounded-xl2 shadow-lift border border-paper-dim overflow-hidden animate-ticket-in">
                  <div className="px-4 py-3 border-b border-paper-dim">
                    <p className="text-sm font-semibold truncate">{user.full_name}</p>
                    <p className="text-xs text-slate-muted truncate">{user.email}</p>
                  </div>
                  {user.role === "CUSTOMER" && (
                    <>
                      <Link to="/profile" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>My Profile</Link>
                      <Link to="/orders" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>My Orders</Link>
                      <Link to="/scheduled-orders" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Scheduled Orders</Link>
                      <Link to="/group-orders" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Group Orders</Link>
                      <Link to="/reservations" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Table Reservations</Link>
                      <Link to="/addresses" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Addresses</Link>
                      <Link to="/favorites" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Favorites</Link>
                      <Link to="/membership" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Membership</Link>
                      <Link to="/wallet" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Wallet</Link>
                      <Link to="/complaints" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Complaints & Tickets</Link>
                      <Link to="/support" className="block px-4 py-2.5 text-sm hover:bg-paper" onClick={() => setMenuOpen(false)}>Support Chat</Link>
                    </>
                  )}
                  <button
                    onClick={() => {
                      logout();
                      setMenuOpen(false);
                      navigate("/");
                    }}
                    className="w-full text-left px-4 py-2.5 text-sm text-maroon hover:bg-paper border-t border-paper-dim"
                  >
                    Log out
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <Link to="/login" className="px-3.5 py-1.5 text-sm font-semibold rounded-full hover:bg-white/10">Log in</Link>
              <Link to="/register" className="px-3.5 py-1.5 text-sm font-semibold rounded-full bg-ember hover:bg-ember-deep">Sign up</Link>
            </div>
          )}
        </nav>
      </div>
    </header>
  );
}
