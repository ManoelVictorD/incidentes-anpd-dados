"""Alvo de fuzzing A46: validação de CSVs brutos da ANPD.

Os CSVs em data/raw são entrada externa (dados públicos da ANPD, fora do
controle do repo). O alvo alimenta `pl.read_csv` (o mesmo caminho de
`carregar_csv`, com infer_schema_length=0) e os validadores de
`validate.py` com bytes aleatórios, na mesma ordem do `validar_tudo`.

Exceção documentada (única aceita): ErroValidacao (ValueError) — dado fora
do contrato (fail-closed). Qualquer outra exceção é um crash e falha o
fuzzing. Os validadores só rodam quando as colunas de que precisam existem
— a falta de coluna já é erro reportado por `validar_colunas`, nunca crash.
"""

import io
import os
import sys

import atheris

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"),
)

import polars as pl  # noqa: E402

from incidentes_anpd_dados.validate import (  # noqa: E402
    OBRIGATORIOS,
    ErroValidacao,
    validar_colunas,
    validar_comunicados_anuais,
    validar_decisoes,
    validar_fontes,
    validar_nulos,
)


def TestOneInput(data: bytes) -> None:
    try:
        df = pl.read_csv(io.BytesIO(data), infer_schema_length=0)
    except Exception:
        # CSV malformado ou ilegível: o contrato é ErroValidacao no
        # carregar_csv — aqui o dado é descartado como inválido.
        return
    cols = set(df.columns)
    try:
        for nome in OBRIGATORIOS:
            validar_colunas(nome, df)
            validar_nulos(nome, df)
        if {"ano", "comunicados", "periodo"} <= cols:
            validar_comunicados_anuais(df)
        if {"data_decisao", "tipo_agente", "multa_brl", "nasceu_de_incidente"} <= cols:
            validar_decisoes(df)
        if {"fonte_id", "url"} <= cols:
            validar_fontes(df, set(df["fonte_id"].to_list()))
    except ErroValidacao:
        # ESP-17: recusa de validação é o resultado esperado do fuzz;
        # qualquer outra exceção continua derrubando o alvo.
        pass


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
