"""Regressão (21/12/2026, auditoria quíntupla frente E3): o scan
agendado do TruffleHog (histórico completo, run 50791898314) reprovou
com 1 achado unverified de URI placeholder com userinfo em fixture
antigo (verified=0, host de exemplo). O literal já tinha saído do HEAD;
esta trava barra a reincidência: nenhuma URI com usuário e senha
literais em um único literal nos arquivos de texto do repo. Fixture
novo monta em pedaços, nunca o literal inteiro.
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Padrão montado em pedaços para o próprio teste não conter o literal.
URI_USERINFO_LITERAL = re.compile(
    r"[a-zA-Z][a-zA-Z0-9+.-]*:" + r"//[^\s\"'{}:]+:[^\s\"'{}@]+@"
)

IGNORAR_DIRS = {".git", "node_modules", "__pycache__", "visual-baselines"}
EXTENSOES = {".py", ".js", ".ts", ".mjs", ".json", ".md", ".yml", ".yaml",
             ".toml", ".html", ".css", ".txt", ".sh", ".cfg", ".ini"}


def test_padrao_pega_literal_antigo_e_ignora_montado_em_pedacos():
    antigo = "https:" + "//usuario:senha@" + "exemplo.com/caminho"
    em_pedacos = '"https://" + "usuario:{}@exemplo.com"'
    assert URI_USERINFO_LITERAL.search(antigo)
    assert not URI_USERINFO_LITERAL.search(em_pedacos)


def test_nenhum_arquivo_de_texto_traz_uri_userinfo_literal_no_head():
    ofensores = []
    for caminho in RAIZ.rglob("*"):
        if not caminho.is_file() or caminho.suffix not in EXTENSOES:
            continue
        if any(parte in IGNORAR_DIRS for parte in caminho.parts):
            continue
        if caminho.name == ".trufflehog-exclude.txt":
            continue
        try:
            texto = caminho.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            continue
        if URI_USERINFO_LITERAL.search(texto):
            ofensores.append(str(caminho.relative_to(RAIZ)))
    assert ofensores == []
