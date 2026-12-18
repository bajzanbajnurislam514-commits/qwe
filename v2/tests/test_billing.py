from pathlib import Path

import pytest
from billing.models import ClientType, OrderRequest, TariffType
from billing.repository import CsvOrderRepository
from billing.service import BillingService


@pytest.fixture
def service() -> BillingService:
    return BillingService()


def test_express_vip_with_promo_matches_legacy(service: BillingService) -> None:
    order = OrderRequest("ORD-1", ClientType.VIP, 10.0, 15.0, TariffType.EXPRESS, "SALE2026")
    result = service.calculate_order(order)
    # base = 1000 + 500 + 675 = 2175; discount = 326.25 + 300 = 626.25; final = 1548.75 * 1.12
    assert result.total_with_tax == 1734.60


def test_standard_heavy_weight_boundary(service: BillingService) -> None:
    order = OrderRequest("ORD-2", ClientType.REGULAR, 25.0, 50.0, TariffType.STANDARD)
    result = service.calculate_order(order)
    assert result.total_with_tax == 2128.00


def test_drone_valid_max_boundary_weight(service: BillingService) -> None:
    order = OrderRequest("ORD-3", ClientType.NEW, 5.0, 10.0, TariffType.DRONE)
    result = service.calculate_order(order)
    assert result.total_with_tax == 3696.00


def test_drone_overweight_raises_error(service: BillingService) -> None:
    order = OrderRequest("ORD-ERR", ClientType.NEW, 5.1, 10.0, TariffType.DRONE)
    with pytest.raises(ValueError, match="Drone weight limit"):
        service.calculate_order(order)


def test_economy_long_distance_tariff(service: BillingService) -> None:
    order = OrderRequest("ORD-4", ClientType.PARTNER, 5.0, 120.0, TariffType.ECONOMY)
    result = service.calculate_order(order)
    assert result.total_with_tax == 1503.04


def test_night_tariff_vip_high_discount_tier(service: BillingService) -> None:
    order = OrderRequest("ORD-5", ClientType.VIP, 50.0, 100.0, TariffType.NIGHT)
    result = service.calculate_order(order)
    assert result.total_with_tax == 6899.20


def test_min_order_price_floor(service: BillingService) -> None:
    order = OrderRequest("ORD-MIN", ClientType.NEW, 0.1, 0.1, TariffType.ECONOMY, "SALE2026")
    result = service.calculate_order(order)
    # Должен сработать порог 150.0 * 1.12 = 168.0
    assert result.total_with_tax == 168.00


@pytest.mark.parametrize("weight,distance", [(0.0, 10.0), (-5.0, 10.0), (10.0, 0.0), (10.0, -1.0)])
def test_invalid_dimensions_raise_value_error(weight: float, distance: float) -> None:
    with pytest.raises(ValueError, match="Invalid dimensions"):
        OrderRequest("BAD", ClientType.NEW, weight, distance, TariffType.STANDARD)


def test_summarize_statistics(service: BillingService) -> None:
    o1 = service.calculate_order(OrderRequest("1", ClientType.VIP, 10.0, 15.0, TariffType.EXPRESS))
    o2 = service.calculate_order(OrderRequest("2", ClientType.NEW, 3.0, 10.0, TariffType.DRONE))
    stats = service.summarize([o1, o2])
    assert stats["total_revenue"] == round(o1.total_with_tax + o2.total_with_tax, 2)
    assert stats["vip_revenue"] == o1.total_with_tax
    assert stats["average_check"] == round(stats["total_revenue"] / 2, 2)


def test_repository_roundtrip(tmp_path: Path, service: BillingService) -> None:
    csv_file = tmp_path / "orders.csv"
    report_file = tmp_path / "report.txt"
    csv_file.write_text("ORD-1;VIP;10;15;EXPRESS;SALE2026\n", encoding="utf-8")

    repo = CsvOrderRepository()
    orders = repo.load_orders(csv_file)
    processed = [service.calculate_order(o) for o in orders]
    repo.save_report(report_file, processed, processed[0].total_with_tax)

    content = report_file.read_text(encoding="utf-8")
    assert "ID: ORD-1 | Client: VIP | Tariff: EXPRESS | Sum: 1734.60" in content
    assert "TOTAL REVENUE: 1734.60" in content
