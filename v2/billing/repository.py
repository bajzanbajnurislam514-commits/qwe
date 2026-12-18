from pathlib import Path

from billing.models import ClientType, OrderRequest, ProcessedOrder, TariffType


class CsvOrderRepository:
    def load_orders(self, file_path: Path) -> list[OrderRequest]:
        orders: list[OrderRequest] = []
        with file_path.open("r", encoding="utf-8") as file:
            for line_number, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if not line:
                    continue

                parts = line.split(";")
                if len(parts) not in (5, 6):
                    raise ValueError(
                        f"Malformed CSV row at line {line_number}: "
                        f"expected 5 or 6 fields, got {len(parts)}"
                    )

                try:
                    promo = parts[5].strip() if len(parts) == 6 and parts[5].strip() else None
                    order = OrderRequest(
                        order_id=parts[0].strip(),
                        client_type=ClientType(parts[1].strip()),
                        weight=float(parts[2].strip()),
                        distance=float(parts[3].strip()),
                        tariff=TariffType(parts[4].strip()),
                        promo_code=promo,
                    )
                except ValueError as error:
                    raise ValueError(
                        f"Invalid CSV row at line {line_number}: {error}"
                    ) from error

                orders.append(order)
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
