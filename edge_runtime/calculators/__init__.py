from edge_runtime.calculators.agriculture_materials import (
    AgricultureSoilCropPlanner,
    MaterialMixAndCompatibilityChecker,
    PORTUGAL_EU_CROP_CALENDAR,
)
from edge_runtime.calculators.clinical_ref import ClinicalReferenceGate
from edge_runtime.calculators.food_safety import FoodPreservationValidator
from edge_runtime.calculators.mechanical_hvac_env import (
    EnvironmentalExposureCalculator,
    FastenerTorqueReference,
    FuelConsumptionPlanner,
    ISO_METRIC_FASTENERS,
    PumpHeadPowerCalculator,
    REFRIGERANT_PT_TABLES,
    RefrigerantPTReferenceCalculator,
    SolarProductionEstimator,
    WorkRestFatiguePlanner,
)
from edge_runtime.calculators.pv_voltage import (
    BatteryRuntimeCalculator,
    CableVoltageDropCalculator,
    PVColdVocCalculator,
)
from edge_runtime.calculators.registry import BaseCalculator, ToolRegistry, UnitValidationError, require_quantity
from edge_runtime.calculators.thermal_food import (
    FoodRationNutritionPlanner,
    ThermalHeatLossCalculator,
)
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
    registry.register(SolarProductionEstimator())
    registry.register(WaterSupplyPlanner())
    registry.register(WaterTreatmentSafetyCalculator())
    registry.register(ThermalHeatLossCalculator())
    registry.register(FoodRationNutritionPlanner())
    registry.register(FoodPreservationValidator())
    registry.register(AgricultureSoilCropPlanner())
    registry.register(WeldingParameterLookup())
    registry.register(FastenerTorqueReference())
    registry.register(FuelConsumptionPlanner())
    registry.register(PumpHeadPowerCalculator())
    registry.register(RefrigerantPTReferenceCalculator())
    registry.register(NavigationGeodesyCalculator())
    registry.register(AntennaDimensionCalculator())
    registry.register(EnvironmentalExposureCalculator())
    registry.register(MaterialMixAndCompatibilityChecker())
    registry.register(RiggingLoadCalculator())
    registry.register(WorkRestFatiguePlanner())
    return registry


__all__ = [
    "AgricultureSoilCropPlanner",
    "BaseCalculator",
    "BatteryRuntimeCalculator",
    "CableVoltageDropCalculator",
    "ClinicalReferenceGate",
    "EnvironmentalExposureCalculator",
    "FastenerTorqueReference",
    "FoodPreservationValidator",
    "FoodRationNutritionPlanner",
    "FuelConsumptionPlanner",
    "ISO_METRIC_FASTENERS",
    "MaterialMixAndCompatibilityChecker",
    "NavigationGeodesyCalculator",
    "PORTUGAL_EU_CROP_CALENDAR",
    "PVColdVocCalculator",
    "PumpHeadPowerCalculator",
    "REFRIGERANT_PT_TABLES",
    "RefrigerantPTReferenceCalculator",
    "RiggingLoadCalculator",
    "SolarProductionEstimator",
    "ThermalHeatLossCalculator",
    "ToolRegistry",
    "UnitValidationError",
    "WaterSupplyPlanner",
    "WaterTreatmentSafetyCalculator",
    "WeldingParameterLookup",
    "WorkRestFatiguePlanner",
    "build_default_tool_registry",
    "require_quantity",
]
