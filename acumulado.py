import argparse
import calendar
import json
import subprocess
import sys
from pathlib import Path

from defesa import MESES

PASTA = Path(__file__).resolve().parent


def mostrar(nome, base, rael, partidas_base, partidas_rael):
    ganho = 100 * (rael / base - 1)
    reducao = 100 * (1 - partidas_rael / partidas_base)
    print(f"{nome:<10} {base/1000:9.3f} {rael/1000:9.3f} {ganho:+8.3f}% "
          f"{partidas_base:8} {partidas_rael:8} {reducao:7.2f}%".replace(".", ","))


def executar(recalcular):
    linhas = []
    for numero, mes in enumerate(MESES[:8], 1):
        if recalcular:
            print(f"[{numero}/8] Simulando {mes}...", flush=True)
            subprocess.run([sys.executable, str(PASTA / "defesa.py"), mes], check=True)
        dados = json.loads((PASTA / mes / "resumo.json").read_text(encoding="utf8"))
        minutos = calendar.monthrange(2026, numero)[1] * 1440
        if (dados["year"], dados["month"], dados["minutes"], dados["module_nominal_wp"]) != (2026, numero, minutos, 650):
            raise ValueError(f"Confira o período e o módulo de {mes}")
        if numero == 1:
            config = dados["config"]
        if dados["config"] != config:
            raise ValueError(f"Configuração diferente em {mes}")
        resultados = {r["strategy"]: r for r in dados["results"]}
        base = resultados["soltrack_backtracking"]
        rael = resultados["rael"]
        linhas.append((base["net_wh"], rael["net_wh"], base["movements"], rael["movements"]))

    print("\nJuiz de Fora | Janeiro a agosto de 2026 | NASA POWER | 650 Wp")
    print("Simulações mensais recalculadas" if recalcular else "Resumo das simulações mensais salvas")
    print("           Energia líquida (kWh)          Partidas do motor")
    print("Mês             Ref.      RAEL  Variação     Ref.     RAEL  Redução")
    for mes, linha in zip(MESES, linhas):
        mostrar("Março" if mes == "marco" else mes.capitalize(), *linha)
    print("-" * 68)
    base, rael, partidas, acionamentos = map(sum, zip(*linhas))
    mostrar("TOTAL", base, rael, partidas, acionamentos)
    print(f"Saldo de energia: {(rael-base)/1000:+.3f} kWh".replace(".", ","))
    print(f"Partidas evitadas: {partidas-acionamentos:,}".replace(",", "."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--recalcular", action="store_true", help="Executa os oito meses novamente")
    executar(parser.parse_args().recalcular)
