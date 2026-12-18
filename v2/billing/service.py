from billing.models import (
    ACTIVE_PROMO_CODE,
    MIN_ORDER_PRICE,
    PROMO_CODE_BONUS,
    VAT_RATE,
    ClientType,
    OrderRequest,
    ProcessedOrder,
)
from billing.strategies import TARIFF_STRATEGIES, calculate_client_discount


class BillingService:
    def calculate_order(self, order: OrderRequest) -> ProcessedOrder:
        strategy = TARIFF_STRATEGIES[order.tariff]
        base_cost = strategy.calculate_base(order.weight, order.distance)

        discount = calculate_client_discount(order.client_type, base_cost)
        if order.promo_code == ACTIVE_PROMO_CODE:
            discount += PROMO_CODE_BONUS

        final_price = max(MIN_ORDER_PRICE, base_cost - discount)
        total_with_tax = round(final_price * (1 + VAT_RATE), 2)

        return ProcessedOrder(
            order_id=order.order_id,
            client_type=order.client_type,
            tariff=order.tariff,
            total_with_tax=total_with_tax,
        )

    def summarize(self, orders: list[ProcessedOrder]) -> dict[str, float]:
        total_revenue = round(sum(o.total_with_tax for o in orders), 2)
        vip_revenue = round(
            sum(o.total_with_tax for o in orders if o.client_type == ClientType.VIP), 2
        )
        avg_check = round(total_revenue / len(orders), 2) if orders else 0.0
        return {
            "total_revenue": total_revenue,
            "vip_revenue": vip_revenue,
            "other_revenue": round(total_revenue - vip_revenue, 2),
            "average_check": avg_check,
        }