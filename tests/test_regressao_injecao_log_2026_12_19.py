"""Regressao 19/12/2026: alerta CodeQL 2 js/log-injection.

Mensagem vinda da pagina entrava no log do CI. A sanitizacao de CR e LF
precisa ser inline canonica na origem (ao guardar a mensagem) e no log,
porque funcao auxiliar nao e reconhecida como sanitizadora.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_regressao_injecao_log_console_check():
    codigo = (ROOT / "scripts" / "console-check.mjs").read_text(encoding="utf-8")
    # Origem: as tres entradas da pagina sao sanitizadas ao guardar.
    assert codigo.count("msgs.push(") == 3
    assert codigo.count(".replace(/[\\r\\n]+/g") >= 3
    # Log (onda H3): CR/LF apagados na forma canonica /\\n|\\r/g por vazio,
    # ultima operacao antes do log (alerta #3 fechado nessa forma).
    assert codigo.count(r'.replace(/\n|\r/g, "")') >= 2
    assert "semQuebra" not in codigo
    assert 'console.log(`console-check: ${String(state).slice(0, 300)' in codigo
    assert "String(m).slice(0, 300)" in codigo
