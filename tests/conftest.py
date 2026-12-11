"""Fixtures compartilhadas dos testes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))


@pytest.fixture(scope="session")
def metricas() -> dict:
    caminho = REPO_ROOT / "data" / "processed" / "metricas.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def report_html() -> str:
    return (REPO_ROOT / "report" / "index.html").read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def dashboard_html() -> str:
    return (REPO_ROOT / "docs" / "index.html").read_text(encoding="utf-8")
