from pathlib import Path

from billing.repository import CsvOrderRepository
from billing.service import BillingService


def run_billing(input_path: Path, output_path: Path) -> None:
    repo = CsvOrderRepository()
    service = BillingService()

    requests = repo.load_orders(input_path)
    processed = [service.calculate_order(req) for req in requests]
    stats = service.summarize(processed)

    repo.save_report(output_path, processed, stats["total_revenue"])


if __name__ == "__main__":
    try:
        run_billing(Path("orders.csv"), Path("report.txt"))
    except (OSError, ValueError) as error:
        raise SystemExit(f"Billing failed: {error}") from error
