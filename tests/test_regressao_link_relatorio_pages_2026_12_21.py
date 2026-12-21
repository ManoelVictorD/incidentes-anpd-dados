"""Regressao 2026-12-21: link do relatorio nas Pages apontava para
../report/index.html, fora do artefato docs/ publicado, e respondia 404
ao vivo (detector F95 da auditoria especializada). O relatorio agora vive
tambem em docs/report/ e o link e relativo ao artefato."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_link_relatorio_dentro_do_artefato_pages():
    html = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    assert 'href="report/index.html"' in html
    assert "../report/index.html" not in html


def test_relatorio_publicado_existe_e_igual_ao_da_raiz():
    publicado = (RAIZ / "docs" / "report" / "index.html").read_text(encoding="utf-8")
    original = (RAIZ / "report" / "index.html").read_text(encoding="utf-8")
    assert publicado == original
    assert (RAIZ / "docs" / "report" / "a11y-elevacao.css").exists()
