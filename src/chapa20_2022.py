"""Relação final de 2022 arquivada: contagens e correspondência nominal aproximada.
OCR local sem conferência página a página; fontes nominais ficam fora do Git.
O segundo cabeçalho do documento repete TITULARES: preservado como bloco_final.
Nenhuma ausência ou casamento aproximado demonstra identidade, aptidão ou irregularidade.
"""
from __future__ import annotations
import csv,collections
import carregar as c
from chapas_2026 import Casador,relacao_2026,ELETIVOS


def registros():
    with (c.FONTES/'chapa20_2022_final.csv').open(encoding='utf-8',newline='') as file:
        return [dict(nome=c.norm(r['nome']),tok=c.tokens(r['nome']),tipo=r['secao']) for r in csv.DictReader(file)]


# Direção e natos saem numa linha só: a direção tem menos de 5 linhas, e publicar natos e total a entregaria por subtração.
SECAO={'direcao':'direcao_e_natos','nato':'direcao_e_natos'}
UNIDADE='nomes de 2022 com pelo menos uma correspondência no alvo'


def main():
    raw=registros();unique={}
    for r in raw:r['secao']=SECAO.get(r['tipo'],r['tipo']);unique.setdefault(r['nome'],r)
    targets={'listas_2018':c.socios_2018(),'caderno_2024':c.caderno_2024(),'lista_oficial_2026':c.lista_oficial_2026()}
    for k in ['10','20']:
        rel=relacao_2026(c.FONTES/f'chapa{k}_2026.pdf');targets[f'chapa{k}_2026_completa']=rel;targets[f'chapa{k}_2026_eletivos']=[r for r in rel if r['tipo'] in ELETIVOS]
    cas={k:Casador(v) for k,v in targets.items()}
    # Cada nome de 2022 é consultado sozinho: o mesmo nome do alvo pode servir a mais de um (ver alvo_serve_a_mais_de_um_nome).
    matches={k:{n:matcher.acha(n,r['tok']) for n,r in unique.items()} for k,matcher in cas.items()}
    # Só eletivos entra no recorte do Conselho. Na relação completa, a diferença para o Conselho seria a de direção e natos, que é pequena.
    completos=[k for k in targets if not k.endswith('_eletivos')]
    def count(rows,alvos=None):
        names={r['nome'] for r in rows}
        return dict(nomes=len(names),com_correspondencia={k:sum(bool(matches[k][n][0]) for n in names) for k in (alvos or matches)})
    # Referência comparável às antigas chapas: blocos eletivos do Conselho, sem direção nem natos.
    council=[r for r in raw if r['secao'] in ('titular','bloco_final')]
    kmap={r['nome']:r['faixa'] for r in targets['caderno_2024']};buckets=collections.defaultdict(list)
    for n,r in unique.items():
        matched=matches['caderno_2024'][n][0]
        if matched:buckets[kmap[matched]].append(r)
    def modos(k):
        exato=sum(mode=='exato' for name,mode in matches[k].values() if name)
        return dict(exato=exato,aproximado=sum(bool(name) for name,mode in matches[k].values())-exato)
    def reutiliza(k):
        usados=collections.Counter(name for name,mode in matches[k].values() if name)
        return any(v>1 for v in usados.values())
    out=dict(fonte='Relação final Chapa 20 Sport do Futuro de 2022; cópia arquivada, cinco páginas; leitura OCR automática sem conferência página a página',
             unidade=UNIDADE,registros=len(raw),nomes_distintos=len(unique),por_secao_em_linhas=dict(collections.Counter(r['secao'] for r in raw)),
             relacao_completa=count(raw,completos),conselho_sem_direcao_e_natos=count(council),
             por_secao_em_nomes={s:count([r for r in raw if r['secao']==s]) for s in ('titular','bloco_final')},
             por_faixa_no_caderno_2024={f:count(rs,completos) for f,rs in sorted(buckets.items())},
             modo_da_correspondencia={k:modos(k) for k in completos},
             alvo_serve_a_mais_de_um_nome={k:reutiliza(k) for k in completos},
             limite='203 são linhas e 202 são nomes normalizados, não pessoas identificadas. Direção e natos somam 20 linhas e saem juntos. O bloco final tem 50 linhas e cabeçalho que repete Titulares; não foi silenciosamente convertido em suplentes. A unidade é o nome de 2022 com pelo menos uma correspondência no alvo: cada nome é consultado sozinho, e um mesmo nome do alvo pode servir a mais de um nome de 2022, de modo que a contagem não é de pares um a um nem de pessoas. Cruzamento exato ou aproximado (grafia ou parcial) usa o mesmo Casador das comparações de chapas. OCR e homônimos geram falsos negativos/positivos. Listas de 2018 têm origem não validada. Presença não demonstra continuidade, voto, pagamento ou concessão de título; ausência não demonstra inaptidão.')
    c.gravar('chapa20_2022.json',out)
    return out


if __name__=='__main__':
    import json
    print(json.dumps(c.mascarar(main()),ensure_ascii=False,indent=2))
