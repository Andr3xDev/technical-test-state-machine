"""DynamoDB implementation of Order Repository."""

from __future__ import annotations

import builtins
import logging
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from src.core.config import Settings
from src.domain.exceptions.order_exceptions import (
    OrderNotFoundError,
    RepositoryError,
)
from src.domain.models.order import OrderModel
from src.domain.schemas.filter_dto import OrderFilters, SortOrder
from src.repositories.filters import (
    DateRangeFilter,
    OrderFilterStrategy,
    OrderIdFilter,
    StatusFilter,
)
from src.repositories.order_repository import IOrderRepository

if TYPE_CHECKING:
    from mypy_boto3_dynamodb.service_resource import Table

logger = logging.getLogger(__name__)


class DynamoDBOrderRepository(IOrderRepository):
    """DynamoDB implementation of order persistence."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._table = self._get_table()
        self._timezone = ZoneInfo(settings.TIMEZONE)

    def _get_table(self) -> Table:
        """Initialize DynamoDB table connection."""
        try:
            config: dict[str, Any] = {"region_name": self._settings.AWS_REGION}

            if self._settings.AWS_ACCESS_KEY_ID:
                config["aws_access_key_id"] = self._settings.AWS_ACCESS_KEY_ID
            if self._settings.AWS_SECRET_ACCESS_KEY:
                config["aws_secret_access_key"] = self._settings.AWS_SECRET_ACCESS_KEY
            if self._settings.AWS_SESSION_TOKEN:
                config["aws_session_token"] = self._settings.AWS_SESSION_TOKEN

            dynamodb = boto3.resource("dynamodb", **config)

            if dynamodb is None:
                raise RepositoryError(
                    operation="init_dynamodb",
                    reason="Failed to create DynamoDB resource",
                )

            table = dynamodb.Table(self._settings.TABLE_NAME)
            table.load()  # Validate table exists

            return table

        except ClientError as exc:
            error_code = exc.response["Error"]["Code"]
            raise RepositoryError(
                operation="init_dynamodb",
                reason=f"DynamoDB error: {error_code}",
            ) from exc

    def create(self, order: OrderModel) -> OrderModel:
        try:
            item = order.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order
        except ClientError as exc:
            raise RepositoryError(
                operation="create_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def get_by_id(self, order_id: str) -> OrderModel:
        try:
            response = self._table.get_item(
                Key={"pk": f"ORDER#{order_id}", "sk": "METADATA"}
            )

            if "Item" not in response:
                raise OrderNotFoundError(order_id)

            return OrderModel(**response["Item"])

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="get_order",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def list(
        self,
        filters: OrderFilters | None = None,
        last_evaluated_key: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        List orders with optional filtering and pagination.

        Applies filters for order ID, statuses, date range, and sorting.
        All filtering is done in-memory after scan due to DynamoDB limitations.
        """
        try:
            # Use default filters if none provided
            if filters is None:
                filters = OrderFilters()

            # Build scan parameters
            params: dict[str, Any] = {
                "Limit": filters.limit,
                "FilterExpression": Key("sk").eq("METADATA"),
            }

            if last_evaluated_key:
                params["ExclusiveStartKey"] = last_evaluated_key

            # Execute scan
            response = self._table.scan(**params)
            orders: builtins.list[OrderModel] = [
                OrderModel(**item) for item in response.get("Items", [])
            ]

            # Apply filters in-memory
            filtered_orders: builtins.list[OrderModel] = self._apply_filters(
                orders, filters)

            # Apply sorting
            filtered_orders = self._apply_sorting(
                filtered_orders, filters.sort_by_date
            )

            # Build result
            result: dict[str, Any] = {"items": filtered_orders}
            if "LastEvaluatedKey" in response:
                result["last_evaluated_key"] = response["LastEvaluatedKey"]

            return result

        except ClientError as exc:
            raise RepositoryError(
                operation="list_orders",
                reason=exc.response["Error"]["Code"],
            ) from exc

    def _apply_filters(
        self, orders: builtins.list[OrderModel], filters: OrderFilters
    ) -> builtins.list[OrderModel]:
        """Apply filter criteria to orders list using Strategy Pattern."""
        filtered_orders = orders
        strategies: builtins.list[OrderFilterStrategy] = []

        # Build filter strategies based on provided criteria
        if filters.order_id_contains:
            strategies.append(OrderIdFilter(filters.order_id_contains))

        if filters.status:
            strategies.append(StatusFilter(filters.status))

        if filters.date_from or filters.date_to:
            strategies.append(
                DateRangeFilter(
                    date_from=filters.get_date_from(),
                    date_to=filters.get_date_to(),
                    timezone=self._timezone,
                )
            )

        # Apply all filter strategies sequentially
        for strategy in strategies:
            filtered_orders = strategy.apply(filtered_orders)

        return filtered_orders

    def _apply_sorting(
        self, orders: builtins.list[OrderModel], sort_order: SortOrder
    ) -> builtins.list[OrderModel]:
        """Sort orders by creation date."""
        reverse = sort_order == SortOrder.DESC
        return sorted(
            orders,
            key=lambda order: order.created_at,
            reverse=reverse,
        )

    def update(self, order: OrderModel) -> OrderModel:
        """Update an existing order in DynamoDB."""
        try:
            # First verify the order exists
            self.get_by_id(order.order_id)

            # Update the order
            item = order.model_dump(by_alias=True)
            self._table.put_item(Item=item)
            return order

        except OrderNotFoundError:
            raise
        except ClientError as exc:
            raise RepositoryError(
                operation="update_order",
                reason=exc.response["Error"]["Code"],
            ) from exc
