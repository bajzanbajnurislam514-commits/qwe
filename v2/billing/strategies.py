from abc import ABC, abstractmethod
from billing.models import ClientType, TariffType


class TariffStrategy(ABC):
    @abstractmethod
    def calculate_base(self, weight: float, distance: float) -> float:
        pass


class ExpressTariff(TariffStrategy):
    def calculate_base(self, weight: float, distance: float) -> float:
        if weight > 20:
            return 1500.0 + (weight - 20) * 85.0 + distance * 45.0
        return 1000.0 + weight * 50.0 + distance * 45.0


class StandardTariff(TariffStrategy):
    def calculate_base(self, weight: float, distance: float) -> float:
        if weight > 20:
            return 700.0 + (weight - 20) * 40.0 + distance * 20.0
        return 400.0 + weight * 25.0 + distance * 20.0


class EconomyTariff(TariffStrategy):
    def calculate_base(self, weight: float, distance: float) -> float:
        rate = 10.0 if distance > 100 else 12.0
        base = 250.0 if distance > 100 else 200.0
        return base + weight * 15.0 + distance * rate


class DroneTariff(TariffStrategy):
    MAX_WEIGHT = 5.0

    def calculate_base(self, weight: float, distance: float) -> float:
        if weight > self.MAX_WEIGHT:
            raise ValueError(f"Drone weight limit ({self.MAX_WEIGHT} kg) exceeded")
        return 2500.0 + distance * 90.0


class NightTariff(TariffStrategy):
    def calculate_base(self, weight: float, distance: float) -> float:
        return 1200.0 + weight * 60.0 + distance * 35.0


TARIFF_STRATEGIES: dict[TariffType, TariffStrategy] = {
    TariffType.EXPRESS: ExpressTariff(),
    TariffType.STANDARD: StandardTariff(),
    TariffType.ECONOMY: EconomyTariff(),
    TariffType.DRONE: DroneTariff(),
    TariffType.NIGHT: NightTariff(),
}


def calculate_client_discount(client_type: ClientType, base_cost: float) -> float:
    rules = {
        ClientType.VIP: base_cost * (0.20 if base_cost > 5000 else 0.15),
        ClientType.PARTNER: base_cost * 0.12,
        ClientType.REGULAR: base_cost * 0.05 if base_cost > 3000 else 0.0,
        ClientType.NEW: 100.0 if base_cost > 1000 else 0.0,
    }
    return rules.get(client_type, 0.0)