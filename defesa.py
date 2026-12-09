import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from algoritmo_tcc import modelo as rael


def demonstrar():
    config = rael.Config(area_m2=3.25, efficiency=0.20)
    hora = datetime(2026, 3, 20, 13, tzinfo=timezone.utc)
    sol = rael.solar_position(hora, config)
    dados = rael.Weather(hora, 700, 100, 700 * sol.up + 100)
    print("Juiz de Fora | 650 Wp | 20/03/2026 13h UTC | início em 0°")
    print("Três casos independentes com irradiância simulada")
    for caso, clima, comunicacao in [
        ("Dados válidos", dados, True),
        ("Sem irradiância", None, True),
        ("Falha de comunicação", dados, False),
    ]:
        resposta = rael.decide(hora, 0, clima, config, communication_ok=comunicacao)
        print(f"\n{caso}  ->  {resposta.mode}")
        print(f"Destino: {resposta.target_deg:.2f}° | Mover: {'sim' if resposta.move else 'não'}")
        if resposta.mode == "ENERGY_MOVE":
            print(f"Ganho líquido previsto: {resposta.predicted_gain_wh:.3f} Wh")


MESES = "janeiro fevereiro marco abril maio junho julho agosto".split()


def simular_mes(mes):
    from calendar import monthrange
    from contextlib import redirect_stdout
    import simular_mensal

    numero = MESES.index(mes) + 1
    pasta = Path(__file__).resolve().parent / mes
    fonte = pasta / "nasa.json"
    periodo = ("Março" if mes == "marco" else mes.capitalize()) + " de 2026"
    dias = monthrange(2026, numero)[1]
    ciclos = f"{dias * 1440:,}".replace(",", ".")
    inicio = perf_counter()
    print(f"{periodo} | NASA POWER | {ciclos} ciclos por política", flush=True)
    print("Calculando o mês completo. Aguarde...", flush=True)
    with (pasta / "execucao.txt").open("w", encoding="utf8") as log:
        with redirect_stdout(log):
            if mes == "agosto":
                from agosto import simular_agosto_650W
                simular_agosto_650W.run()
            elif mes == "julho":
                from julho import simular_julho_650W
                simular_julho_650W.run()
            else:
                simular_mensal.run(numero, fonte, dias)
    resultados = json.loads((pasta / "resumo.json").read_text(encoding="utf8"))["results"]
    for linha in resultados:
        print(f"{linha['strategy']}: {linha['net_wh']/1000:.3f} kWh líquidos | {linha['movements']} partidas")
    base, rael_mes = resultados
    print(f"Variação de energia: {100*(rael_mes['net_wh']/base['net_wh']-1):+.3f}%")
    print(f"Redução de partidas: {100*(1-rael_mes['movements']/base['movements']):.2f}%")
    print(f"Tempo: {perf_counter()-inicio:.1f} segundos")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        demonstrar()
    else:
        mes = sys.argv[1].lower().replace("ç", "c")
        if len(sys.argv) != 2 or mes not in MESES:
            sys.exit("Escolha um mês: " + ", ".join(MESES))
        simular_mes(mes)
