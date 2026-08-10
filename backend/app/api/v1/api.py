from fastapi import APIRouter

from app.api.v1.endpoints import (
    addresses,
    admin,
    ai,
    analytics,
    audit_logs,
    auth,
    branches,
    cart,
    chat,
    coupons,
    dashboards,
    delivery,
    inventory,
    kitchen,
    menu,
    notifications,
    orders,
    payments,
    refunds,
    reports,
    restaurants,
    reviews,
    settings,
    uploads,
    users,
    wallet,
)

# ---------------- Phase 2 (Modules 31-50) ----------------
from app.api.v1.endpoints import (
    bi_advanced,
    delivery_advanced,
    demand_prediction,
    earnings,
    financial,
    group_orders,
    marketing,
    memberships,
    monitoring,
    referrals,
    reservations,
    restaurant_performance,
    scheduled_orders,
    staff,
    super_admin,
    support,
)

api_router = APIRouter()

# MODULE 1 - Authentication & User Management
api_router.include_router(auth.router)
# MODULE 1 (profile) / MODULE 2 - Customer Profile Management
api_router.include_router(users.router)
api_router.include_router(addresses.router)
# MODULE 3 & 4 - Restaurant Registration/Verification/Management
api_router.include_router(restaurants.router)
# MODULE 27 - Multi-Branch Restaurant Management
api_router.include_router(branches.router)
# MODULE 5 & 6 - Menu Management / Food Categories & Customizations
api_router.include_router(menu.router)
# MODULE 24 & 39 - Inventory & Ingredient Management / Smart Inventory Automation
api_router.include_router(inventory.router)
# MODULE 7 - Cart Management
api_router.include_router(cart.router)
# MODULE 8 - Order Management
api_router.include_router(orders.router)
# MODULE 9 - Kitchen Order Management
api_router.include_router(kitchen.router)
# MODULE 10 & 11 - Delivery Partner Management / Live Order Tracking
api_router.include_router(delivery.router)
# MODULE 34, 35, 36 - Smart Assignment / Route Optimization / Tracking Enhancements
api_router.include_router(delivery_advanced.router)
# MODULE 12 - Payment Management
api_router.include_router(payments.router)
# MODULE 13 - Wallet & Rewards System
api_router.include_router(wallet.router)
# MODULE 14 & 43 - Coupons & Promotional Offers / Advanced Coupon Engine
api_router.include_router(coupons.router)
# MODULE 15 - Reviews & Ratings
api_router.include_router(reviews.router)
# MODULE 16 - Notifications System
api_router.include_router(notifications.router)
# MODULE 17 - In-App Chat System
api_router.include_router(chat.router)
# MODULE 18 & 19 - AI Recommendation Engine / AI Support Chatbot (Ollama-powered)
api_router.include_router(ai.router)
# MODULE 20-23 - Role Dashboards
api_router.include_router(dashboards.router)
# Admin - user management
api_router.include_router(admin.router)
# MODULE 25 - Reports & Analytics
api_router.include_router(reports.router)
# MODULE 26 - Refund & Cancellation Management
api_router.include_router(refunds.router)
# MODULE 28 - Audit Logs & Security
api_router.include_router(audit_logs.router)
# MODULE 29 - Business Intelligence Dashboard
api_router.include_router(analytics.router)
# MODULE 30 - System Settings & Platform Management
api_router.include_router(settings.router)
# File uploads (images / documents used across multiple modules)
api_router.include_router(uploads.router)

# ==================== Phase 2 (Modules 31-50) ====================
# MODULE 31 - Scheduled Food Ordering
api_router.include_router(scheduled_orders.router)
# MODULE 32 - Group Ordering System
api_router.include_router(group_orders.router)
# MODULE 33 - Restaurant Table Reservation
api_router.include_router(reservations.router)
# MODULE 37 - Restaurant Performance Dashboard
api_router.include_router(restaurant_performance.router)
# MODULE 38 - AI Demand Prediction
api_router.include_router(demand_prediction.router)
# MODULE 40 - Restaurant Staff Management
api_router.include_router(staff.router)
# MODULE 41 - Delivery Partner Earnings Management
api_router.include_router(earnings.router)
# MODULE 42 - Customer Membership Plans
api_router.include_router(memberships.router)
# MODULE 43 - Advanced Coupon Engine: Referral Program
api_router.include_router(referrals.router)
# MODULE 45 - Complaint & Support Management
api_router.include_router(support.router)
# MODULE 46 - Push Notifications & Marketing Campaigns
api_router.include_router(marketing.router)
# MODULE 47 - Financial Dashboard
api_router.include_router(financial.router)
# MODULE 48 - Business Intelligence & AI Analytics
api_router.include_router(bi_advanced.router)
# MODULE 49 - Super Admin Control Center
api_router.include_router(super_admin.router)
# MODULE 50 - Platform Monitoring & Security
api_router.include_router(monitoring.router)
