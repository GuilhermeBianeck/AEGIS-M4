"""Shared pytest fixtures for AEGIS-M4 verification suites."""

from __future__ import annotations

from pathlib import Path

import pytest

from edge_runtime.calculators import ToolRegistry, build_default_tool_registry
from edge_runtime.diagnostics.fault_tree import FaultTreeEngine, build_seed_fault_trees
from edge_runtime.storage.db import AegisStorage
from edge_runtime.survival.scenarios import ScenarioRegistry

ROOT = Path(__file__).resolve().parent.parent
SEED_SOURCES_PATH = ROOT / "knowledge" / "source_registry" / "seed_sources.json"
SCENARIOS_PATH = ROOT / "knowledge" / "scenario_registry" / "scenarios.yaml"


@pytest.fixture()
def seeded_storage() -> AegisStorage:
    storage = AegisStorage(":memory:")
    storage.load_seed_registry(SEED_SOURCES_PATH)
    yield storage
    storage.close()


@pytest.fixture()
def tool_registry() -> ToolRegistry:
    return build_default_tool_registry()


@pytest.fixture()
def scenario_registry() -> ScenarioRegistry:
    return ScenarioRegistry(SCENARIOS_PATH)


@pytest.fixture()
def fault_tree_engine(seeded_storage: AegisStorage) -> FaultTreeEngine:
    engine = FaultTreeEngine(seeded_storage)
    for tree in build_seed_fault_trees():
        engine.register_tree(tree)
    return engine
