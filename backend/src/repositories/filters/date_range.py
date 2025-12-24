"""Date range filter strategy."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

from src.domain.models.order import OrderModel
from src.repositories.filters.base import OrderFilterStrategy


class DateRangeFilter(OrderFilterStrategy):
    """Filter orders by creation date range in specified timezone."""

    def __init__(
        self,
        date_from: date | None = None,
        date_to: date | None = None,
        timezone: ZoneInfo | None = None,
    ) -> None:
        """
        Initialize date range filter.

        Args:
            date_from: Minimum date (inclusive)
            date_to: Maximum date (inclusive)
            timezone: Timezone to use for date comparison (defaults to UTC)
        """
        self._date_from = date_from
        self._date_to = date_to
        self._timezone = timezone or ZoneInfo("UTC")

    def apply(self, orders: list[OrderModel]) -> list[OrderModel]:
        """Filter orders within the specified date range."""
        result = []

        for order in orders:
            # Parse ISO timestamp (UTC) and convert to target timezone
            order_datetime_utc = datetime.fromisoformat(
                order.created_at.replace("Z", "+00:00")
            )
            order_datetime_local = order_datetime_utc.astimezone(
                self._timezone)
            order_date = order_datetime_local.date()

            # Check date range
            if self._date_from and order_date < self._date_from:
                continue
            if self._date_to and order_date > self._date_to:
                continue

            result.append(order)

        return result
