from edge_runtime.calculators.clinical_ref import ClinicalReferenceGate
from edge_runtime.calculators.food_safety import FoodPreservationValidator
from edge_runtime.calculators.pv_voltage import (
    BatteryRuntimeCalculator,
    CableVoltageDropCalculator,
    PVColdVocCalculator,
)
from edge_runtime.calculators.registry import BaseCalculator, ToolRegistry, UnitValidationError, require_quantity
from edge_runtime.calculators.water import WaterSupplyPlanner, WaterTreatmentSafetyCalculator
from edge_runtime.calculators.welding_rigging_nav import (
    NavigationGeodesyCalculator,
    RiggingLoadCalculator,
    WeldingParameterLookup,
)


def build_default_tool_registry() -> ToolRegistry:
    from edge_runtime.comms.local_comms import AntennaDimensionCalculator

    registry = ToolRegistry()
    registry.register(PVColdVocCalculator())
    registry.register(CableVoltageDropCalculator())
    registry.register(BatteryRuntimeCalculator())
    registry.register(WaterSupplyPlanner())
    registry.register(WaterTreatmentSafetyCalculator())
    registry.register(FoodPreservationValidator())
    registry.register(WeldingParameterLookup())
    registry.register(RiggingLoadCalculator())
    registry.register(NavigationGeodesyCalculator())
    registry.register(AntennaDimensionCalculator())
    return registry


__all__ = [
    "BaseCalculator",
    "BatteryRuntimeCalculator",
    "CableVoltageDropCalculator",
    "ClinicalReferenceGate",
    "FoodPreservationValidator",
    "NavigationGeodesyCalculator",
    "PVColdVocCalculator",
    "RiggingLoadCalculator",
    "ToolRegistry",
    "UnitValidationError",
    "WaterSupplyPlanner",
    "WaterTreatmentSafetyCalculator",
    "WeldingParameterLookup",
    "build_default_tool_registry",
    "require_quantity",
]
