from edge_runtime.calculators.agriculture_materials import (
    AgricultureSoilCropPlanner,
    MaterialMixAndCompatibilityChecker,
    PORTUGAL_EU_CROP_CALENDAR,
)
from edge_runtime.calculators.agronomy_ipm import (
    AgronomyDiseaseAndIPMEngine,
    CROP_DISEASE_IPM_DB,
    CROP_LIFECYCLE_DB,
)
from edge_runtime.calculators.clinical_ref import ClinicalReferenceGate
from edge_runtime.calculators.day7_resilience import (
    EmergencyDCPVScavengingCalculator,
    MeatSaltingCuringAndDryingCalculator,
    MedicationRunwayAndFormulationSafetyGate,
)
from edge_runtime.calculators.diy_survival import (
    DIYSoapSaponificationCalculator,
    EVBMSSOHDiagnosticEvaluator,
    FermentationBrineAndSalineCalculator,
    SODISAndRainwaterCalculator,
)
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
from edge_runtime.calculators.micromort_risk import (
    ACTUARIAL_LIFE_TABLE_KNOTS,
    MicromortMortalityRiskCalculator,
    SURVIVAL_MICROMORT_BENCHMARKS,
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
from edge_runtime.calculators.trades_protection import (
    ConstructionMortarConcreteCalculator,
    HouseProtectionHardeningPlanner,
    MachiningTapDrillAndSpeedCalculator,
    TwoStrokeFuelAndEngineDiagCalculator,
)
from edge_runtime.calculators.water import WaterSupplyPlanner, WaterTreatmentSafetyCalculator
from edge_runtime.calculators.welding_rigging_nav import (
    NavigationGeodesyCalculator,
    RiggingLoadCalculator,
    WeldingParameterLookup,
)


def build_default_tool_registry() -> ToolRegistry:
    from edge_runtime.comms.local_comms import AntennaDimensionCalculator, LoRaMeshLinkCalculator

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
    registry.register(AgronomyDiseaseAndIPMEngine())
    registry.register(FermentationBrineAndSalineCalculator())
    registry.register(SODISAndRainwaterCalculator())
    registry.register(DIYSoapSaponificationCalculator())
    registry.register(EVBMSSOHDiagnosticEvaluator())
    registry.register(WeldingParameterLookup())
    registry.register(FastenerTorqueReference())
    registry.register(FuelConsumptionPlanner())
    registry.register(PumpHeadPowerCalculator())
    registry.register(RefrigerantPTReferenceCalculator())
    registry.register(NavigationGeodesyCalculator())
    registry.register(AntennaDimensionCalculator())
    registry.register(LoRaMeshLinkCalculator())
    registry.register(EnvironmentalExposureCalculator())
    registry.register(MaterialMixAndCompatibilityChecker())
    registry.register(RiggingLoadCalculator())
    registry.register(WorkRestFatiguePlanner())
    registry.register(ConstructionMortarConcreteCalculator())
    registry.register(HouseProtectionHardeningPlanner())
    registry.register(MachiningTapDrillAndSpeedCalculator())
    registry.register(TwoStrokeFuelAndEngineDiagCalculator())
    registry.register(MicromortMortalityRiskCalculator())
    registry.register(MeatSaltingCuringAndDryingCalculator())
    registry.register(EmergencyDCPVScavengingCalculator())
    registry.register(MedicationRunwayAndFormulationSafetyGate())
    # Backwards-compatible canonical aliases
    registry.register_alias("water_chlorination_calculator", "water_treatment_safety_check")
    registry.register_alias("food_canning_safety_validator", "food_preservation_validator")
    return registry


__all__ = [
    "AgricultureSoilCropPlanner",
    "AgronomyDiseaseAndIPMEngine",
    "BaseCalculator",
    "BatteryRuntimeCalculator",
    "CROP_DISEASE_IPM_DB",
    "CROP_LIFECYCLE_DB",
    "CableVoltageDropCalculator",
    "ClinicalReferenceGate",
    "ConstructionMortarConcreteCalculator",
    "DIYSoapSaponificationCalculator",
    "EVBMSSOHDiagnosticEvaluator",
    "EmergencyDCPVScavengingCalculator",
    "EnvironmentalExposureCalculator",
    "FastenerTorqueReference",
    "FermentationBrineAndSalineCalculator",
    "FoodPreservationValidator",
    "FoodRationNutritionPlanner",
    "FuelConsumptionPlanner",
    "HouseProtectionHardeningPlanner",
    "ISO_METRIC_FASTENERS",
    "MachiningTapDrillAndSpeedCalculator",
    "MaterialMixAndCompatibilityChecker",
    "MeatSaltingCuringAndDryingCalculator",
    "MedicationRunwayAndFormulationSafetyGate",
    "MicromortMortalityRiskCalculator",
    "NavigationGeodesyCalculator",
    "PORTUGAL_EU_CROP_CALENDAR",
    "PVColdVocCalculator",
    "PumpHeadPowerCalculator",
    "REFRIGERANT_PT_TABLES",
    "RefrigerantPTReferenceCalculator",
    "RiggingLoadCalculator",
    "SODISAndRainwaterCalculator",
    "SolarProductionEstimator",
    "ThermalHeatLossCalculator",
    "ToolRegistry",
    "TwoStrokeFuelAndEngineDiagCalculator",
    "UnitValidationError",
    "WaterSupplyPlanner",
    "WaterTreatmentSafetyCalculator",
    "WeldingParameterLookup",
    "WorkRestFatiguePlanner",
    "build_default_tool_registry",
    "require_quantity",
]
