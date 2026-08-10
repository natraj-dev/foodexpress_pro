import client from "./client";

export const authApi = {
  register: (payload) => client.post("/auth/register", payload),
  login: (payload) => client.post("/auth/login", payload),
  me: () => client.get("/auth/me"),
  forgotPassword: (email) => client.post("/auth/forgot-password", { email }),
  resetPassword: (payload) => client.post("/auth/reset-password", payload),
  verifyEmail: (token) => client.post("/auth/verify-email", { token }),
  resendVerification: () => client.post("/auth/resend-verification"),
  changePassword: (payload) => client.post("/auth/change-password", payload),
};

export const userApi = {
  updateProfile: (payload) => client.put("/users/me", payload),
  getCustomerProfile: () => client.get("/users/me/customer-profile"),
  updateCustomerProfile: (payload) => client.put("/users/me/customer-profile", payload),
  listAddresses: () => client.get("/addresses"),
  createAddress: (payload) => client.post("/addresses", payload),
  updateAddress: (id, payload) => client.put(`/addresses/${id}`, payload),
  deleteAddress: (id) => client.delete(`/addresses/${id}`),
  listFavorites: () => client.get("/favorites"),
  addFavorite: (restaurantId) => client.post(`/favorites/${restaurantId}`),
  removeFavorite: (restaurantId) => client.delete(`/favorites/${restaurantId}`),
};

export const restaurantApi = {
  list: (params) => client.get("/restaurants", { params }),
  get: (id) => client.get(`/restaurants/${id}`),
  register: (payload) => client.post("/restaurants/register", payload),
  myRestaurants: () => client.get("/restaurants/my"),
  update: (id, payload) => client.put(`/restaurants/${id}`, payload),
  toggleOpen: (id) => client.patch(`/restaurants/${id}/toggle-open`),
  adminPending: () => client.get("/restaurants/admin/pending"),
  approve: (id, payload) => client.patch(`/restaurants/${id}/approval`, payload),
};

export const branchApi = {
  list: (restaurantId) => client.get(`/restaurants/${restaurantId}/branches`),
  create: (restaurantId, payload) => client.post(`/restaurants/${restaurantId}/branches`, payload),
  update: (restaurantId, branchId, payload) => client.put(`/restaurants/${restaurantId}/branches/${branchId}`, payload),
  remove: (restaurantId, branchId) => client.delete(`/restaurants/${restaurantId}/branches/${branchId}`),
  performance: (restaurantId, branchId) => client.get(`/restaurants/${restaurantId}/branches/${branchId}/performance`),
};

export const menuApi = {
  listCategories: (restaurantId) => client.get(`/restaurants/${restaurantId}/categories`),
  createCategory: (restaurantId, payload) => client.post(`/restaurants/${restaurantId}/categories`, payload),
  updateCategory: (categoryId, payload) => client.put(`/categories/${categoryId}`, payload),
  deleteCategory: (categoryId) => client.delete(`/categories/${categoryId}`),
  listFoodItems: (restaurantId, params) => client.get(`/restaurants/${restaurantId}/food-items`, { params }),
  getFoodItem: (id) => client.get(`/food-items/${id}`),
  createFoodItem: (restaurantId, payload) => client.post(`/restaurants/${restaurantId}/food-items`, payload),
  updateFoodItem: (id, payload) => client.put(`/food-items/${id}`, payload),
  toggleAvailability: (id) => client.patch(`/food-items/${id}/availability`),
  deleteFoodItem: (id) => client.delete(`/food-items/${id}`),
  addAddOn: (foodItemId, payload) => client.post(`/food-items/${foodItemId}/add-ons`, payload),
  deleteAddOn: (addOnId) => client.delete(`/add-ons/${addOnId}`),
};

export const inventoryApi = {
  list: (restaurantId, params) => client.get(`/restaurants/${restaurantId}/ingredients`, { params }),
  create: (restaurantId, payload) => client.post(`/restaurants/${restaurantId}/ingredients`, payload),
  update: (id, payload) => client.put(`/ingredients/${id}`, payload),
  remove: (id) => client.delete(`/ingredients/${id}`),
  recordMovement: (id, payload) => client.post(`/ingredients/${id}/movements`, payload),
  listMovements: (id) => client.get(`/ingredients/${id}/movements`),
  restockSuggestions: (restaurantId) => client.get(`/restaurants/${restaurantId}/ingredients/restock-suggestions`),
};

export const cartApi = {
  get: () => client.get("/cart"),
  addItem: (payload, replaceExisting = false) => client.post(`/cart/items?replace_existing=${replaceExisting}`, payload),
  updateItem: (itemId, payload) => client.put(`/cart/items/${itemId}`, payload),
  removeItem: (itemId) => client.delete(`/cart/items/${itemId}`),
  clear: () => client.delete("/cart"),
  applyCoupon: (couponCode) => client.post("/cart/coupon", { coupon_code: couponCode }),
  removeCoupon: () => client.delete("/cart/coupon"),
};

export const orderApi = {
  checkout: (payload) => client.post("/orders/checkout", payload),
  myOrders: (status) => client.get("/orders/my", { params: status ? { status } : {} }),
  get: (id) => client.get(`/orders/${id}`),
  cancel: (id, reason) => client.patch(`/orders/${id}/cancel`, { status: "CANCELLED", reason }),
  reorder: (id) => client.post(`/orders/${id}/reorder`),
  allOrders: (status) => client.get("/orders", { params: status ? { status } : {} }),
};

export const kitchenApi = {
  dashboard: (restaurantId) => client.get(`/kitchen/restaurants/${restaurantId}/orders`),
  updateStatus: (orderId, status, reason) => client.patch(`/kitchen/orders/${orderId}/status`, { status, reason }),
};

export const deliveryApi = {
  myProfile: () => client.get("/delivery-partners/me"),
  updateProfile: (payload) => client.put("/delivery-partners/me", payload),
  toggleAvailability: () => client.patch("/delivery-partners/me/availability"),
  updateLocation: (payload) => client.patch("/delivery-partners/me/location", payload),
  availableDeliveries: () => client.get("/delivery-partners/available-deliveries"),
  myDeliveries: () => client.get("/delivery-partners/my-deliveries"),
  accept: (deliveryId) => client.post(`/deliveries/${deliveryId}/accept`),
  updateStatus: (deliveryId, status, otp) => client.patch(`/deliveries/${deliveryId}/status`, { status, otp }),
  track: (orderId) => client.get(`/orders/${orderId}/tracking`),
  adminPending: () => client.get("/delivery-partners/admin/pending"),
  verify: (partnerId) => client.patch(`/delivery-partners/${partnerId}/verify`),
};

export const paymentApi = {
  myHistory: () => client.get("/payments/my-history"),
  forOrder: (orderId) => client.get(`/payments/order/${orderId}`),
  adminAll: () => client.get("/payments/admin/all"),
};

export const walletApi = {
  get: () => client.get("/wallet"),
  transactions: () => client.get("/wallet/transactions"),
  recharge: (payload) => client.post("/wallet/recharge", payload),
  redeemPoints: (points) => client.post(`/wallet/redeem-points?points=${points}`),
};

export const couponApi = {
  active: (restaurantId) => client.get("/coupons/active", { params: restaurantId ? { restaurant_id: restaurantId } : {} }),
  list: (restaurantId) => client.get("/coupons", { params: restaurantId ? { restaurant_id: restaurantId } : {} }),
  create: (payload) => client.post("/coupons", payload),
  update: (id, payload) => client.put(`/coupons/${id}`, payload),
  deactivate: (id) => client.delete(`/coupons/${id}`),
};

export const reviewApi = {
  create: (payload) => client.post("/reviews", payload),
  forRestaurant: (restaurantId) => client.get(`/restaurants/${restaurantId}/reviews`),
  respond: (reviewId, ownerResponse) => client.post(`/reviews/${reviewId}/response`, { owner_response: ownerResponse }),
  flag: (reviewId) => client.patch(`/reviews/${reviewId}/flag`),
};

export const notificationApi = {
  list: (unreadOnly = false) => client.get("/notifications", { params: { unread_only: unreadOnly } }),
  markRead: (id) => client.patch(`/notifications/${id}/read`),
  markAllRead: () => client.patch("/notifications/read-all"),
  broadcast: (payload) => client.post("/notifications/broadcast", payload),
};

export const chatApi = {
  send: (payload) => client.post("/chat/messages", payload),
  list: (params) => client.get("/chat/messages", { params }),
  markRead: (id) => client.patch(`/chat/messages/${id}/read`),
};

export const aiApi = {
  recommendations: () => client.get("/ai/recommendations"),
  smartSearch: (query) => client.post("/ai/smart-search", { query }),
  chatbot: (message, orderId) => client.post("/ai/chatbot", { message, order_id: orderId }),
};

export const dashboardApi = {
  customer: () => client.get("/dashboard/customer"),
  restaurant: (restaurantId) => client.get(`/dashboard/restaurant/${restaurantId}`),
  delivery: () => client.get("/dashboard/delivery"),
  admin: () => client.get("/dashboard/admin"),
};

// ---------- Admin: users ----------
export const adminApi = {
  listUsers: (params) => client.get("/admin/users", { params }),
  getUser: (id) => client.get(`/admin/users/${id}`),
  toggleActive: (id) => client.patch(`/admin/users/${id}/toggle-active`),
};

export const reportApi = {
  generate: (payload) => client.post("/reports/generate", payload),
  list: () => client.get("/reports"),
  download: async (id, suggestedFilename) => {
    const response = await client.get(`/reports/${id}/download`, { responseType: "blob" });
    const disposition = response.headers["content-disposition"];
    let filename = suggestedFilename || `report-${id}`;
    if (disposition) {
      const match = disposition.match(/filename="?([^"]+)"?/);
      if (match) filename = match[1];
    }
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", filename);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },
};

export const refundApi = {
  request: (payload) => client.post("/refunds", payload),
  my: () => client.get("/refunds/my"),
  all: (status) => client.get("/refunds", { params: status ? { status } : {} }),
  decide: (id, payload) => client.patch(`/refunds/${id}/decision`, payload),
};

export const auditApi = {
  list: (params) => client.get("/audit-logs", { params }),
};

export const analyticsApi = {
  businessIntelligence: (days = 30) => client.get("/analytics/business-intelligence", { params: { days } }),
};

export const settingsApi = {
  public: () => client.get("/settings/public"),
  get: () => client.get("/settings"),
  update: (payload) => client.put("/settings", payload),
};

// ---------- Uploads ----------
export const uploadApi = {
  upload: (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return client.post("/uploads", formData, { headers: { "Content-Type": "multipart/form-data" } });
  },
};

export const scheduledOrderApi = {
  create: (payload) => client.post("/scheduled-orders", payload),
  my: () => client.get("/scheduled-orders/my"),
  cancel: (id) => client.patch(`/scheduled-orders/${id}/cancel`),
};

export const groupOrderApi = {
  create: (payload) => client.post("/group-orders", payload),
  my: () => client.get("/group-orders/my"),
  get: (id) => client.get(`/group-orders/${id}`),
  join: (joinCode) => client.post(`/group-orders/join/${joinCode}`),
  addItem: (groupId, payload) => client.post(`/group-orders/${groupId}/items`, payload),
  removeItem: (groupId, itemId) => client.delete(`/group-orders/${groupId}/items/${itemId}`),
  finalize: (groupId) => client.patch(`/group-orders/${groupId}/finalize`),
  lock: (groupId) => client.patch(`/group-orders/${groupId}/lock`),
  place: (groupId, paymentMethod, deliveryAddressId) => client.post(`/group-orders/${groupId}/place?payment_method=${paymentMethod}${deliveryAddressId ? `&delivery_address_id=${deliveryAddressId}` : ""}`),
};

export const reservationApi = {
  listTables: (restaurantId) => client.get(`/restaurants/${restaurantId}/tables`),
  createTable: (restaurantId, payload) => client.post(`/restaurants/${restaurantId}/tables`, payload),
  deactivateTable: (restaurantId, tableId) => client.delete(`/restaurants/${restaurantId}/tables/${tableId}`),
  book: (payload) => client.post("/reservations", payload),
  my: () => client.get("/reservations/my"),
  cancel: (id) => client.patch(`/reservations/${id}/cancel`),
  forRestaurant: (restaurantId, status) => client.get(`/restaurants/${restaurantId}/reservations`, { params: status ? { status } : {} }),
  updateStatus: (id, status) => client.patch(`/reservations/${id}/status`, { status }),
};

export const deliveryAdvancedApi = {
  autoAssign: (deliveryId) => client.post(`/deliveries/${deliveryId}/auto-assign`),
  reassign: (deliveryId, reason) => client.post(`/deliveries/${deliveryId}/reassign?reason=${encodeURIComponent(reason)}`),
  myOptimizedRoute: () => client.get("/delivery-partners/me/optimized-route"),
  myRouteHistory: () => client.get("/delivery-partners/me/route-history"),
  timeline: (deliveryId) => client.get(`/deliveries/${deliveryId}/timeline`),
  generateOtp: (deliveryId) => client.post(`/deliveries/${deliveryId}/generate-otp`),
};

export const performanceApi = {
  get: (restaurantId) => client.get(`/restaurants/${restaurantId}/performance`),
};

export const demandApi = {
  list: (restaurantId) => client.get(`/demand-predictions/restaurants/${restaurantId}`),
  generate: (restaurantId, targetDate) => client.post(`/demand-predictions/restaurants/${restaurantId}/generate`, null, { params: targetDate ? { target_date: targetDate } : {} }),
};

export const inventoryAdvancedApi = {
  addBatch: (ingredientId, payload) => client.post(`/ingredients/${ingredientId}/batches`, payload),
  expiringSoon: (restaurantId, withinDays = 7) => client.get(`/restaurants/${restaurantId}/ingredients/expiring-soon`, { params: { within_days: withinDays } }),
  dashboard: (restaurantId) => client.get(`/restaurants/${restaurantId}/inventory-dashboard`),
};

export const staffApi = {
  list: (restaurantId) => client.get(`/restaurants/${restaurantId}/staff`),
  create: (restaurantId, payload) => client.post(`/restaurants/${restaurantId}/staff`, payload),
  update: (staffId, payload) => client.put(`/staff/${staffId}`, payload),
  deactivate: (staffId) => client.delete(`/staff/${staffId}`),
  markAttendance: (payload) => client.post("/staff/attendance", payload),
  attendanceHistory: (staffId) => client.get(`/staff/${staffId}/attendance`),
  attendanceSummary: (restaurantId, onDate) => client.get(`/restaurants/${restaurantId}/staff/attendance-summary`, { params: onDate ? { on_date: onDate } : {} }),
  createShift: (payload) => client.post("/staff/shifts", payload),
  listShifts: (staffId) => client.get(`/staff/${staffId}/shifts`),
  deleteShift: (shiftId) => client.delete(`/staff/shifts/${shiftId}`),
};

export const earningsApi = {
  mySummary: () => client.get("/earnings/my-summary"),
  myHistory: () => client.get("/earnings/my-history"),
  processPayout: (partnerId) => client.post(`/earnings/admin/payout/${partnerId}`),
};

export const membershipApi = {
  listPlans: () => client.get("/memberships/plans"),
  createPlan: (payload) => client.post("/memberships/plans", payload),
  updatePlan: (id, payload) => client.put(`/memberships/plans/${id}`, payload),
  my: () => client.get("/memberships/my"),
  subscribe: (payload) => client.post("/memberships/subscribe", payload),
  cancel: () => client.delete("/memberships/my"),
};

export const referralApi = {
  my: () => client.get("/referrals/my"),
};

export const supportApi = {
  raiseComplaint: (payload) => client.post("/complaints", payload),
  myComplaints: () => client.get("/complaints/my"),
  myTickets: () => client.get("/support/tickets/my"),
  allTickets: (params) => client.get("/support/tickets", { params }),
  updateTicket: (id, payload) => client.patch(`/support/tickets/${id}`, payload),
  dashboard: () => client.get("/support/dashboard"),
};

export const marketingApi = {
  list: () => client.get("/marketing-campaigns"),
  create: (payload) => client.post("/marketing-campaigns", payload),
  sendNow: (id) => client.post(`/marketing-campaigns/${id}/send-now`),
  cancel: (id) => client.delete(`/marketing-campaigns/${id}`),
};

export const financialApi = {
  overview: (days = 30) => client.get("/financial-dashboard", { params: { days } }),
};

export const biAdvancedApi = {
  kpis: (days = 30) => client.get("/bi/kpis", { params: { days } }),
  retention: (months = 6) => client.get("/bi/customer-retention", { params: { months } }),
  growth: (months = 6) => client.get("/bi/restaurant-growth", { params: { months } }),
  forecast: (weeksAhead = 4) => client.get("/bi/revenue-forecast", { params: { weeks_ahead: weeksAhead } }),
};

export const superAdminApi = {
  allRestaurants: (status) => client.get("/super-admin/restaurants", { params: status ? { status } : {} }),
  suspend: (id, reason) => client.patch(`/super-admin/restaurants/${id}/suspend?reason=${encodeURIComponent(reason)}`),
  reinstate: (id) => client.patch(`/super-admin/restaurants/${id}/reinstate`),
  controlCenter: () => client.get("/super-admin/control-center"),
};

export const monitoringApi = {
  health: () => client.get("/monitoring/health"),
  securityAlerts: () => client.get("/monitoring/security-alerts"),
  triggerBackup: () => client.post("/monitoring/backup"),
  listBackups: () => client.get("/monitoring/backups"),
};
