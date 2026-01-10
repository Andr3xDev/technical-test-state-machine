"""Query schemas for order filtering and search."""

from __future__ import annotations

from datetime import date
from enum import Enum

from pydantic import BaseModel, Field, model_validator

from src.domain.enums import OrderStatus


class SortOrder(str, Enum):
    """Sort direction for results."""

    ASC = "asc"
    DESC = "desc"


class OrderFilters(BaseModel):
    """
    Query filters for order search with FastAPI integration.

    Provides comprehensive filtering, sorting, and pagination options for order queries.
    All filters are optional and can be combined for refined searches.
    """

    order_id_contains: str | None = Field(
        default=None,
        description="Partial order ID match",
        min_length=1,
    )
    status: OrderStatus | None = Field(
        default=None,
        description="Filter by order status",
    )
    date_from: str | None = Field(
        default=None,
        description="Start date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )
    date_to: str | None = Field(
        default=None,
        description="End date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )
    sort_by_date: SortOrder = Field(
        default=SortOrder.DESC,
        description="Date sort direction",
    )
    limit: int = Field(
        default=50,
        ge=1,
        le=100,
        description="Maximum results",
    )
    offset: int = Field(
        default=0,
        ge=0,
        description="Number of results to skip",
    )

    @model_validator(mode="after")
    def parse_dates(self) -> OrderFilters:
        """Convert string dates to date objects for internal processing."""
        self._parsed_date_from: date | None = (
            date.fromisoformat(self.date_from) if self.date_from else None
        )
        self._parsed_date_to: date | None = (
            date.fromisoformat(self.date_to) if self.date_to else None
        )
        return self

    def get_date_from(self) -> date | None:
        """Get parsed start date."""
        return getattr(self, "_parsed_date_from", None)

    def get_date_to(self) -> date | None:
        """Get parsed end date."""
        return getattr(self, "_parsed_date_to", None)
