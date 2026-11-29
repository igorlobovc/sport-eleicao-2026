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


def main():
    raw=registros();unique={}
    for r in raw:unique.setdefault(r['nome'],r)
    targets={'listas_2018':c.socios_2018(),'caderno_2024':c.caderno_2024(),'lista_oficial_2026':c.lista_oficial_2026()}
    for k in ['10','20']:
        rel=relacao_2026(c.FONTES/f'chapa{k}_2026.pdf');targets[f'chapa{k}_2026_completa']=rel;targets[f'chapa{k}_2026_eletivos']=[r for r in rel if r['tipo'] in ELETIVOS]
    cas={k:Casador(v) for k,v in targets.items()}
    matches={k:{n:matcher.acha(n,r['tok']) for n,r in unique.items()} for k,matcher in cas.items()}
    def count(rows):
        names={r['nome'] for r in rows}
        return dict(nomes=len(names),presentes={k:sum(bool(m[n][0]) for n in names) for k,m in matches.items()})
    sections={s:count([r for r in raw if r['tipo']==s]) for s in sorted({r['tipo'] for r in raw})}
    # Referência comparável às antigas chapas: blocos eletivos do Conselho, sem direção nem natos.
    council=[r for r in raw if r['tipo'] in ('titular','bloco_final')]
    kmap={r['nome']:r['faixa'] for r in targets['caderno_2024']};buckets=collections.defaultdict(list)
    for n,r in unique.items():
        matched=matches['caderno_2024'][n][0]
        if matched:buckets[kmap[matched]].append(r)
    out=dict(fonte='Relação final Chapa 20 Sport do Futuro de 2022; cópia arquivada, cinco páginas; leitura OCR automática sem conferência página a página',
             registros=len(raw),nomes_distintos=len(unique),por_secao_em_linhas=dict(collections.Counter(r['tipo'] for r in raw)),
             presentes=count(raw)['presentes'],por_secao_em_nomes=sections,conselho_sem_direcao_e_natos=count(council),
             por_faixa_no_caderno_2024={f:count(rs) for f,rs in buckets.items()},
             modo_da_correspondencia={k:dict(collections.Counter(mode for name,mode in m.values() if name)) for k,m in matches.items()},
             limite='203 são linhas e 202 são nomes normalizados, não pessoas identificadas. O bloco final tem 50 linhas e cabeçalho que repete Titulares; não foi silenciosamente convertido em suplentes. Cruzamento exato/grafia/parcial usa o mesmo Casador das comparações de chapas. OCR e homônimos geram falsos negativos/positivos. Listas de 2018 têm origem não validada. Presença não demonstra continuidade, voto, pagamento ou concessão de título; ausência não demonstra inaptidão.')
    c.gravar('chapa20_2022.json',out)
    return out


if __name__=='__main__':
    import json
    print(json.dumps(c.mascarar(main()),ensure_ascii=False,indent=2))
