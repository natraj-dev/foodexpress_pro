import { Outlet, Link } from "react-router-dom";
import Navbar from "./Navbar";

export default function CustomerLayout() {
  return (
    <div className="min-h-screen flex flex-col bg-flour">
      <Navbar />
      <main className="flex-1">
        <Outlet />
      </main>
      <footer className="bg-ink text-flour/70 bg-grain">
        <div className="max-w-7xl mx-auto px-6 py-10 grid sm:grid-cols-3 gap-8 text-sm">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <span className="w-7 h-7 rounded-lg bg-ember flex items-center justify-center font-display font-black text-white text-sm">F</span>
              <span className="font-display text-flour">FoodExpress Pro</span>
            </div>
            <p>Real food, real fast. From kitchen to your door.</p>
          </div>
          <div>
            <p className="font-semibold text-flour mb-2">Company</p>
            <ul className="space-y-1.5">
              <li><Link to="/" className="hover:text-flour">About</Link></li>
              <li><Link to="/support" className="hover:text-flour">Support</Link></li>
            </ul>
          </div>
          <div>
            <p className="font-semibold text-flour mb-2">For partners</p>
            <ul className="space-y-1.5">
              <li><Link to="/register?role=RESTAURANT_OWNER" className="hover:text-flour">Register your restaurant</Link></li>
              <li><Link to="/register?role=DELIVERY_PARTNER" className="hover:text-flour">Become a delivery partner</Link></li>
            </ul>
          </div>
        </div>
        <div className="border-t border-white/10 py-4 text-center text-xs">© {new Date().getFullYear()} FoodExpress Pro. All rights reserved.</div>
      </footer>
    </div>
  );
}
