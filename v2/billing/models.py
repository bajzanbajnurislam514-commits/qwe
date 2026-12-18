from dataclasses import dataclass
from enum import Enum
from math import isfinite

VAT_RATE: float = 0.12
MIN_ORDER_PRICE: float = 150.0
PROMO_CODE_BONUS: float = 300.0
ACTIVE_PROMO_CODE: str = "SALE2026"


class TariffType(str, Enum):
    EXPRESS = "EXPRESS"
    STANDARD = "STANDARD"
    ECONOMY = "ECONOMY"
    DRONE = "DRONE"
    NIGHT = "NIGHT"


class ClientType(str, Enum):
    VIP = "VIP"
    PARTNER = "PARTNER"
    REGULAR = "REGULAR"
    NEW = "NEW"


@dataclass(frozen=True)
class OrderRequest:
    order_id: str
    client_type: ClientType
    weight: float
    distance: float
    tariff: TariffType
    promo_code: str | None = None

    def __post_init__(self) -> None:
        if not self.order_id.strip():
            raise ValueError("Order ID must not be empty")

        dimensions = (self.weight, self.distance)
        if any(not isfinite(value) or value <= 0 for value in dimensions):
            raise ValueError(
                f"Invalid dimensions for order {self.order_id}: "
                "weight and distance must be finite and positive"
            )


@dataclass(frozen=True)
class ProcessedOrder:
    order_id: str
    client_type: ClientType
    tariff: TariffType
    total_with_tax: float
