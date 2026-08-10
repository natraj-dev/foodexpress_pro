"""
Import every model here so that Base.metadata.create_all() (called once at
application startup in main.py) is aware of the complete schema.
"""
from app.db.base_class import Base  # noqa: F401

from app.models.user import User, Customer, RestaurantOwner, DeliveryPartner, Address, Favorite, UserRole  # noqa: F401
from app.models.restaurant import Restaurant, RestaurantBranch, RestaurantStatus  # noqa: F401
from app.models.menu import MenuCategory, FoodItem, AddOn, FoodItemIngredient, FoodType  # noqa: F401
from app.models.inventory import Ingredient, InventoryMovement, IngredientBatch, StockMovementType  # noqa: F401
from app.models.order import Cart, CartItem, Order, OrderItem, OrderStatus  # noqa: F401
from app.models.delivery import Delivery, DeliveryStatus  # noqa: F401
from app.models.payment import (  # noqa: F401
    Payment, PaymentMethod, PaymentStatus, Wallet, WalletTransaction, WalletTransactionType,
)
from app.models.coupon import Coupon, CouponType, CouponScope, CouponTrigger  # noqa: F401
from app.models.refund import Refund, RefundStatus, RefundReason  # noqa: F401
from app.models.review import Review  # noqa: F401
from app.models.notification import Notification, NotificationType  # noqa: F401
from app.models.chat import Message, ChatThreadType  # noqa: F401
from app.models.audit import AuditLog, AuditCategory  # noqa: F401
from app.models.analytics import Report, ReportType, ReportFormat, BusinessAnalyticsSnapshot  # noqa: F401
from app.models.settings import PlatformSettings  # noqa: F401

# ---------------- Phase 2 (Modules 31-50) ----------------
from app.models.scheduled_order import ScheduledOrder, RecurrenceType, ScheduledOrderStatus  # noqa: F401
from app.models.group_order import GroupOrder, GroupOrderMember, GroupOrderItem, GroupOrderStatus  # noqa: F401
from app.models.reservation import RestaurantTable, TableReservation, ReservationStatus  # noqa: F401
from app.models.delivery_ops import RouteHistory, DeliveryEvent  # noqa: F401
from app.models.staff import Staff, StaffAttendance, StaffShift, StaffRole, AttendanceStatus  # noqa: F401
from app.models.earnings import DeliveryEarning  # noqa: F401
from app.models.membership import MembershipPlan, CustomerMembership, MembershipTier  # noqa: F401
from app.models.referral import Referral, ReferralStatus  # noqa: F401
from app.models.support import Complaint, SupportTicket, ComplaintCategory, TicketStatus, TicketPriority  # noqa: F401
from app.models.marketing import MarketingCampaign, CampaignChannel, CampaignSegment, CampaignStatus  # noqa: F401
from app.models.demand import DemandPrediction  # noqa: F401
from app.models.monitoring import FailedRequestLog  # noqa: F401
