"""Frente 6: transferência de voto (premissa 9, A18, A67). Saldo da oposição como função da taxa de transferência
e do deslocamento por faixa. Conta independente de src/modelo.py (não importa o módulo).
Uso: python revisoes/scripts/f6_transferencia.py"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SECAO = {**{u: "I" for u in (1, 2)}, **{u: "P" for u in range(3, 9)}, **{u: "C" for u in range(9, 19)}}   # separado junto da faixa, como o modelo
SEP = {3: "P", 9: "C"}
A25 = dict(I=2996, P=1082, C=2084); FORA = dict(P=758, C=670); OF = dict(I=3324, P=1192, C=2074)

v = {f: dict(c10=0, c20=0, c30=0, nb=0, lista=0, sep=0) for f in "IPC"}
for r in csv.DictReader(open(RAIZ / "dados" / "apuracao_urnas.csv", encoding="utf-8")):
    if r["eleicao"] != "2025": continue
    u, n, f = int(r["urna"]), int(r["votos"]), SECAO[int(r["urna"])]
    k = "c" + r["candidato"].split()[1] if r["candidato"].startswith("Chapa") else "nb"
    v[f][k] += n; v[f]["sep" if u in SEP else "lista"] += n

tot = {k: sum(v[f][k] for f in "IPC") for k in ("c10", "c20", "c30", "nb")}
print("2025:", tot, "| oposição somada", tot["c10"] + tot["c30"], "saldo de 2025 (10+30 menos 20):", tot["c10"] + tot["c30"] - tot["c20"])

# votos esperados em 2026 por faixa e por chapa de origem, ponto central (pos = 0,5)
E = {}
for f in "IPC":
    r0 = v[f]["lista"] / A25[f]
    r1 = r0 if f == "I" else (v[f]["lista"] + v[f]["sep"]) / (A25[f] + FORA[f])
    vot = OF[f] * (r0 + r1) / 2; tv = v[f]["lista"] + v[f]["sep"]
    E[f] = {k: vot * v[f][k] / tv for k in ("c10", "c20", "c30", "nb")}
S = sum(E[f]["c20"] for f in "IPC"); O10 = sum(E[f]["c10"] for f in "IPC"); O30 = sum(E[f]["c30"] for f in "IPC")
print(f"\nProjeção central na lista oficial: situação {S:.1f}; oposição {O10+O30:.1f} (da Chapa 30 {O30:.1f}, da Chapa 10 {O10:.1f}); saldo {O10+O30-S:+.1f}")
print("Parte da Chapa 10 na oposição projetada, por faixa:", {f: round(E[f]['c10'] / (E[f]['c10'] + E[f]['c30']), 3) for f in "IPC"}, "total", round(O10 / (O10 + O30), 3))


def saldo(t10=1.0, t30=1.0, destino="abstem"):
    """t10, t30: fração do voto de 2025 de cada chapa que fica com a oposição de 2026. destino do que se perde: 'abstem' ou 'situacao'."""
    perd = (1 - t10) * O10 + (1 - t30) * O30
    return (t10 * O10 + t30 * O30) - (S + (perd if destino == "situacao" else 0))


print("\n== Saldo conforme a taxa de transferência t (mesma para os votos das duas chapas)")
print("  t    perdido se abstém   perdido vai à situação")
for t in (1, .98, .95, .931, .9, .862, .85, .8, .7):
    print(f" {t:5.3f}   {saldo(t, t):+7.1f}            {saldo(t, t, 'situacao'):+7.1f}")
print(f"Zera o saldo: t = {S/(O10+O30):.4f} (perda de {100*(1-S/(O10+O30)):.1f}%, {O10+O30-S:.0f} votos) se o perdido se abstém; "
      f"t = {(S+O10+O30)/(2*(O10+O30)):.4f} (perda de {100*(1-(S+O10+O30)/(2*(O10+O30))):.1f}%, {(O10+O30-S)/2:.0f} votos) se vai à situação")

print("\n== Só o voto da Chapa 10 de 2025 (Paulo Bivar) deixa de somar; o da Chapa 30 fica inteiro")
for t in (1, .9, .75, .5, .25, 0):
    print(f" t10={t:4.2f}   abstém {saldo(t, 1):+7.1f}   vai à situação {saldo(t, 1, 'situacao'):+7.1f}")
d = O10 + O30 - S
print(f"Zera: perda de {100*d/O10:.0f}% do voto da Chapa 10 (abstenção) ou de {100*d/(2*O10):.0f}% (migração para a situação)")
print("== Só o voto da Chapa 30 de 2025 (Severino Otávio) perde parte; o da Chapa 10 fica inteiro")
print(f"Zera: perda de {100*d/O30:.1f}% do voto da Chapa 30 (abstenção) ou de {100*d/(2*O30):.1f}% (migração)")

print("\n== Deslocamento do voto (pontos percentuais dos válidos que passam da oposição para a situação)")
val = {f: E[f]["c10"] + E[f]["c20"] + E[f]["c30"] for f in "IPC"}; V = sum(val.values())
print("válidos projetados por faixa:", {f: round(x, 1) for f, x in val.items()}, "total", round(V, 1))
print(f"comum às três faixas: cada ponto vale {2*V/100:.1f} votos de saldo; zera com {100*d/(2*V):.2f} p.p.")
for f in "IPC":
    print(f"só na faixa {f}: cada ponto vale {2*val[f]/100:.1f}; zera com {100*d/(2*val[f]):.1f} p.p.")

print("\n== Tabela: saldo(t, deslocamento comum), perdido se abstém. Linhas t; colunas deslocamento em p.p. a favor da situação")
ds = (-5, -2, 0, 2, 3.7, 5, 8)
print("   t    " + "".join(f"{x:>8}" for x in ds))
for t in (1, .95, .9, .862, .8):
    lin = []
    for x in ds:
        o = sum((E[f]["c10"] + E[f]["c30"]) - val[f] * x / 100 for f in "IPC"); s = sum(E[f]["c20"] + val[f] * x / 100 for f in "IPC")
        lin.append(t * o - s)
    print(f" {t:5.3f} " + "".join(f"{x:+8.0f}" for x in lin))

print("\n== Para comparar: quanto o voto mudou de uma eleição para a seguinte (parte do candidato da situação nos válidos, por faixa)")
import collections
def parte(ano, cand):
    a = collections.defaultdict(lambda: [0, 0])
    for r in csv.DictReader(open(RAIZ / "dados" / "apuracao_urnas.csv", encoding="utf-8")):
        if r["eleicao"] != ano or r["votos"] == "" or r["candidato"] in ("Nulos", "Brancos"): continue
        f = SECAO[int(r["urna"])]; a[f][1] += int(r["votos"])
        if r["candidato"].startswith(cand): a[f][0] += int(r["votos"])
    return {f: a[f][0] / a[f][1] for f in "IPC"}
p22, p24, p25 = parte("2022", "Yuri"), parte("2024", "Yuri"), parte("2025", "Chapa 20")
print("2022 (Yuri Romão; urnas sem seção no CSV, suposto o mesmo desenho):", {f: round(100 * x, 1) for f, x in p22.items()})
print("2024 (Yuri Romão):", {f: round(100 * x, 1) for f, x in p24.items()})
print("2025 (Chapa 20):  ", {f: round(100 * x, 1) for f, x in p25.items()})
print("mudança 2022->2024:", {f: round(100 * (p24[f] - p22[f]), 1) for f in "IPC"}, "| 2024->2025:", {f: round(100 * (p25[f] - p24[f]), 1) for f in "IPC"})
