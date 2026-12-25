"""
Data Quality validation engine for JG360-Tech-Solution.

Executes the registered data quality rules against a pandas DataFrame
and produces a structured validation result.
"""

from dataclasses import dataclass
from typing import Callable

import pandas as pd

from src.quality import rules


@dataclass(frozen=True)
class QualityRule:
    """Definition of a data quality rule."""

    rule_id: str
    name: str
    function: Callable[[pd.DataFrame], pd.Series]
    critical: bool = False


QUALITY_RULES = (
    QualityRule(
        rule_id="DQ-001",
        name="transaction_id_not_null",
        function=rules.transaction_id_not_null,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-002",
        name="transaction_id_positive",
        function=rules.transaction_id_positive,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-003",
        name="transaction_id_unique",
        function=rules.transaction_id_unique,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-004",
        name="date_valid",
        function=rules.date_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-005",
        name="client_id_valid",
        function=rules.client_id_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-006",
        name="amount_valid",
        function=rules.amount_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-007",
        name="amount_non_negative",
        function=rules.amount_non_negative,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-008",
        name="commission_non_negative",
        function=rules.commission_non_negative,
        critical=False,
    ),
    QualityRule(
        rule_id="DQ-009",
        name="transaction_type_valid",
        function=rules.transaction_type_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-010",
        name="channel_valid",
        function=rules.channel_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-011",
        name="status_valid",
        function=rules.status_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-012",
        name="province_valid",
        function=rules.province_valid,
        critical=True,
    ),
    QualityRule(
        rule_id="DQ-013",
        name="payment_method_valid",
        function=rules.payment_method_valid,
        critical=False,
    ),
    QualityRule(
        rule_id="DQ-014",
        name="amount_range_valid",
        function=rules.amount_range_valid,
        critical=False,
    ),
    QualityRule(
        rule_id="DQ-015",
        name="commission_percentage_valid",
        function=rules.commission_percentage_valid,
        critical=False,
    ),
    QualityRule(
        rule_id="DQ-016",
        name="high_value_transaction_consistent",
        function=rules.high_value_transaction_consistent,
        critical=True,
    ),
)


class DataQualityValidator:
    """Execute data quality rules against a DataFrame."""

    def __init__(self, quality_rules: tuple[QualityRule, ...] = QUALITY_RULES):
        self.quality_rules = quality_rules

    def validate(self, df: pd.DataFrame) -> dict:
        """
        Execute every registered rule.

        Returns:
            Structured validation result containing rule-level metrics
            and overall pipeline status.
        """
        results = []
        critical_failures = 0
        invalid = pd.Series(False, index=df.index)

        for rule in self.quality_rules:
            try:
                result = rule.function(df)

                if not isinstance(result, pd.Series):
                    raise TypeError(
                        f"Rule '{rule.name}' must return pandas.Series"
                    )

                if len(result) != len(df):
                    raise ValueError(
                        f"Rule '{rule.name}' returned an invalid number "
                        "of records"
                    )

                if not result.index.equals(df.index):
                    raise ValueError('Rule index does not match dataset')
                passed = result.fillna(False).astype(bool)
                invalid |= ~passed
                passed_records = int(passed.sum())
                failed_records = len(df) - passed_records
                pass_rate = (
                    (passed_records / len(df)) * 100
                    if len(df)
                    else 0.0
                )

                if failed_records > 0 and rule.critical:
                    critical_failures += 1

                results.append(
                    {
                        "rule_id": rule.rule_id,
                        "rule": rule.name,
                        "status": "PASS" if failed_records == 0 else "FAIL",
                        "critical": rule.critical,
                        "total_records": len(df),
                        "passed_records": passed_records,
                        "failed_records": failed_records,
                        "pass_rate": round(pass_rate, 2),
                    }
                )

            except Exception as exc:
                invalid[:] = True
                if rule.critical:
                    critical_failures += 1

                results.append(
                    {
                        "rule_id": rule.rule_id,
                        "rule": rule.name,
                        "status": "FAIL",
                        "critical": rule.critical,
                        "total_records": len(df),
                        "passed_records": 0,
                        "failed_records": len(df),
                        "pass_rate": 0.0,
                        "error": str(exc),
                    }
                )

        failed_rules = sum(
            1 for rule in results if rule["status"] == "FAIL"
        )

        return {
            "total_records": len(df),
            "invalid_records": int(invalid.sum()),
            "total_rules": len(results),
            "failed_rules": failed_rules,
            "critical_failures": critical_failures,
            "rules": results,
        }


def validate_dataframe(df: pd.DataFrame) -> dict:
    """Convenience function for validating a DataFrame."""
    validator = DataQualityValidator()
    return validator.validate(df)
