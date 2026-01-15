"""Base rule interface for business rules engine."""

from abc import ABC, abstractmethod

from src.domain.entities.order import OrderModel


class BaseRule(ABC):
    """
    Abstract base class for business rules.

    All rules must implement matches() to determine if they apply
    and execute() to perform their action.
    """

    @abstractmethod
    def matches(self, context: OrderModel) -> bool:
        """
        Determine if this rule applies to the given context.

        Args:
            context: The context to evaluate (typically an OrderModel)

        Returns:
            True if the rule should be executed, False otherwise
        """
        pass

    @abstractmethod
    def execute(self, context: OrderModel) -> None:
        """
        Execute the rule's action on the given context.

        This method should only be called if matches() returns True.

        Args:
            context: The context to modify (typically an OrderModel)
        """
        pass
