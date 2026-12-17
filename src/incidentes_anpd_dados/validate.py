"""Validação dos dados brutos (camada Bronze → Silver).

Regras (nunca quebram por dado ruim — baseline A10):
- todo arquivo do manifesto existe e tem as colunas declaradas;
- nenhum campo obrigatório é nulo ou vazio;
- ano é inteiro entre 2021 e 2026; comunicados é inteiro >= 0;
- multa_brl é número >= 0; data_decisao é YYYY-MM;
- a_verificar.csv nunca é usado como fato (quem o lê como fonte de
  número recebe erro — é um registro de pendências, não um dataset).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from urllib.parse import urlparse

import polars as pl

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW = REPO_ROOT / "data" / "raw"

OBRIGATORIOS = {
    "comunicados_anuais.csv": ["ano", "comunicados", "periodo", "fonte_id"],
    "comunicados_periodo_2026.csv": ["periodo", "comunicados", "fonte_id"],
    "decisoes_sancionadoras.csv": [
        "agente", "data_decisao", "tipo_agente", "setor",
        "infracoes", "sancao", "multa_brl", "nasceu_de_incidente", "fonte_id",
    ],
    "medidas_preventivas.csv": ["alvo", "data_medida", "medida", "fonte_id"],
    "requerimentos_titulares.csv": ["periodo", "requerimentos", "fonte_id"],
    "a_verificar.csv": ["item", "alegacao", "status", "fonte_consultada"],
    "fontes.csv": ["fonte_id", "titulo", "editor", "url", "data_publicacao", "data_acesso"],
}

DATA_DECISAO_RE = re.compile(r"^(\d{4})-(\d{2})$")
# Multa em reais, formato decimal simples do CSV (sem notação científica,
# sem inf/NaN) e teto generoso: a maior multa já aplicada soma R$ 153 mi;
# 1e308/inf/NaN são dado corrompido, não multa.
MULTA_RE = re.compile(r"^\d+(\.\d{1,2})?$")
MULTA_MAXIMA_BRL = 1_000_000_000_000.0
# URL de fonte: https com host válido, sem userinfo e sem caracteres que
# quebram atributo HTML (aspas, <, >, espaço, controle, crase, barra invertida).
_URL_CARACTERES_PROIBIDOS = re.compile(r'[\s"\'<>`\\\x00-\x1f\x7f]')
_HOSTNAME_RE = re.compile(
    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    r"(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*\.[a-z]{2,}"
)


class ErroValidacao(ValueError):
    """Dado bruto fora do contrato — o build para, nunca segue com dado ruim."""


def carregar_csv(nome: str) -> pl.DataFrame:
    if nome not in OBRIGATORIOS:
        raise ErroValidacao(f"arquivo desconhecido: {nome}")
    caminho = RAW / nome
    if not caminho.exists():
        raise ErroValidacao(f"arquivo ausente: {nome}")
    try:
        return pl.read_csv(caminho, infer_schema_length=0)
    except Exception as exc:  # dado malformado não vira crash obscuro (A10)
        raise ErroValidacao(f"{nome}: CSV malformado ou ilegível: {exc}") from exc


def validar_colunas(nome: str, df: pl.DataFrame) -> list[str]:
    erros = []
    for coluna in OBRIGATORIOS[nome]:
        if coluna not in df.columns:
            erros.append(f"{nome}: coluna obrigatória ausente: {coluna}")
    return erros


def validar_nulos(nome: str, df: pl.DataFrame) -> list[str]:
    erros = []
    for coluna in OBRIGATORIOS[nome]:
        if coluna not in df.columns:
            continue
        serie = df[coluna]
        if serie.null_count() > 0:
            erros.append(f"{nome}: coluna {coluna} tem {serie.null_count()} valor(es) nulo(s)")
        if serie.dtype == pl.String:
            vazios = serie.str.strip_chars().eq("").sum()
            if vazios:
                erros.append(f"{nome}: coluna {coluna} tem {vazios} valor(es) vazio(s)")
    return erros


def validar_comunicados_anuais(df: pl.DataFrame) -> list[str]:
    erros = []
    if len(df) == 0:
        # Frame vazio: min()/max() devolveriam None e o `None < 2021`
        # abaixo lançaria TypeError (achado ao desenhar o alvo de fuzz A46).
        return ["comunicados_anuais.csv: sem linhas"]
    anos = df["ano"].cast(pl.Int64, strict=False)
    if anos.is_null().any():
        erros.append("comunicados_anuais.csv: ano não-inteiro")
    else:
        if int(str(anos.min() or 0)) < 2021 or int(str(anos.max() or 0)) > 2026:
            erros.append("comunicados_anuais.csv: ano fora de 2021–2026")
        if anos.is_duplicated().any():
            erros.append("comunicados_anuais.csv: ano duplicado")
    valores = df["comunicados"].cast(pl.Int64, strict=False)
    if valores.is_null().any() or (valores < 0).any():
        erros.append("comunicados_anuais.csv: comunicados inválido (não-inteiro ou negativo)")
    periodos = set(df["periodo"].to_list())
    if not periodos <= {"ano fechado", "jan-set"}:
        erros.append(f"comunicados_anuais.csv: periodo inesperado: {sorted(periodos)}")
    if "2026" not in [str(a) for a in df["ano"].to_list()]:
        erros.append("comunicados_anuais.csv: falta o ano 2026")
    linha_2026 = df.filter(pl.col("ano") == "2026")
    if len(linha_2026) == 1 and linha_2026["periodo"][0] != "jan-set":
        erros.append("comunicados_anuais.csv: 2026 tem que estar marcado como parcial (jan-set)")
    return erros


def validar_decisoes(df: pl.DataFrame) -> list[str]:
    erros = []
    for valor in df["data_decisao"].to_list():
        m = DATA_DECISAO_RE.match(str(valor))
        # YYYY-MM de verdade: mês 01-12 e ano dentro da vigência da LGPD
        # até o ano do dataset ("2026-13", "9999-99", "0000-01" passavam).
        if not m or not (2018 <= int(m.group(1)) <= 2026 and 1 <= int(m.group(2)) <= 12):
            erros.append(f"decisoes_sancionadoras.csv: data_decisao inválida: {valor}")
    tipos = set(df["tipo_agente"].to_list())
    if not tipos <= {"pública", "privada"}:
        erros.append(f"decisoes_sancionadoras.csv: tipo_agente inesperado: {sorted(tipos)}")
    for valor in df["multa_brl"].to_list():
        if isinstance(valor, bool) or valor is None:
            erros.append("decisoes_sancionadoras.csv: multa_brl inválida")
            break
        if isinstance(valor, str):
            if not MULTA_RE.match(valor.strip()):
                erros.append("decisoes_sancionadoras.csv: multa_brl inválida")
                break
            numero = float(valor)
        else:
            try:
                numero = float(valor)
            except (TypeError, ValueError):
                erros.append("decisoes_sancionadoras.csv: multa_brl inválida")
                break
        if not math.isfinite(numero) or numero < 0 or numero > MULTA_MAXIMA_BRL:
            erros.append("decisoes_sancionadoras.csv: multa_brl inválida")
            break
    nasceu = set(df["nasceu_de_incidente"].to_list())
    if not nasceu <= {"sim", "não"}:
        erros.append(f"decisoes_sancionadoras.csv: nasceu_de_incidente inesperado: {sorted(nasceu)}")
    return erros


def validar_fontes(df: pl.DataFrame, usados: set[str]) -> list[str]:
    erros = []
    if df["fonte_id"].is_duplicated().any():
        erros.append("fontes.csv: fonte_id duplicado")
    declaradas = set(df["fonte_id"].to_list())
    for fonte in sorted(usados - declaradas):
        erros.append(f"fonte_id usado nos dados mas ausente em fontes.csv: {fonte}")
    for url in df["url"].to_list():
        if not _url_https_valida(str(url)):
            erros.append(f"fontes.csv: URL inválida ou fora de HTTPS: {url}")
    return erros


def _url_https_valida(url: str) -> bool:
    """HTTPS de verdade (esquema em qualquer caixa), host válido, sem
    userinfo (usuario:senha@) e sem caracteres que quebram o HTML onde
    a URL é publicada (aspas de onclick, espaço, <, >). "https://" vazio
    e "https://exa mplo.com" não são fonte."""
    if _URL_CARACTERES_PROIBIDOS.search(url):
        return False
    try:
        partes = urlparse(url)
        porta = partes.port  # ValueError se a porta não for número válido
    except ValueError:
        return False
    if partes.scheme.lower() != "https":
        return False
    if partes.username or partes.password:
        return False
    host = partes.hostname or ""
    return bool(_HOSTNAME_RE.fullmatch(host)) and (porta is None or 1 <= porta <= 65535)


def validar_tudo() -> list[str]:
    """Valida todos os arquivos brutos. Retorna a lista de erros (vazia = OK)."""
    erros: list[str] = []
    manifest_path = RAW / "manifest.json"
    if not manifest_path.exists():
        return ["manifest.json ausente em data/raw/"]
    try:
        manifesto = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return [f"manifest.json inválido: {exc}"]
    # Manifesto com tipo errado (lista, arquivos null/dict, entrada
    # string, linhas bool) é erro de validação reportado — nunca
    # AttributeError/TypeError derrubando o build sem explicação.
    if not isinstance(manifesto, dict):
        return ["manifest.json: esperado um objeto com a chave 'arquivos'"]
    arquivos = manifesto.get("arquivos", [])
    if not isinstance(arquivos, list):
        erros.append("manifest.json: 'arquivos' deve ser uma lista")
        arquivos = []
    vistos: set[str] = set()
    for entrada in arquivos:
        if not isinstance(entrada, dict):
            erros.append(f"manifest.json: entrada inválida (esperado objeto): {entrada!r}")
            continue
        nome = entrada.get("arquivo", "")
        if not isinstance(nome, str) or nome not in OBRIGATORIOS:
            erros.append(f"manifest.json: arquivo desconhecido: {nome}")
            continue
        if nome in vistos:
            erros.append(f"manifest.json: arquivo duplicado: {nome}")
            continue
        vistos.add(nome)
        linhas = entrada.get("linhas")
        if linhas is not None and (isinstance(linhas, bool) or not isinstance(linhas, int) or linhas < 0):
            erros.append(f"manifest.json: 'linhas' inválido para {nome}: {linhas!r}")
            continue
        if (RAW / nome).exists() and linhas is not None:
            df_tmp = carregar_csv(nome)
            if len(df_tmp) != linhas:
                erros.append(
                    f"{nome}: manifesto diz {linhas} linhas, arquivo tem {len(df_tmp)}"
                )
    fontes_usadas: set[str] = set()
    for nome in OBRIGATORIOS:
        try:
            df = carregar_csv(nome)
        except ErroValidacao as exc:
            erros.append(str(exc))
            continue
        erros.extend(validar_colunas(nome, df))
        erros.extend(validar_nulos(nome, df))
        if "fonte_id" in df.columns:
            fontes_usadas.update(str(v) for v in df["fonte_id"].to_list())
        # Os validadores específicos indexam colunas diretamente: só rodam
        # com o conjunto completo — a falta de coluna já foi reportada por
        # validar_colunas acima, e chamar sem ela seria crash (KeyError) em
        # vez de erro reportado (achado ao desenhar o alvo de fuzz A46).
        if nome == "comunicados_anuais.csv" and {"ano", "comunicados", "periodo"} <= set(df.columns):
            erros.extend(validar_comunicados_anuais(df))
        if nome == "decisoes_sancionadoras.csv" and {
            "data_decisao",
            "tipo_agente",
            "multa_brl",
            "nasceu_de_incidente",
        } <= set(df.columns):
            erros.extend(validar_decisoes(df))
        if nome == "fontes.csv" and {"fonte_id", "url"} <= set(df.columns):
            erros.extend(validar_fontes(df, fontes_usadas))
    return erros
