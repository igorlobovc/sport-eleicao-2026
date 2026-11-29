"""Frente 8: voto em separado (A10, A12, A48, A50). Só dados/apuracao_urnas.csv; testes estatísticos feitos à mão (math).
Uso: python revisoes/scripts/f8_separado.py"""
import csv, math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
pz = lambda z: math.erfc(abs(z) / math.sqrt(2))          # p bicaudal da normal
pchi2_2 = lambda x: math.exp(-x / 2)                      # cauda do qui-quadrado com 2 g.l.


def urnas(ano):
    U = {}
    for r in csv.DictReader(open(RAIZ / "dados" / "apuracao_urnas.csv", encoding="utf-8")):
        if r["eleicao"] == ano and r["votos"] != "":
            k = r["candidato"].split()[1] if r["candidato"].startswith("Chapa") else ("nb" if r["candidato"] in ("Nulos", "Brancos") else r["candidato"])
            U.setdefault(int(r["urna"]), {}); U[int(r["urna"])][k] = U[int(r["urna"])].get(k, 0) + int(r["votos"])
    return U


def soma(U, us):
    t = {}
    for u in us:
        for k, v in U[u].items(): t[k] = t.get(k, 0) + v
    t["tot"] = sum(t.values()); return t


def duas_prop(a, n1, b, n2, rotulo):
    p1, p2, p = a / n1, b / n2, (a + b) / (n1 + n2)
    ep = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)); z = (p1 - p2) / ep
    ep2 = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2); d = p1 - p2
    print(f"{rotulo}: {a}/{n1} = {100*p1:.2f}%  x  {b}/{n2} = {100*p2:.2f}%  dif {100*d:+.2f} p.p.  z = {z:.3f}  p = {pz(z):.3f}  IC95% da dif [{100*(d-1.96*ep2):+.1f}; {100*(d+1.96*ep2):+.1f}]")
    return d, ep2


U = urnas("2025"); U24 = urnas("2024")
I, PL, PS, CL, CS = soma(U, (1, 2)), soma(U, range(4, 9)), soma(U, (3,)), soma(U, range(10, 19)), soma(U, (9,))
print("Blocos 2025:", dict(isentos=I, patr_lista=PL, patr_sep=PS, contr_lista=CL, contr_sep=CS))
tot = soma(U, range(1, 19)); print("Total das 18 urnas:", tot, "| A Ata traz 1.683 cédulas; 556/1685 =", round(100 * 556 / 1685, 2), "% e 556/1683 =", round(100 * 556 / 1683, 2), "%")
print("2024: separado", soma(U24, (3, 9))["tot"], "de", soma(U24, range(1, 19))["tot"], "| Contribuinte lista", soma(U24, range(10, 19))["tot"], "sep", soma(U24, (9,))["tot"], "| Patrimonial lista", soma(U24, range(4, 9))["tot"], "sep", soma(U24, (3,))["tot"])

print("\n== 1. Chapa 20 na urna 9 contra as urnas 10 a 18 (A50)")
d, ep = duas_prop(CS["20"], CS["tot"], CL["20"], CL["tot"], "sobre votantes")
vs, vl = CS["tot"] - CS["nb"], CL["tot"] - CL["nb"]
duas_prop(CS["20"], vs, CL["20"], vl, "sobre válidos ")
print(f"menor diferença que o teste detectaria com 80% de poder (alfa 5%): {100*(1.96+0.84)*ep:.1f} p.p.")
print("== Chapa 10 na urna 9 contra a lista (a composição da oposição não é a mesma)")
duas_prop(CS["10"], CS["tot"], CL["10"], CL["tot"], "Chapa 10      ")
duas_prop(CS["30"], CS["tot"], CL["30"], CL["tot"], "Chapa 30      ")
def chi3(a, b, rot):
    ks = ("20", "30", "10"); na, nb = sum(a[k] for k in ks), sum(b[k] for k in ks); x = 0
    for k in ks:
        for obs, n in ((a[k], na), (b[k], nb)):
            e = n * (a[k] + b[k]) / (na + nb); x += (obs - e) ** 2 / e
    print(f"{rot}: qui-quadrado 2x3 (três chapas) = {x:.2f}, 2 g.l., p = {pchi2_2(x):.3f}")
chi3(CS, CL, "Contribuinte, separado x lista")
print("== Patrimonial: urna 3 contra urnas 4 a 8")
duas_prop(PS["20"], PS["tot"], PL["20"], PL["tot"], "Chapa 20      ")
chi3(PS, PL, "Patrimonial, separado x lista")

print("\n== 2. Quanto voto 'dirigido' na urna 9 os dados comportam")
print("Se F dos 251 votassem y na Chapa 20 e os demais como a lista (59,2%), a parte na urna 9 subiria de 59,2% para 59,2% + F/251 x (y - 59,2%).")
sup = d + 1.96 * ep; sup1 = d + 1.645 * ep
for y in (.85, 1.0):
    print(f"  y = {int(100*y)}%: F máximo compatível = {251*sup/(y-CL['20']/CL['tot']):.0f} (IC bicaudal de 95%) ou {251*sup1/(y-CL['20']/CL['tot']):.0f} (unicaudal); estimativa pontual {251*d/(y-CL['20']/CL['tot']):.0f}")
print("  Limite: a conta supõe que a lista é o padrão limpo. Se a lista tiver a mesma mistura, a comparação nada mede.")

print("\n== 3. Decomposição do resultado de 2025 (A12, A48)")
lista = soma(U, [u for u in range(1, 19) if u not in (3, 9)]); sep = soma(U, (3, 9))
print("lista:", lista, "| separado:", sep)
for nome, b in (("lista", lista), ("separado", sep), ("total", tot)):
    print(f"  {nome}: Chapa 20 - Chapa 30 = {b['20']-b['30']:+d}; Chapa 20 - (30 + 10) = {b['20']-b['30']-b['10']:+d}; Chapa 20 com {100*b['20']/(b['20']+b['30']+b['10']):.1f}% dos válidos")
duas_prop(sep["20"], sep["20"] + sep["30"] + sep["10"], lista["20"], lista["20"] + lista["30"] + lista["10"], "Chapa 20 nos válidos, separado x lista (sem ajustar por categoria)")
print("  Padronizado por categoria: se cada urna de separado votasse como a lista da mesma categoria,")
e3, e9 = PS["tot"] * PL["20"] / PL["tot"], CS["tot"] * CL["20"] / CL["tot"]
print(f"  Chapa 20 esperada: urna 3 = {e3:.1f} (fez {PS['20']}, {PS['20']-e3:+.1f}); urna 9 = {e9:.1f} (fez {CS['20']}, {CS['20']-e9:+.1f}); soma {PS['20']+CS['20']-e3-e9:+.1f} votos")
e3o, e9o = PS["tot"] * PL["30"] / PL["tot"], CS["tot"] * CL["30"] / CL["tot"]
print(f"  Chapa 30 esperada: urna 3 = {e3o:.1f} (fez {PS['30']}); urna 9 = {e9o:.1f} (fez {CS['30']}); saldo 20-30 esperado no separado {e3+e9-e3o-e9o:+.1f}, ocorrido {sep['20']-sep['30']:+d}")
print("  Ou seja: do +56, o que vem de o separado ter só Patrimonial e Contribuinte (sem Isentos) e do volume é", round(e3 + e9 - e3o - e9o, 1), "; o resto é", round(sep['20'] - sep['30'] - (e3 + e9 - e3o - e9o), 1))
print("  Por urna de separado, Chapa 20 - Chapa 30: urna 3 =", PS["20"] - PS["30"], "; urna 9 =", CS["20"] - CS["30"])
print("  Placar sem a urna 9:", tot["20"] - CS["20"], "x", tot["30"] - CS["30"], "| sem a urna 3:", tot["20"] - PS["20"], "x", tot["30"] - PS["30"], "| sem as duas:", lista["20"], "x", lista["30"], "| nulos e brancos na lista:", lista["nb"])

print("\n== 4. Volume: 2024 contra 2025")
c24l, c24s = soma(U24, range(10, 19))["tot"], soma(U24, (9,))["tot"]; p24l, p24s = soma(U24, range(4, 9))["tot"], soma(U24, (3,))["tot"]
duas_prop(CS["tot"], CS["tot"] + CL["tot"], c24s, c24s + c24l, "Contribuinte em separado / votantes da faixa, 2025 x 2024")
duas_prop(PS["tot"], PS["tot"] + PL["tot"], p24s, p24s + p24l, "Patrimonial em separado / votantes da faixa, 2025 x 2024")
print("  Votantes por faixa, 2024 -> 2025: Contribuinte", c24l + c24s, "->", CL["tot"] + CS["tot"], "| Patrimonial", p24l + p24s, "->", PL["tot"] + PS["tot"], "| Isentos", soma(U24, (1, 2))["tot"], "->", I["tot"])
print("  Maior urna de Contribuinte da lista em 2025:", max(sum(U[u].values()) for u in range(10, 19)), "| média das nove:", round(CL["tot"] / 9, 1))
