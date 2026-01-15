"""Rule configuration for order business rules."""

from src.domain.rules.base_rule import BaseRule
from src.domain.rules.support_ticket_rule import HighValueCancellationTicketRule
from src.domain.rules.tariff_rule import InternationalTariffRule


class RuleConfiguration:
    """
    Centralized configuration for business rules.

    Separates rules into creation, calculation, and action groups.
    """

    @staticmethod
    def get_creation_rules() -> list[BaseRule]:
        """
        Get rules that should ONLY run when creating orders.

        These rules perform one-time calculations/setup that shouldn't
        be re-applied on status updates (e.g., tariff calculation).

        Returns:
            List of creation-only rules
        """
        return [
            InternationalTariffRule(),  # Only calculate taxes once
        ]

    @staticmethod
    def get_calculation_rules() -> list[BaseRule]:
        """
        Get rules that perform calculations on order updates.

        These rules can run multiple times without issues.
        Currently empty as tariff moved to creation-only.

        Returns:
            List of calculation rules for updates
        """
        return []

    @staticmethod
    def get_action_rules() -> list[BaseRule]:
        """
        Get rules that perform business actions.

        These rules should be executed AFTER saving to database
        as they trigger external actions (tickets, notifications, etc.).

        Returns:
            List of action rules
        """
        return [
            HighValueCancellationTicketRule(),
        ]
