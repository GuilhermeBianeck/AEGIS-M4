"""Typed Deterministic Calculator Framework & Pint Dimensional Validation (Law 3)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Any

import pint

from schemas.engineering.models import CalcStatus, CalculationResult, CalculatorMetadata
from schemas.evidence.models import UncertaintyClass
from schemas.safety.models import SafetyClassification

UREG = pint.UnitRegistry()


class UnitValidationError(ValueError):
    """Raised when an input is missing a unit, uses an incompatible dimension, or is out of bounds."""


def require_quantity(
    raw_value: Any,
    name: str,
    target_unit: str,
    min_val: float | None = None,
    max_val: float | None = None,
) -> Decimal:
    """Strictly parse a `(value, unit)` dict or `'12.5 V'` string using Pint.

    Bare numbers without explicit units are REJECTED per Section 7 (Mandatory Tool Rejection).
    """
    if raw_value is None:
        raise UnitValidationError(f"Missing required parameter '{name}' (must include explicit unit).")

    if isinstance(raw_value, (int, float, Decimal)):
        raise UnitValidationError(
            f"Missing unit for '{name}': received bare number {raw_value}. Explicit unit is mandatory (Law 3)."
        )

    try:
        if isinstance(raw_value, dict):
            if "value" not in raw_value or "unit" not in raw_value or not raw_value["unit"]:
                raise UnitValidationError(
                    f"Parameter '{name}' dict must provide both 'value' and non-empty 'unit'."
                )
            qty = UREG.Quantity(float(raw_value["value"]), str(raw_value["unit"]))
        elif isinstance(raw_value, str):
            stripped = raw_value.strip()
            # Reject bare numeric strings without units
            try:
                float(stripped)
                raise UnitValidationError(
                    f"Missing unit for '{name}': '{raw_value}' has no unit. Explicit unit is mandatory."
                )
            except ValueError:
                pass
            qty = UREG.Quantity(stripped)
            if qty.dimensionless and target_unit not in ("dimensionless", "percent", "%"):
                raise UnitValidationError(f"Parameter '{name}' lacks a valid physical unit.")
        else:
            raise UnitValidationError(f"Unsupported input format for '{name}': {type(raw_value).__name__}")

        converted = qty.to(target_unit)
        val = float(converted.magnitude)
    except UnitValidationError:
        raise
    except Exception as exc:
        raise UnitValidationError(
            f"Invalid unit or dimension for '{name}' (expected compatible with '{target_unit}'): {exc}"
        ) from exc

    if min_val is not None and val < min_val:
        raise UnitValidationError(
            f"Parameter '{name}' out of operating range: {val:.4g} {target_unit} < min {min_val} {target_unit}."
        )
    if max_val is not None and val > max_val:
        raise UnitValidationError(
            f"Parameter '{name}' out of operating range: {val:.4g} {target_unit} > max {max_val} {target_unit}."
        )

    return Decimal(str(round(val, 8)))


class BaseCalculator(ABC):
    """Abstract base for all deterministic AEGIS-M4 calculators."""

    metadata: CalculatorMetadata

    @abstractmethod
    def calculate(self, inputs: dict[str, Any]) -> CalculationResult:
        """Execute deterministic validation and computation."""

    def reject(
        self,
        reason: str,
        classification: SafetyClassification = SafetyClassification.RED,
        warnings: list[str] | None = None,
        inputs_normalized: dict[str, Any] | None = None,
    ) -> CalculationResult:
        return CalculationResult(
            tool_id=self.metadata.tool_id,
            tool_version=self.metadata.version,
            status=CalcStatus.REJECTED,
            safety_classification=classification,
            inputs_normalized=inputs_normalized or {},
            outputs={},
            source_equations=self.metadata.source_equations,
            assumptions=self.metadata.assumptions,
            uncertainty=self.metadata.uncertainty_notes,
            preconditions=self.metadata.preconditions,
            contraindications=self.metadata.contraindications,
            required_verification_measurements=self.metadata.required_verification_measurements,
            warnings=warnings or [reason],
            rejection_reason=reason,
            uncertainty_class=UncertaintyClass.OFFICIAL_PROCEDURE,
        )


class ToolRegistry:
    """Central typed registry for deterministic tools & calculators."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseCalculator] = {}
        self._aliases: dict[str, str] = {}

    def register(self, calc: BaseCalculator) -> None:
        tool_id = calc.metadata.tool_id
        if tool_id in self._tools:
            raise ValueError(f"Duplicate tool_id registration: {tool_id}")
        self._tools[tool_id] = calc

    def register_alias(self, alias_id: str, canonical_tool_id: str) -> None:
        if canonical_tool_id not in self._tools:
            raise KeyError(f"Cannot alias '{alias_id}' to unknown tool_id: {canonical_tool_id}")
        self._aliases[alias_id] = canonical_tool_id

    def get(self, tool_id: str) -> BaseCalculator:
        resolved = self._aliases.get(tool_id, tool_id)
        if resolved not in self._tools:
            raise KeyError(f"Unknown deterministic tool_id: {tool_id}")
        return self._tools[resolved]

    def list_metadata(self) -> list[CalculatorMetadata]:
        return [t.metadata for t in self._tools.values()]

    def execute(self, tool_id: str, inputs: dict[str, Any]) -> CalculationResult:
        return self.get(tool_id).calculate(inputs)
