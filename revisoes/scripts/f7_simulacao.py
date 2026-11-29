"""Frente 7: simulação (A19, A67). REIMPLEMENTAÇÃO independente da projeção e da simulação a partir de
dados/apuracao_urnas.csv; src/modelo.py é importado só no fim, sem edição, para comparar os resultados.
Uso: python revisoes/scripts/f7_simulacao.py [--sem-modelo]"""
import csv, json, math, random, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FAIXA = {**{u: "I" for u in (1, 2)}, **{u: "P" for u in range(3, 9)}, **{u: "C" for u in range(9, 19)}}
SEP = (3, 9)
A25 = dict(I=2996, P=1082, C=2084); FORA = dict(P=758, C=670)
OF = dict(I=3324, P=1192, C=2074); L0411 = dict(I=3365, P=1233, C=2180); G_OF, G_0411 = 932, 981
Phi = lambda z: .5 * math.erfc(-z / math.sqrt(2))


def urnas(ano, data=None):
    U = {}
    for r in csv.DictReader(open(RAIZ / "dados" / "apuracao_urnas.csv", encoding="utf-8")):
        if r["eleicao"] == ano and (data is None or r["data"] == data) and r["votos"] != "":
            U.setdefault(int(r["urna"]), {})[r["candidato"]] = int(r["votos"])
    return U


def resumo(U, sit, incluir_sep=True):
    """por faixa: sit, opp, nb, votantes na lista e em separado"""
    R = {f: dict(sit=0, opp=0, nb=0, lista=0, sep=0) for f in "IPC"}
    for u, vs in U.items():
        f = FAIXA[u]
        for c, n in vs.items():
            R[f]["sep" if u in SEP else "lista"] += n
            if u in SEP and not incluir_sep: continue
            if c in ("Nulos", "Brancos"): R[f]["nb"] += n
            elif c.startswith(sit): R[f]["sit"] += n
            else: R[f]["opp"] += n
    return R


R25 = resumo(urnas("2025"), "Chapa 20")
T0 = {f: R25[f]["lista"] / A25[f] for f in "IPC"}
T1 = dict(I=T0["I"], **{f: (R25[f]["lista"] + R25[f]["sep"]) / (A25[f] + FORA[f]) for f in "PC"})
PS = {f: R25[f]["sit"] / (R25[f]["sit"] + R25[f]["opp"]) for f in "IPC"}
VAL = {f: (R25[f]["sit"] + R25[f]["opp"]) / (R25[f]["sit"] + R25[f]["opp"] + R25[f]["nb"]) for f in "IPC"}


def proj(pos=.5, desloc=0.0, aptos=OF, grupo=G_OF, x=None, y=None):
    S = O = vot = 0.0
    for f in "IPC":
        r = T0[f] + pos * (T1[f] - T0[f]); s = min(1, max(0, PS[f] + desloc))
        n = aptos[f] - (grupo if f == "C" else 0)
        v = n * r; S += v * VAL[f] * s; O += v * VAL[f] * (1 - s); vot += v
        if f == "C":
            vg = grupo * (r if x is None else x); yg = s if y is None else y
            S += vg * VAL[f] * yg; O += vg * VAL[f] * (1 - yg); vot += vg
    return vot, S, O, O - S


def simular(dp, n=20000, semente=7, **kw):
    rnd = random.Random(semente); sal = []
    for _ in range(n):
        vot, S, O, _d = proj(pos=rnd.random(), desloc=rnd.gauss(0, dp), **kw)
        val = round(S + O); p = S / (S + O)
        s = round(rnd.gauss(val * p, math.sqrt(val * p * (1 - p))))
        sal.append(val - 2 * s)
    sal.sort(); q = lambda a: sal[int(a * (n - 1))]
    return sum(1 for s in sal if s > 0) / n, q(.1), q(.5), q(.9)


print("== 1. Identidade das contas na lista oficial")
for nome, p in (("só lista", 0), ("central", .5), ("com separado", 1)):
    vot, S, O, d = proj(p); print(f"{nome}: votantes {vot:.1f} situação {S:.1f} oposição {O:.1f} saldo {d:+.1f}")
vot, S, O, d0 = proj(.5)
print("listagem de 04/11, central:", [round(x, 1) for x in proj(.5, aptos=L0411, grupo=G_0411)])
vg = G_OF * (T0["C"] + T1["C"]) / 2
print(f"grupo de 932 no ponto central: comparecem {vg:.1f} ({100*vg/G_OF:.1f}%), {100*PS['C']:.1f}% na situação")
base_fora = proj(.5, x=0, y=.5)[3]
for y in (.7, .8, .9, 1.0):
    n = base_fora / (VAL["C"] * (2 * y - 1))
    print(f"virada com o grupo a {int(100*y)}% na situação: {n:.1f} votantes do grupo ({100*n/G_OF:.1f}% dos 932); contra {vg:.0f} que o ponto central já supõe")
print(f"na mesma presença do ponto central ({vg:.0f}), o saldo zera se o grupo votar {100*(.5+base_fora/(2*VAL['C']*vg)):.1f}% na situação (contra {100*PS['C']:.1f}%): "
      f"{vg*VAL['C']*(.5+base_fora/(2*VAL['C']*vg)-PS['C']):.0f} votos que mudam de lado")

print("\n== 2. Por que a projeção quase não muda com o tamanho da lista")
coef = {f: ((T0[f] + T1[f]) / 2) * VAL[f] * (1 - 2 * PS[f]) for f in "IPC"}
print("saldo por apto, por faixa:", {f: round(c, 5) for f, c in coef.items()})
tot = 0
for f in "IPC":
    dn = OF[f] - L0411[f]; tot += dn * coef[f]; print(f"  {f}: {L0411[f]} -> {OF[f]} ({dn:+d}) x {coef[f]:+.5f} = {dn*coef[f]:+.2f}")
print(f"  soma {tot:+.2f}  (04/11: {proj(.5, aptos=L0411, grupo=G_0411)[3]:+.2f}; oficial: {d0:+.2f})")
print("  saldo de 2025 com a oposição somada: +80. Reponderado pelos aptos de 2025 (2.996/1.082/2.084), pos=0:", round(proj(0, aptos=A25, grupo=0)[3], 1), "; pos=1:", round(proj(1, aptos=A25, grupo=0)[3], 1))
print("  o tamanho do grupo sem x_grupo/y_grupo não entra: saldo com grupo 0, 473, 932, 2074 =", [round(proj(.5, grupo=g)[3], 2) for g in (0, 473, 932, 2074)])
print("  lista com +10% em tudo:", round(proj(.5, aptos={f: 1.1 * OF[f] for f in OF})[3], 1), "| +200 Contribuintes:", round(proj(.5, aptos=dict(OF, C=OF['C'] + 200))[3], 1),
      "| +200 Isentos:", round(proj(.5, aptos=dict(OF, I=OF['I'] + 200))[3], 1), "| +200 Patrimoniais:", round(proj(.5, aptos=dict(OF, P=OF['P'] + 200))[3], 1))
print("  derivadas no ponto central: d saldo/d x_grupo (por ponto de comparecimento, y=59,8%) =", round((proj(.5, x=.27, y=PS['C'])[3] - proj(.5, x=.26, y=PS['C'])[3]), 2),
      "; d saldo/d y_grupo (por ponto, x=26,3%) =", round(proj(.5, x=(T0['C'] + T1['C']) / 2, y=PS['C'] + .01)[3] - d0, 2), "; d saldo/d pos (0 a 1) =", round(proj(1)[3] - proj(0)[3], 2))

print("  Isentos: o modelo não soma aos aptos de 2025 os 285 Isentos com plano ativo fora da lista (dados/cruzamentos.json: 3.217 - 2.932), como faz com P (758) e C (670).")
tI = R25["I"]["lista"] / (A25["I"] + 285)
print(f"  com eles, taxa de Isentos em pos=1: {100*tI:.2f}% em vez de {100*T0['I']:.2f}%; saldo em pos=1 cai {OF['I']*(T0['I']-tI)*VAL['I']*(1-2*PS['I']):.1f} votos (de {proj(1)[3]:.0f} para {proj(1)[3]-OF['I']*(T0['I']-tI)*VAL['I']*(1-2*PS['I']):.0f})")
print(f"  +80 de 2025 na escala de 2026: 80 x {S+O:.0f}/1670 = {80*(S+O)/1670:.0f}; o resto até +93 vem de a lista ter mais Isentos e Patrimoniais por Contribuinte que a de 2025 (I {OF['I']/A25['I']:.3f}, P {OF['P']/A25['P']:.3f}, C {OF['C']/A25['C']:.3f})")
print("\n== 3. De onde vem o desvio de 0,05: dispersão entre urnas em 2025 (parte da Chapa 20 nos válidos)")
U = urnas("2025")
for f, us in (("I", (1, 2)), ("P lista", (4, 6, 7, 8)), ("C lista", range(10, 19)), ("todas as 16 da lista", [u for u in range(1, 19) if u not in SEP]), ("as 18", range(1, 19))):
    d = [(U[u]["Chapa 20 Matheus Souto Maior"], sum(v for c, v in U[u].items() if c.startswith("Chapa"))) for u in us if sum(v for c, v in U[u].items() if c.startswith("Chapa")) > 5]
    N = sum(n for _, n in d); pb = sum(s for s, _ in d) / N
    dp_p = math.sqrt(sum(n * (s / n - pb) ** 2 for s, n in d) / N); m = sum(s / n for s, n in d) / len(d)
    dp_s = math.sqrt(sum((s / n - m) ** 2 for s, n in d) / (len(d) - 1)) if len(d) > 1 else float("nan")
    chi = sum((s - n * pb) ** 2 / (n * pb * (1 - pb)) for s, n in d)
    esperado = math.sqrt(sum(pb * (1 - pb) / n for _, n in d) / len(d))   # desvio simples esperado só do tamanho das urnas
    print(f"{f}: {len(d)} urnas, parte {100*pb:.1f}%, desvio ponderado {100*dp_p:.1f} p.p., desvio simples {100*dp_s:.1f} p.p., só de amostragem se esperariam {100*esperado:.1f} p.p.; qui-quadrado {chi:.1f} com {len(d)-1} g.l.")

print("\n== 4. Sensibilidade ao desvio (reimplementação, 20.000 sorteios) e fórmula fechada")
sd_bin = math.sqrt(4 * (S + O) * (S / (S + O)) * (O / (S + O)))
for dp in (.02, .05, .08, .12, .20, .30):
    pr, p10, p50, p90 = simular(dp); sd = math.sqrt((2 * (S + O) * dp) ** 2 + sd_bin ** 2)
    print(f"desvio {dp:.2f}: oposição à frente {100*pr:.1f}%  p10 {p10:+d} mediana {p50:+d} p90 {p90:+d}   | fórmula Phi({d0:.0f}/{sd:.0f}) = {100*Phi(d0/sd):.1f}%")
print(f"sem o ruído binomial (desvio do acaso {sd_bin:.0f} votos), 0,05 daria Phi({d0/(2*(S+O)*.05):.2f}) = {100*Phi(d0/(2*(S+O)*.05)):.1f}%")
print("desvio só de pos (uniforme), sem deslocamento:", simular(1e-9))

print("\n== 5. Validação fora da amostra com a mesma estrutura (taxa e voto por faixa do ano anterior aplicados aos aptos do ano)")
CJ = json.load(open(RAIZ / "dados" / "cruzamentos.json", encoding="utf-8")); A24 = CJ["aptos_2024"]["por_faixa"]
R24 = resumo(urnas("2024"), "Yuri"); R22 = resumo(urnas("2022"), "Yuri")
t24 = {f: (R24[f]["lista"] + R24[f]["sep"]) / A24[f] for f in "IPC"}
ps24 = {f: R24[f]["sit"] / (R24[f]["sit"] + R24[f]["opp"]) for f in "IPC"}; val24 = {f: (R24[f]["sit"] + R24[f]["opp"]) / (R24[f]["sit"] + R24[f]["opp"] + R24[f]["nb"]) for f in "IPC"}
ps22 = {f: R22[f]["sit"] / (R22[f]["sit"] + R22[f]["opp"]) for f in "IPC"}
print("a) 2024 -> 2025 (situação de 2024 = Yuri Romão; de 2025 = Chapa 20)")
vot = sum(A25[f] * t24[f] for f in "IPC"); Sx = sum(A25[f] * t24[f] * val24[f] * ps24[f] for f in "IPC"); Ox = sum(A25[f] * t24[f] * val24[f] * (1 - ps24[f]) for f in "IPC")
print(f"   previsto: votantes {vot:.0f}, situação {Sx:.0f}, oposição {Ox:.0f}, saldo da oposição {Ox-Sx:+.0f}, situação com {100*Sx/(Sx+Ox):.1f}% dos válidos")
print(f"   ocorrido: votantes 1.129 na lista e 1.685 com o separado; situação 795, oposição 875, saldo +80, situação com {100*795/1670:.1f}%")
print(f"   erro: votantes {1129-vot:+.0f} (lista) ou {1685-vot:+.0f} (total), {100*(1685-vot)/vot:+.0f}%; saldo {80-(Ox-Sx):+.0f} votos; parte da situação {100*(795/1670-Sx/(Sx+Ox)):+.1f} p.p. = {abs(795/1670-Sx/(Sx+Ox))/.05:.1f} desvios de 0,05")
print("   por faixa, comparecimento previsto x ocorrido (lista):", {f: (round(100 * t24[f], 1), round(100 * T0[f], 1)) for f in "IPC"})
print("   por faixa, parte da situação prevista x ocorrida:", {f: (round(100 * ps24[f], 1), round(100 * PS[f], 1)) for f in "IPC"})
print("b) 2022 -> 2024 (Yuri Romão nas duas; o CSV não traz seção nem aptos de 2022: só dá para testar o voto)")
Sx = sum(A24[f] * t24[f] * val24[f] * ps22[f] for f in "IPC"); Ox = sum(A24[f] * t24[f] * val24[f] * (1 - ps22[f]) for f in "IPC")
print(f"   voto de 2022 aplicado aos válidos de 2024: situação {Sx:.0f}, oposição {Ox:.0f}, saldo da situação {Sx-Ox:+.0f}; ocorrido 1.770 a 371, saldo +1.399; erro {1399-(Sx-Ox):+.0f} votos")
print(f"   parte da situação: prevista {100*Sx/(Sx+Ox):.1f}%, ocorrida {100*1770/2141:.1f}%, erro {100*(1770/2141-Sx/(Sx+Ox)):+.1f} p.p. = {abs(1770/2141-Sx/(Sx+Ox))/.05:.1f} desvios de 0,05")
print("   votantes: 2022 = 1.526; 2024 = 2.168 (+42%). Sem aptos de 2022 não há taxa.")
print("c) desvio empírico do deslocamento entre eleições seguidas (2 observações, total): ", [round(100 * x, 1) for x in (1770 / 2141 - 1463 / 1516, 795 / 1670 - 1770 / 2141)], "p.p.")
emp = math.sqrt(((1770 / 2141 - 1463 / 1516) ** 2 + (795 / 1670 - 1770 / 2141) ** 2) / 2)
print(f"   raiz da média dos quadrados: {100*emp:.1f} p.p. Com esse desvio a simulação daria Phi = {100*Phi(d0/math.sqrt((2*(S+O)*emp)**2+sd_bin**2)):.1f}%")

if "--sem-modelo" in sys.argv: sys.exit()      # a parte 6 leva alguns minutos (modelo.projetar relê o CSV a cada sorteio)
print("\n== 6. Comparação com src/modelo.py (importado sem edição)")
sys.path.insert(0, str(RAIZ / "src"))
import modelo as m
p = m.projetar(.5, **m.OFICIAL); print("modelo.projetar central oficial:", round(p["votantes"], 1), round(p["saldo"], 1), "| reimplementação:", round(proj(.5)[0], 1), round(d0, 1))
print("modelo.virada 80%:", round(m.virada(.8, **m.OFICIAL) * m.GRUPO_OFICIAL), "| modelo.simular oficial (semente 26):", {k: v for k, v in m.simular(**m.OFICIAL).items() if k.startswith(("prob", "saldo"))})
orig = m.random.gauss
for dp in (.02, .08, .12):
    class R(random.Random):
        def gauss(self, mu, sigma, _dp=dp): return super().gauss(mu, _dp if sigma == .05 else sigma)
    m.random.Random = R
    s = m.simular(**m.OFICIAL); print(f"modelo.simular com desvio {dp} (gauss de 0,05 trocado em tempo de execução):", round(100 * s["prob_oposicao_frente"], 1), "%", s["saldo_p10"], s["saldo_p50"], s["saldo_p90"])
m.random.Random = random.Random
