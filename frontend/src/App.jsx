import { Routes, Route } from "react-router-dom";

import CustomerLayout from "./components/layout/CustomerLayout";
import DashboardLayout from "./components/layout/DashboardLayout";
import ProtectedRoute from "./routes/ProtectedRoute";

// Auth
import Login from "./pages/auth/Login";
import Register from "./pages/auth/Register";
import ForgotPassword from "./pages/auth/ForgotPassword";
import ResetPassword from "./pages/auth/ResetPassword";
import VerifyEmail from "./pages/auth/VerifyEmail";

// Customer / public storefront
import Home from "./pages/customer/Home";
import RestaurantDetail from "./pages/customer/RestaurantDetail";
import SearchResults from "./pages/customer/SearchResults";
import Cart from "./pages/customer/Cart";
import Checkout from "./pages/customer/Checkout";
import Orders from "./pages/customer/Orders";
import OrderDetail from "./pages/customer/OrderDetail";
import Profile from "./pages/customer/Profile";
import Addresses from "./pages/customer/Addresses";
import Favorites from "./pages/customer/Favorites";
import Wallet from "./pages/customer/Wallet";
import Notifications from "./pages/customer/Notifications";
import SupportChat from "./pages/customer/SupportChat";
import ScheduledOrders from "./pages/customer/ScheduledOrders";
import GroupOrders from "./pages/customer/GroupOrders";
import GroupOrderDetail from "./pages/customer/GroupOrderDetail";
import Reservations from "./pages/customer/Reservations";
import Membership from "./pages/customer/Membership";
import Complaints from "./pages/customer/Complaints";

// Restaurant owner
import RestaurantOnboarding from "./pages/restaurant/Onboarding";
import RestaurantDashboard from "./pages/restaurant/Dashboard";
import RestaurantKitchen from "./pages/restaurant/Kitchen";
import RestaurantMenu from "./pages/restaurant/Menu";
import RestaurantInventory from "./pages/restaurant/Inventory";
import RestaurantBranches from "./pages/restaurant/Branches";
import RestaurantCoupons from "./pages/restaurant/Coupons";
import RestaurantReviews from "./pages/restaurant/Reviews";
import RestaurantReports from "./pages/restaurant/Reports";
import RestaurantSettings from "./pages/restaurant/Settings";
import RestaurantStaff from "./pages/restaurant/Staff";
import RestaurantReservations from "./pages/restaurant/Reservations";
import RestaurantForecast from "./pages/restaurant/Forecast";
import RestaurantPerformance from "./pages/restaurant/Performance";

// Delivery partner
import DeliveryDashboard from "./pages/delivery/Dashboard";
import AvailableDeliveries from "./pages/delivery/AvailableDeliveries";
import MyDeliveries from "./pages/delivery/MyDeliveries";
import DeliveryProfile from "./pages/delivery/Profile";
import DeliveryEarnings from "./pages/delivery/Earnings";
import DeliveryRoute from "./pages/delivery/Route";

// Admin
import AdminDashboard from "./pages/admin/Dashboard";
import RestaurantApprovals from "./pages/admin/RestaurantApprovals";
import DeliveryPartners from "./pages/admin/DeliveryPartners";
import AdminUsers from "./pages/admin/Users";
import AdminOrders from "./pages/admin/Orders";
import AdminRefunds from "./pages/admin/Refunds";
import AdminCoupons from "./pages/admin/Coupons";
import AdminReports from "./pages/admin/Reports";
import AdminAnalytics from "./pages/admin/Analytics";
import AdminAuditLogs from "./pages/admin/AuditLogs";
import AdminSettings from "./pages/admin/Settings";
import AdminSuperAdmin from "./pages/admin/SuperAdmin";
import AdminMarketing from "./pages/admin/Marketing";
import AdminFinancial from "./pages/admin/Financial";
import AdminMemberships from "./pages/admin/Memberships";
import AdminSupport from "./pages/admin/Support";
import AdminMonitoring from "./pages/admin/Monitoring";

function NotFound() {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center text-center px-6">
      <p className="font-display text-6xl text-ember mb-2">404</p>
      <p className="text-slate-muted">This page doesn't exist.</p>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      {/* ---------- Public storefront + auth ---------- */}
      <Route element={<CustomerLayout />}>
        <Route path="/" element={<Home />} />
        <Route path="/restaurants/:id" element={<RestaurantDetail />} />
        <Route path="/search" element={<SearchResults />} />

        {/* Customer-only protected routes, still inside the storefront chrome */}
        <Route element={<ProtectedRoute roles={["CUSTOMER", "ADMIN"]} />}>
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<Checkout />} />
          <Route path="/orders" element={<Orders />} />
          <Route path="/orders/:id" element={<OrderDetail />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/addresses" element={<Addresses />} />
          <Route path="/favorites" element={<Favorites />} />
          <Route path="/wallet" element={<Wallet />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/support" element={<SupportChat />} />
          <Route path="/scheduled-orders" element={<ScheduledOrders />} />
          <Route path="/group-orders" element={<GroupOrders />} />
          <Route path="/group-orders/:id" element={<GroupOrderDetail />} />
          <Route path="/reservations" element={<Reservations />} />
          <Route path="/membership" element={<Membership />} />
          <Route path="/complaints" element={<Complaints />} />
        </Route>
      </Route>

      {/* ---------- Auth pages (own layout, no navbar) ---------- */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/reset-password" element={<ResetPassword />} />
      <Route path="/verify-email" element={<VerifyEmail />} />

      {/* ---------- Restaurant owner dashboard ---------- */}
      <Route element={<ProtectedRoute roles={["RESTAURANT_OWNER"]} />}>
        <Route path="/restaurant/onboarding" element={<RestaurantOnboarding />} />
        <Route element={<DashboardLayout />}>
          <Route path="/restaurant/dashboard" element={<RestaurantDashboard />} />
          <Route path="/restaurant/kitchen" element={<RestaurantKitchen />} />
          <Route path="/restaurant/menu" element={<RestaurantMenu />} />
          <Route path="/restaurant/inventory" element={<RestaurantInventory />} />
          <Route path="/restaurant/branches" element={<RestaurantBranches />} />
          <Route path="/restaurant/staff" element={<RestaurantStaff />} />
          <Route path="/restaurant/reservations" element={<RestaurantReservations />} />
          <Route path="/restaurant/forecast" element={<RestaurantForecast />} />
          <Route path="/restaurant/performance" element={<RestaurantPerformance />} />
          <Route path="/restaurant/coupons" element={<RestaurantCoupons />} />
          <Route path="/restaurant/reviews" element={<RestaurantReviews />} />
          <Route path="/restaurant/reports" element={<RestaurantReports />} />
          <Route path="/restaurant/settings" element={<RestaurantSettings />} />
        </Route>
      </Route>

      {/* ---------- Delivery partner dashboard ---------- */}
      <Route element={<ProtectedRoute roles={["DELIVERY_PARTNER"]} />}>
        <Route element={<DashboardLayout />}>
          <Route path="/delivery/dashboard" element={<DeliveryDashboard />} />
          <Route path="/delivery/available" element={<AvailableDeliveries />} />
          <Route path="/delivery/my-deliveries" element={<MyDeliveries />} />
          <Route path="/delivery/route" element={<DeliveryRoute />} />
          <Route path="/delivery/earnings" element={<DeliveryEarnings />} />
          <Route path="/delivery/profile" element={<DeliveryProfile />} />
        </Route>
      </Route>

      {/* ---------- Admin dashboard ---------- */}
      <Route element={<ProtectedRoute roles={["ADMIN"]} />}>
        <Route element={<DashboardLayout />}>
          <Route path="/admin/dashboard" element={<AdminDashboard />} />
          <Route path="/admin/control-center" element={<AdminSuperAdmin />} />
          <Route path="/admin/restaurants" element={<RestaurantApprovals />} />
          <Route path="/admin/delivery-partners" element={<DeliveryPartners />} />
          <Route path="/admin/users" element={<AdminUsers />} />
          <Route path="/admin/orders" element={<AdminOrders />} />
          <Route path="/admin/refunds" element={<AdminRefunds />} />
          <Route path="/admin/support" element={<AdminSupport />} />
          <Route path="/admin/coupons" element={<AdminCoupons />} />
          <Route path="/admin/memberships" element={<AdminMemberships />} />
          <Route path="/admin/marketing" element={<AdminMarketing />} />
          <Route path="/admin/financial" element={<AdminFinancial />} />
          <Route path="/admin/reports" element={<AdminReports />} />
          <Route path="/admin/analytics" element={<AdminAnalytics />} />
          <Route path="/admin/audit-logs" element={<AdminAuditLogs />} />
          <Route path="/admin/monitoring" element={<AdminMonitoring />} />
          <Route path="/admin/settings" element={<AdminSettings />} />
        </Route>
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
