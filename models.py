"""
Data models for the highway vignette ordering tool.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class Country(Enum):
    """Supported countries for vignette ordering."""
    BULGARIA = "bulgaria"
    SWITZERLAND = "switzerland"


class VignetteType(Enum):
    """Types of vignettes available."""
    ANNUAL = "annual"
    MONTHLY = "monthly"
    WEEKLY = "weekly"
    DAILY = "daily"


class VehicleCategory(Enum):
    """Vehicle categories for vignette purchase."""
    CAR = "car"
    MOTORCYCLE = "motorcycle"
    TRUCK = "truck"
    BUS = "bus"


class OrderStatus(Enum):
    """Status of the vignette order."""
    PENDING = "pending"
    PAYMENT_REQUIRED = "payment_required"
    PAID = "paid"
    ACTIVE = "active"
    FAILED = "failed"


@dataclass
class VignetteOrder:
    """Data class representing a vignette order."""
    country: Country
    vehicle_plate: str
    start_date: datetime
    vignette_type: VignetteType
    vehicle_category: VehicleCategory
    customer_email: str
    order_id: Optional[str] = None
    payment_gateway_url: Optional[str] = None
    status: OrderStatus = OrderStatus.PENDING
    error_message: Optional[str] = None


@dataclass
class OrderResult:
    """Result of a vignette order operation."""
    success: bool
    order: VignetteOrder
    message: str
    payment_url: Optional[str] = None
