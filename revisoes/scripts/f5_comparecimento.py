"""Frente 5: comparecimento e denominadores (A25 e modelo). Conta independente de src/modelo.py.
Lê só dados/apuracao_urnas.csv e dados/cruzamentos.json (agregados). Sem dado pessoal.
Uso: python revisoes/scripts/f5_comparecimento.py"""
import csv, json, math, itertools
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SECAO = {**{u: "I" for u in (1, 2)}, 3: "Psep", **{u: "P" for u in range(4, 9)}, 9: "Csep", **{u: "C" for u in range(10, 19)}}


def ler():
    el = {}
    for r in csv.DictReader(open(RAIZ / "dados" / "apuracao_urnas.csv", encoding="utf-8")):
        if r["votos"] == "": continue
        el.setdefault((r["eleicao"], r["data"]), {}).setdefault(int(r["urna"]), {})[r["candidato"]] = int(r["votos"])
    return el


def p_bicaudal(z): return math.erfc(abs(z) / math.sqrt(2))


def duas_prop(a, n1, b, n2):
    p1, p2, p = a / n1, b / n2, (a + b) / (n1 + n2)
    z = (p1 - p2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return p1, p2, z, p_bicaudal(z)


EL = ler()
print("== Votantes por eleição (soma das urnas, com nulos e brancos)")
for k in sorted(EL):
    print(k, sum(sum(u.values()) for u in EL[k].values()))

U25, U24 = EL[("2025", "2025-12-15")], EL[("2024", "2024-12-16")]


def bloco(U, sit_prefixo):
    b = {}
    for u, votos in U.items():
        d = b.setdefault(SECAO[u], dict(sit=0, opp=0, nb=0))
        for c, v in votos.items():
            if c in ("Nulos", "Brancos"): d["nb"] += v
            elif c.startswith(sit_prefixo): d["sit"] += v
            else: d["opp"] += v
    for d in b.values(): d["vot"] = d["sit"] + d["opp"] + d["nb"]
    return b


B25, B24 = bloco(U25, "Chapa 20"), bloco(U24, "Yuri")
print("\n== Blocos 2025", B25)
print("== Blocos 2024", B24)

A25 = dict(I=2996, P=1082, C=2084)          # dados/cruzamentos.json aptos_2025.por_faixa
CJ = json.load(open(RAIZ / "dados" / "cruzamentos.json", encoding="utf-8"))
assert {k: v for k, v in CJ["aptos_2025"]["por_faixa"].items() if k in A25} == A25
A24 = CJ["aptos_2024"]["por_faixa"]; A24U = {int(k): v for k, v in CJ["aptos_2024"]["por_urna"].items()}
FORA = dict(P=758, C=670)                    # constante de src/modelo.py (ATIVOS_FORA_LISTA_2025); não está em dados/
OF = dict(I=3324, P=1192, C=2074)

print("\n== A25: taxas 2025 só lista")
for f in "IPC": print(f, B25[f]["vot"], "/", A25[f], "=", round(100 * B25[f]["vot"] / A25[f], 2), "%")
print("== Taxas 2025 'com separado' do modelo (numerador lista+separado; denominador lista+ativos fora da lista)")
for f in "PC":
    n = B25[f]["vot"] + B25[f + "sep"]["vot"]
    print(f, n, "/", A25[f] + FORA[f], "=", round(100 * n / (A25[f] + FORA[f]), 2), "%")
print("== Comparecimento implícito dos 'ativos fora da lista' contra o da lista (teste de duas proporções)")
for f in "PC":
    p1, p2, z, p = duas_prop(B25[f + "sep"]["vot"], FORA[f], B25[f]["vot"], A25[f])
    print(f, f"separado/fora {B25[f+'sep']['vot']}/{FORA[f]} = {100*p1:.1f}%  lista {B25[f]['vot']}/{A25[f]} = {100*p2:.1f}%  razão {p1/p2:.2f}  z={z:.2f}  p={p:.2e}")
print("== Denominador que igualaria a taxa do separado à da lista (quantos aptos fora da lista seriam precisos)")
for f in "PC":
    print(f, round(B25[f + "sep"]["vot"] / (B25[f]["vot"] / A25[f])), "contra", FORA[f], "usados pelo modelo")

print("\n== Taxas 2024 por faixa (aptos do caderno de 2024)")
T24 = {}
for f in "IPC":
    n = B24[f]["vot"]; ns = n + (B24[f + "sep"]["vot"] if f != "I" else 0)
    T24[f] = ns / A24[f]
    print(f, f"lista {n}/{A24[f]} = {100*n/A24[f]:.2f}%   com separado {ns}/{A24[f]} = {100*ns/A24[f]:.2f}%")
print("== Taxa 2024 por urna (aptos por urna do caderno)")
tx = {u: sum(U24[u].values()) / A24U[u] for u in A24U}
for f, us in (("I", (1, 2)), ("P", range(4, 9)), ("C", range(10, 19))):
    v = [tx[u] for u in us]
    print(f, "min", round(100 * min(v), 1), "max", round(100 * max(v), 1), [round(100 * x, 1) for x in v])
print("== Total: votantes/aptos  2024:", round(100 * 2168 / 13535, 1), "%  2025 só lista:", round(100 * 1129 / 6163, 1), "%  2025 todas as urnas:", round(100 * 1685 / 6163, 1), "%  projeção 2026:", round(100 * 1263.4 / 6590, 1), "%")

# voto 2025 por faixa (lista + separado), como o modelo, e só lista
def voto(B, com_sep=True):
    out = {}
    for f in "IPC":
        ks = [f] + ([f + "sep"] if (com_sep and f != "I") else [])
        s = sum(B[k]["sit"] for k in ks); o = sum(B[k]["opp"] for k in ks); v = sum(B[k]["vot"] for k in ks)
        out[f] = (s / (s + o), (s + o) / v)
    return out


V = voto(B25); VL = voto(B25, False)
print("\n== Voto 2025 por faixa: parte da situação, válidos/votantes. lista+separado:", {f: (round(a, 4), round(b, 4)) for f, (a, b) in V.items()})
print("   só lista:", {f: (round(a, 4), round(b, 4)) for f, (a, b) in VL.items()})


def proj(r, V=V, aptos=OF):
    S = O = vot = 0
    for f in "IPC":
        v = aptos[f] * r[f]; val = v * V[f][1]; S += val * V[f][0]; O += val * (1 - V[f][0]); vot += v
    return vot, S, O, O - S


r_l = {f: B25[f]["vot"] / A25[f] for f in "IPC"}
r_s = dict(I=r_l["I"], P=(B25["P"]["vot"] + B25["Psep"]["vot"]) / (A25["P"] + FORA["P"]), C=(B25["C"]["vot"] + B25["Csep"]["vot"]) / (A25["C"] + FORA["C"]))
r_m = {f: (r_l[f] + r_s[f]) / 2 for f in "IPC"}
r_tot = dict(I=r_l["I"], P=(B25["P"]["vot"] + B25["Psep"]["vot"]) / A25["P"], C=(B25["C"]["vot"] + B25["Csep"]["vot"]) / A25["C"])
print("\n== Projeção na lista oficial (3.324 / 1.192 / 2.074) conforme o denominador de 2025. votantes, situação, oposição, saldo")
cen = {
    "A só lista (pos=0)": r_l, "B central do modelo (pos=0,5)": r_m, "C lista+ativos fora (pos=1)": r_s,
    "D todos os votantes de 2025 sobre a lista (separado veio de gente que a lista de 2026 já contém)": r_tot,
    "E só C com D (P fica em A)": dict(I=r_l["I"], P=r_l["P"], C=r_tot["C"]),
    "F só P com D (C fica em A)": dict(I=r_l["I"], P=r_tot["P"], C=r_l["C"]),
    "G taxas de 2024 por faixa": T24,
    "H taxa de 2024 em I e P, D em C": dict(I=T24["I"], P=T24["P"], C=r_tot["C"]),
}
for k, r in cen.items():
    v, S, O, d = proj(r)
    print(f"{k}: taxas I {100*r['I']:.1f} P {100*r['P']:.1f} C {100*r['C']:.1f} -> votantes {v:.0f}  sit {S:.0f}  opp {O:.0f}  saldo {d:+.0f}")
print("== Mesmos cenários A, B, C com o voto só das urnas da lista (sem o separado na parte da situação)")
for k in list(cen)[:3]:
    v, S, O, d = proj(cen[k], VL); print(f"{k}: saldo {d:+.0f}")

print("\n== Grade de extremos: cada faixa no mínimo ou no máximo observado (2024, 2025 lista, 2025 com separado, 2025 total sobre lista)")
ext = {f: (min(T24[f], r_l[f]), max(r_tot[f], T24[f])) for f in "IPC"}
print("faixas de taxa:", {f: (round(100 * a, 1), round(100 * b, 1)) for f, (a, b) in ext.items()})
res = []
for c in itertools.product((0, 1), repeat=3):
    r = {f: ext[f][c[i]] for i, f in enumerate("IPC")}
    v, S, O, d = proj(r); res.append((d, v, c))
    print("I,P,C =", c, f"votantes {v:.0f} saldo {d:+.0f}")
print("saldo mínimo", round(min(res)[0]), "máximo", round(max(res)[0]), "| votantes de", round(min(x[1] for x in res)), "a", round(max(x[1] for x in res)))

print("\n== Saldo por apto de cada faixa (taxa central x válidos x (1 - 2 x parte da situação))")
for f in "IPC":
    print(f, round(r_m[f] * V[f][1] * (1 - 2 * V[f][0]), 5))
print("== Voto em separado em 2026 como em 2025, nas duas urnas (o cenário do modelo só soma a urna 9)")
for nome, ks in (("só urna 9 (250 votos)", ("Csep",)), ("urnas 3 e 9 (305 + 251)", ("Psep", "Csep"))):
    ds = sum(B25[k]["sit"] - B25[k]["opp"] for k in ks)
    print(nome, "situação menos oposição:", ds, "-> saldo da oposição", round(proj(r_m)[3] - ds))
