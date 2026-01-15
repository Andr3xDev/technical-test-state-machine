"""Rules engine for executing business rules."""

from src.domain.entities.order import OrderModel
from src.domain.rules.base_rule import BaseRule


class RuleEngine:
    """
    Engine that evaluates and executes business rules.

    The engine iterates through registered rules, checks if they match
    the given context, and executes them if applicable.
    """

    def __init__(self, rules: list[BaseRule] | None = None) -> None:
        """
        Initialize the rule engine.

        Args:
            rules: Optional initial list of rules
        """
        self._rules: list[BaseRule] = rules or []

    def add_rule(self, rule: BaseRule) -> None:
        """
        Add a single rule to the engine.

        Args:
            rule: The rule to add
        """
        self._rules.append(rule)

    def add_rules(self, rules: list[BaseRule]) -> None:
        """
        Add multiple rules to the engine.

        Args:
            rules: List of rules to add
        """
        self._rules.extend(rules)

    def run(self, context: OrderModel) -> list[str]:
        """
        Execute all matching rules against the given context.

        Iterates through all registered rules, checks if they match,
        and executes them if they do.

        Args:
            context: The context to evaluate rules against

        Returns:
            List of executed rule names
        """
        executed_rules: list[str] = []

        for rule in self._rules:
            if rule.matches(context):
                rule.execute(context)
                executed_rules.append(rule.__class__.__name__)

        return executed_rules

    def get_rules(self) -> list[BaseRule]:
        """Get all registered rules."""
        return self._rules.copy()

    def clear_rules(self) -> None:
        """Remove all rules from the engine."""
        self._rules.clear()
