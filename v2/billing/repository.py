from pathlib import Path
from billing.models import ClientType, OrderRequest, ProcessedOrder, TariffType


class CsvOrderRepository:
    def load_orders(self, file_path: Path) -> list[OrderRequest]:
        orders: list[OrderRequest] = []
        with file_path.open("r", encoding="utf-8") as file:
            for raw_line in file:
                line = raw_line.strip()
                if not line:
                    continue
                parts = line.split(";")
                if len(parts) < 5:
                    raise ValueError(f"Malformed CSV row: {line}")

                promo = parts[5].strip() if len(parts) > 5 and parts[5].strip() else None
                orders.append(
                    OrderRequest(
                        order_id=parts[0].strip(),
                        client_type=ClientType(parts[1].strip()),
                        weight=float(parts[2]),
                        distance=float(parts[3]),
                        tariff=TariffType(parts[4].strip()),
                        promo_code=promo,
                    )
                )
        return orders

    def save_report(
        self, file_path: Path, orders: list[ProcessedOrder], total_revenue: float
    ) -> None:
        with file_path.open("w", encoding="utf-8") as file:
            for order in orders:
                file.write(
                    f"ID: {order.order_id} | Client: {order.client_type.value} | "
                    f"Tariff: {order.tariff.value} | Sum: {order.total_with_tax:.2f}\n"
                )
            file.write(f"TOTAL REVENUE: {total_revenue:.2f}\n")