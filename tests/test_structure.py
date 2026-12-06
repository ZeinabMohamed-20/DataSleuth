"""Smoke tests that check the Phase 1 project structure."""

import importlib
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PACKAGES = [
    "datasleuth",
    "datasleuth.data_loading",
    "datasleuth.profiling",
    "datasleuth.quality_detection",
    "datasleuth.expert_system",
    "datasleuth.expert_system.knowledge_base",
    "datasleuth.expert_system.inference_engine",
    "datasleuth.decision_support",
    "datasleuth.cleaning",
    "datasleuth.database",
]

FOLDERS = ["pages", "tests", "data/samples", "assets", "reports"]


@pytest.mark.parametrize("name", PACKAGES)
def test_package_imports(name):
    importlib.import_module(name)


@pytest.mark.parametrize("folder", FOLDERS)
def test_folder_exists(folder):
    assert (PROJECT_ROOT / folder).is_dir()


def test_display_labels_are_unique_when_generated_label_exists():
    from datasleuth.ui import display_labels

    labels = display_labels(["city", "city", "city (2)", ""])
    assert labels == ["city", "city (2)", "city (2) (2)", "(no header, column 4)"]
    assert len(set(labels)) == len(labels)
