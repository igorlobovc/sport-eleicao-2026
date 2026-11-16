"""Gera dados/*.json a partir das fontes. Só agregados: nenhum nome, CPF ou e-mail sai daqui.
Uso: python3 src/construir.py"""
from __future__ import annotations
import collections, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import carregar as c
from aproximado import indice, vizinho

DADOS = c.RAIZ / "dados"
ENCERRADO = "encerrado"


def situacao(contratos: list[dict]) -> str:
    if not contratos: return "sem_contrato"
    if any(b["ativo"] for b in contratos): return "ativo"
    if any(b["status"] == "Inativo-inadimplente" for b in contratos): return "inadimplente"
    return ENCERRADO


def main() -> dict:
    B, K, L25, L26 = c.base_contratos(), c.caderno_2024(), c.lista_2025(), c.listagem_2026()
    bn = collections.defaultdict(list); kn = collections.defaultdict(list)
    for b in B: bn[b["nome"]].append(b)
    for k in K: kn[k["nome"]].append(k)
    s25 = {x["nome"] for x in L25}
    out: dict = {}

    # ---- tamanhos e homônimos
    def hom(L):
        cnt = collections.Counter(x["nome"] for x in L)
        return dict(linhas=len(L), nomes_distintos=len(cnt), nomes_repetidos=sum(1 for v in cnt.values() if v > 1))
    out["listas"] = {"caderno_2024": hom(K), "lista_2025": hom(L25), "listagem_2026": hom(L26),
                     "base_contratos": dict(linhas=len(B), linhas_deslocadas=sum(b["torta"] for b in B), nomes_distintos=len(bn),
                                            contratos_ativos={f: sum(1 for b in B if b["ativo"] and b["faixa"] == f) for f in "CPI"},
                                            por_status=dict(collections.Counter(b["status"] or "(vazio)" for b in B).most_common()))}

    # ---- 2024 por faixa e urna
    out["aptos_2024"] = dict(por_faixa=dict(collections.Counter(k["faixa"] for k in K)),
                             por_urna={str(u): n for u, n in sorted(collections.Counter(k["urna"] for k in K).items())},
                             admissao_maxima=str(max(k["adm"] for k in K if k["adm"])),
                             contribuintes_por_ano_admissao={str(a): n for a, n in sorted(collections.Counter(k["adm"].year for k in K if k["adm"] and k["faixa"] == "C").items())[-6:]})
    n26 = {x["nome"] for x in L26}
    out["aptos_2024"]["segue_em_2026_por_urna"] = {str(u): n for u, n in sorted(collections.Counter(k["urna"] for k in K if k["nome"] in n26).items())}

    # ---- 2025: faixa pela lista de 2024; na falta, pelo plano na base
    def faixa25(nome):
        if nome in kn: return min(kn[nome], key=lambda k: k["urna"])["faixa"], "caderno"
        v = [b for b in bn.get(nome, []) if b["faixa"]]
        if v:
            at = [b for b in v if b["ativo"]] or v
            return at[0]["faixa"], "base"
        return None, "nenhuma"
    f25 = {}; como = collections.Counter(); cnt25 = collections.Counter()
    for x in L25:
        f, h = faixa25(x["nome"]); f25[x["nome"]] = f; como[h] += 1; cnt25[f or "sem"] += 1
    adm25 = [min(k["adm"] for k in kn[x["nome"]] if k["adm"]) for x in L25 if x["nome"] in kn]
    out["aptos_2025"] = dict(por_faixa=dict(cnt25), origem_da_faixa=dict(como), admissao_maxima=str(max(adm25)),
                             sem_plano_ativo_em_nov2025={f: sum(1 for x in L25 if f25[x["nome"]] == f and situacao(bn.get(x["nome"], [])) != "ativo") for f in "CPI"})

    # ---- 2026: faixa x histórico x situação na base
    seg = collections.Counter(); sit26 = collections.Counter()
    for x in L26:
        h = "lista_2025" if x["nome"] in s25 else ("so_lista_2024" if x["nome"] in kn else "nenhuma_lista")
        st = situacao(bn.get(x["nome"], []))
        seg[(x["faixa"], h, st)] += 1; sit26[(x["faixa"], st)] += 1
    out["listagem_2026"] = dict(por_faixa=dict(collections.Counter(x["faixa"] for x in L26)),
                                por_categoria=dict(collections.Counter(x["cat"] for x in L26)),
                                faixa_historico_situacao=[dict(faixa=f, historico=h, situacao=s, n=n) for (f, h, s), n in sorted(seg.items())],
                                faixa_situacao=[dict(faixa=f, situacao=s, n=n) for (f, s), n in sorted(sit26.items())])

    # ---- fluxos 2025 -> 2026 (nomes distintos)
    fl = collections.Counter()
    f26 = {}
    for x in L26: f26.setdefault(x["nome"], x["faixa"])
    for n, f in f25.items(): fl[("fica" if n in f26 else "sai", f or "sem")] += 1
    for n, f in f26.items():
        if n not in f25: fl[("entra", f)] += 1
    out["fluxo_2025_2026"] = [dict(movimento=m, faixa=f, n=n) for (m, f), n in sorted(fl.items())]

    # ---- para onde foram os contribuintes com plano ativo em nov/2025
    atv = collections.defaultdict(set)
    for b in B:
        if b["ativo"] and b["faixa"]: atv[b["faixa"]].add(b["nome"])
    out["ativos_nov2025"] = {f: dict(nomes=len(atv[f]), na_lista_2025=len(atv[f] & s25), na_listagem_2026=len(atv[f] & n26),
                                     nas_duas=len(atv[f] & s25 & n26), em_nenhuma=len(atv[f] - s25 - n26)) for f in "CPI"}

    # ---- sensibilidade: nome escrito de outro jeito, com grupo de controle
    idx = indice(B); random.seed(1); sens = {}
    for f in "CPI":
        alvo = [x for x in L26 if x["faixa"] == f and x["nome"] not in bn]
        ctrl = [x for x in L26 if x["faixa"] == f and x["nome"] in bn]
        ctrl = random.sample(ctrl, min(1200, len(ctrl)))
        ra = sum(1 for x in alvo if vizinho(x, idx)) / len(alvo); rf = sum(1 for x in ctrl if vizinho(x, idx)) / len(ctrl)
        verd = max(0.0, (ra - rf) / (1 - rf)) * len(alvo)
        sens[f] = dict(sem_contrato_exato=len(alvo), com_vizinho_aproximado=round(ra * len(alvo)), taxa_no_controle=round(rf, 4),
                       grafia_diferente_estimada=round(verd), sem_contrato_corrigido=round(len(alvo) - verd),
                       piso=len(alvo) - round(ra * len(alvo)))
    out["sensibilidade_nome"] = sens

    # ---- validação do cruzamento por nome onde há segunda chave
    z = lambda s: s.lstrip("0")
    comp = ok = 0
    for x in L25:
        cs = [b["cpf_meio"] for b in bn.get(x["nome"], []) if len(b["cpf_meio"]) >= 4]
        if len(x["cpf_meio"]) < 6 or not cs: continue
        comp += 1; ok += any(z(v) == z(x["cpf_meio"]) for v in cs)
    t = okd = 0
    for x in L25:
        v = kn.get(x["nome"])
        if not v or not x["nasc"]: continue
        t += 1; okd += any(k["ddmm"] and (int(k["ddmm"][0]), int(k["ddmm"][1])) == (x["nasc"].day, x["nasc"].month) for k in v)
    out["validacao_nome"] = dict(lista2025_x_base=dict(pares_comparaveis=comp, cpf_confere=ok),
                                 lista2025_x_caderno2024=dict(pares_comparaveis=t, dia_mes_nascimento_confere=okd),
                                 cobertura_da_base=dict(caderno_2024=sum(1 for k in K if k["nome"] in bn), de=len(K),
                                                        lista_2025=sum(1 for x in L25 if x["nome"] in bn), de_2025=len(L25),
                                                        listagem_2026=sum(1 for x in L26 if x["nome"] in bn), de_2026=len(L26)))
    DADOS.mkdir(exist_ok=True)
    (DADOS / "cruzamentos.json").write_text(json.dumps(c.mascarar(out), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("aptos_2025", "fluxo_2025_2026", "ativos_nov2025", "sensibilidade_nome", "validacao_nome")}, ensure_ascii=False, indent=1))
    L = o["listagem_2026"]; print(L["por_faixa"], L["faixa_situacao"])
    for r in L["faixa_historico_situacao"]: print(r)
