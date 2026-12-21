"""Regressao 2026-12-21: publicar docs/report/ nas Pages elevou src+docs
para 147479 bytes e o CI reprovou no passo Performance budget (A86/F65)
com budget antigo de 131392. O budget so sobe com medicao registrada
(ratchet): este teste trava a consistencia interna da config e o teto."""
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CONFIG = json.loads((RAIZ / "scripts" / "performance-budget.json").read_text(encoding="utf-8"))


def _bytes(raiz: str) -> int:
    base = RAIZ / raiz
    if not base.exists():
        return 0
    return sum(p.stat().st_size for p in base.rglob("*") if p.is_file())


def test_config_consistente_com_ratchet():
    assert sum(CONFIG["perRootBytes"].values()) == CONFIG["measuredBytes"]
    assert CONFIG["budgetBytes"] == math.ceil(CONFIG["measuredBytes"] * 1.25)


def test_arvore_atual_dentro_do_budget():
    medido = sum(_bytes(r) for r in CONFIG["roots"])
    assert medido <= CONFIG["budgetBytes"], (
        f"medido={medido} budget={CONFIG['budgetBytes']}: reduza o tamanho "
        "ou eleve o budget com nova medicao registrada (ratchet A86)"
    )
