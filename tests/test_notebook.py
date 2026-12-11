"""Testes do notebook — execução limpa do zero, sem erro."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import nbformat

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = REPO_ROOT / "notebooks" / "analise-incidentes-anpd.ipynb"


def test_notebook_existe_e_tem_celulas():
    assert NOTEBOOK.exists()
    nb = nbformat.read(str(NOTEBOOK), as_version=4)
    assert len(nb.cells) >= 10
    assert nb.metadata.kernelspec.name == "python3"


def test_notebook_executado_sem_erro():
    nb = nbformat.read(str(NOTEBOOK), as_version=4)
    for i, celula in enumerate(nb.cells):
        if celula.cell_type != "code":
            continue
        for saida in celula.get("outputs", []):
            assert saida.get("output_type") != "error", f"célula {i}: {saida.get('ename')}: {saida.get('evalue')}"
        assert celula.get("execution_count"), f"célula {i} não foi executada"


def test_notebook_executa_do_zero():
    proc = subprocess.run(
        [
            sys.executable, "-m", "jupyter", "nbconvert",
            "--to", "notebook", "--execute",
            "--output", "analise-incidentes-anpd.exec.ipynb",
            "--output-dir", "/tmp",
            str(NOTEBOOK),
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    executado = nbformat.read("/tmp/analise-incidentes-anpd.exec.ipynb", as_version=4)
    erros = [
        (i, s.get("ename"), s.get("evalue"))
        for i, c in enumerate(executado.cells)
        for s in c.get("outputs", [])
        if s.get("output_type") == "error"
    ]
    assert not erros, f"erros na execução do zero: {erros}"


def test_notebook_confere_numeros_publicados():
    texto = NOTEBOOK.read_text(encoding="utf-8")
    nb = json.loads(texto)
    saidas = " ".join(
        "".join(o.get("text", []))
        for c in nb["cells"]
        for o in c.get("outputs", [])
        if o.get("output_type") == "stream"
    )
    assert "112.37%" in saidas
    assert "31.78%" in saidas
    assert "divergência: 3 comunicados" in saidas
