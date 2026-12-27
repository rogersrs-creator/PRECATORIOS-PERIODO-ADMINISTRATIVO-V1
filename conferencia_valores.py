"""
Conferência da leitura dos valores em R$ (digitados no formulário e colados da tela do sistema).

Executar na raiz do repositório:  python conferencia_valores.py
"""
import math

from fontes import para_numero
from importacao import importar_dados
from valores import para_valor

NAN = float("nan")

VALORES = {
    "150.000": 150000, "150000": 150000, "150.000,00": 150000, "R$ 150.000": 150000, "R$\xa012.500,00": 12500,
    "1.234.567": 1234567, "1.234.567,89": 1234567.89, "1,234,567.89": 1234567.89, "1,234.56": 1234.56,
    "871,04": 871.04, "871.04": 871.04, "871,4": 871.4, "0,00": 0, "0": 0, "0.125": 0.125, "1234.567": 1234.567,
    " 1 234,56 ": 1234.56, "-5,00": -5, "-R$ 1.000": -1000, "R$ -1.000": -1000, "100,": 100,
    # não dá para ler com segurança: a tela pede a correção
    "150,000": NAN, "1.23.456": NAN, "1.2345,67": NAN, "12,34,56": NAN, "1,5.000,00": NAN,
    "abc": NAN, "": NAN, "10%": NAN, "nan": NAN, "1e5": NAN, "10/05/2024": NAN,
}
# Índices: a leitura de fontes.para_numero não pode mudar
INDICES = {"1.007": 1.007, "1,0078": 1.0078, "1.97%": 1.97, "3,331881735": 3.331881735}

# Valor colado na linha "Valor Principal <valor> Data Base 01/07/2025" (NAN: a importação tem de recusar)
COLADOS = {
    "108.601,00": 108601, "150.000": 150000, "R$ 150.000": 150000, "150000": 150000, "1.234.567": 1234567,
    "1.234.567,89": 1234567.89, "1234567,89": 1234567.89, "12345,6": 12345.6, "150.000,5": 150000.5,
    "1,234.56": 1234.56, "871.04": 871.04, "R$ 1 234,56": 1234.56, "1\xa0234\xa0567,89": 1234567.89,
    ": R$ 108.601,00": 108601, "- R$ 108.601,00": 108601, "\t108.601,00\t": 108601, "108.601,00.": 108601,
    "0,00": 0, "-5,00": -5, "1% 5,00": 5,
    "150,000": NAN, "1.23.456": NAN, "": NAN,
}


def rodar():
    falhas = []

    def confere(nome, obtido, esperado):
        if not (obtido == esperado or (math.isnan(obtido) and math.isnan(esperado))):
            falhas.append(f"{nome}: leu {obtido}, esperado {esperado}")

    for texto, esperado in VALORES.items():
        confere(f"valor {texto!r}", para_valor(texto), esperado)
    for texto, esperado in INDICES.items():
        confere(f"índice {texto!r}", para_numero(texto), esperado)
    for texto, esperado in COLADOS.items():
        r = importar_dados(f"Valor Principal {texto} Data Base 01/07/2025")
        confere(f"colado {texto!r}", NAN if r["erros"] else r["principal"], esperado)

    # valor ilegível em Juros ou Selic também impede a importação; parcelas repetidas são somadas
    base = "Valor Principal 150.000 Data Base 01/07/2025\n"
    if not importar_dados(base + "Valor Selic 35,156 Data Base 01/07/2025")["erros"]:
        falhas.append("Selic ilegível foi importada")
    confere("parcelas", importar_dados(base * 2)["principal"], 300000)
    if not any("mais de um número" in a for a in importar_dados(
            "Valor Principal 100,00 200,00 Data Base 01/07/2025")["avisos"]):
        falhas.append("dois números na mesma linha não geraram aviso")

    total = len(VALORES) + len(INDICES) + len(COLADOS) + 3
    print("\n".join(falhas) or f"TODOS OS {total} CASOS CONFEREM")
    return not falhas


if __name__ == "__main__":
    raise SystemExit(0 if rodar() else 1)
