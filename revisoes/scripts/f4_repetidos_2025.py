"""Frente 4/10: os nomes repetidos da lista de 2025 sao a mesma pessoa (dois titulos) ou homonimos? So contagens."""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import f4_comum as c
m = c.m
L25, L4, LO = c.l2025(), c.l0411(), c.oficial()
g = collections.defaultdict(list)
for x in L25: g[x["nome"]].append(x)
rep = {n: v for n, v in g.items() if len(v) > 1}
print("nomes repetidos em 2025:", len(rep))
print(" CPF mascarado igual nas linhas:", m(sum(len({x['cpf'] for x in v}) == 1 for v in rep.values())), "| nascimento igual:", m(sum(len({x['nasc'] for x in v}) == 1 for v in rep.values())),
      "| CPF vazio em alguma:", m(sum(any(not x['cpf'] for x in v) for v in rep.values())), "| nascimento vazio em alguma:", m(sum(any(not x['nasc'] for x in v) for v in rep.values())))
print(" tamanho do CPF mascarado (digitos) nas linhas repetidas:", dict(collections.Counter(len(x['cpf']) for v in rep.values() for x in v)))
print(" tamanho do CPF mascarado na lista inteira:", dict(collections.Counter(len(x['cpf']) for x in L25)))
import sqlite3
db = c.db()
mat = collections.defaultdict(set)
for n, mm in db.execute("select nome, matricula_masc from aptos_2025"): mat[c.norm(n)].add(mm)
print(" matricula mascarada diferente entre as linhas:", m(sum(len(mat[n]) > 1 for n in rep)))
c4 = collections.Counter(x["nome"] for x in L4); co = collections.Counter(x["nome"] for x in LO)
r4 = {n for n, v in c4.items() if v > 1}
print(" repetidos de 2025 que tambem sao repetidos em 04/11:", len(set(rep) & r4), "| repetidos de 04/11:", len(r4))
print(" repetidos de 2025 presentes na oficial:", sum(co[n] > 0 for n in rep), "| com uma linha so na oficial:", sum(co[n] == 1 for n in rep), "| com duas:", m(sum(co[n] > 1 for n in rep)))

print("== As 42 linhas retiradas entre 04/11 e 27/11 por 'nome repetido': uma pessoa ou duas?")
B, K = c.base(), c.caderno()
alvo = [n for n in r4 if co[n] == 1]
bn = collections.defaultdict(list); kn = collections.defaultdict(list)
for b in B: bn[b["nome"]].append(b)
for k in K: kn[k["nome"]].append(k)
print(" nomes repetidos em 04/11 com uma linha so na oficial:", len(alvo))
def z(s): return s.lstrip("0")
n2cpf = sum(len({z(b['cpf_meio']) for b in bn[n] if b['cpf_meio']}) >= 2 for n in alvo)
n2nasc = sum(len({b['nasc'] for b in bn[n] if b['nasc']}) >= 2 for n in alvo)
n2ise = sum(sum(1 for b in bn[n] if b['faixa'] == 'I' and b['ativo']) >= 2 for n in alvo)
n2ise_cpf = sum(len({z(b['cpf_meio']) for b in bn[n] if b['faixa'] == 'I' and b['ativo'] and b['cpf_meio']}) >= 2 for n in alvo)
print(" na base de 29/11/2025: com 2+ CPFs mascarados distintos:", n2cpf, "| com 2+ nascimentos distintos:", n2nasc, "| com 2+ titulos isentos ativos:", n2ise, "| com 2+ titulos isentos ativos de CPFs distintos:", n2ise_cpf)
print(" no caderno de 2024: com 2+ linhas:", sum(len(kn[n]) >= 2 for n in alvo), "| com dia/mes de nascimento diferente entre as linhas:", sum(len({k['ddmm'] for k in kn[n]}) >= 2 for n in alvo), "| com data de admissao diferente:", sum(len({k['adm'] for k in kn[n]}) >= 2 for n in alvo))
print(" na lista de 2025: com 2 linhas:", sum(len(g[n]) >= 2 for n in alvo), "| CPF mascarado diferente:", sum(len({x['cpf'] for x in g[n]}) >= 2 for n in alvo), "| nascimento diferente:", sum(len({x['nasc'] for x in g[n]}) >= 2 for n in alvo))
# controle: nomes de Isento com uma linha so em 04/11: quantos tem 2+ CPFs na base?
uni = [x["nome"] for x in L4 if x["faixa"] == "I" and c4[x["nome"]] == 1]
print(" controle, Isentos com uma linha em 04/11:", len(uni), "| com 2+ CPFs distintos na base:", sum(len({z(b['cpf_meio']) for b in bn[n] if b['cpf_meio']}) >= 2 for n in uni), "| com 2+ titulos isentos ativos:", sum(sum(1 for b in bn[n] if b['faixa'] == 'I' and b['ativo']) >= 2 for n in uni))
print(" tamanho do CPF mascarado na base (digitos visiveis), geral:", dict(collections.Counter(len(b['cpf_meio']) for b in B).most_common(4)))
ise = lambda n: [b for b in bn[n] if b['faixa'] == 'I' and b['ativo']]
print(" titulos isentos ativos desses nomes com nascimento preenchido:", m(sum(1 for n in alvo for b in ise(n) if b['nasc'])), "de", sum(len(ise(n)) for n in alvo))
dummy = lambda s: len(set(s)) <= 1
print(" CPFs mascarados desses titulos que parecem preenchimento (vazio ou um digito repetido):", m(sum(1 for n in alvo for b in ise(n) if dummy(b['cpf_meio']))))
ok = 0
for n in alvo:
    a = {z(x['cpf']) for x in g.get(n, [])}; b_ = {z(b['cpf_meio']) for b in ise(n) if b['cpf_meio']}
    ok += len(a) >= 2 and a == b_
print(" nomes em que os dois CPFs mascarados da lista de 2025 sao os mesmos dois da base:", ok)
print(" categoria das duas linhas em 04/11:", {k: m(v) for k, v in collections.Counter('+'.join(sorted(x['cat'] for x in L4 if x['nome'] == n)) for n in alvo).items()})
