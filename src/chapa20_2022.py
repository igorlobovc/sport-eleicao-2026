"""Relação final de 2022 arquivada: contagens e correspondência nominal aproximada.
OCR local sem conferência página a página; fontes nominais ficam fora do Git.
O segundo cabeçalho do documento repete TITULARES: preservado como bloco_final.
Nenhuma ausência ou casamento aproximado demonstra identidade, aptidão ou irregularidade.
"""
from __future__ import annotations
import csv,collections
import carregar as c


def registros():
    with (c.FONTES/'chapa20_2022_final.csv').open(encoding='utf-8',newline='') as file:
        return [dict(nome=c.norm(r['nome']),tok=c.tokens(r['nome']),tipo=r['secao']) for r in csv.DictReader(file)]


# Direção e natos saem juntos: a direção tem menos de 5 linhas, e publicar natos e total a entregaria por subtração.
# Tudo sai em nomes. O total de linhas do documento não sai: há nome repetido, e a diferença para os nomes é menor que 5
# (decisão do Igor de 30/11/2026).
SECAO={'direcao':'direcao_e_natos','nato':'direcao_e_natos'}
UNIDADE='nomes de 2022 com pelo menos uma correspondência no alvo'

# Supressão complementar (parecer do Codex de 30/11/2026). Cada recorte só é comparado com os alvos abaixo:
# - relação completa: as cinco fontes inteiras;
# - Conselho sem direção e natos, e os seus dois blocos: só os cargos eletivos das chapas de 2026. Contra as fontes da
#   relação completa, a diferença entre os dois recortes seria a de direção e natos, com contagens de 1 a 4;
# - faixa no caderno de 2024: listas de 2018 e lista oficial. Contra as chapas, sobraria o grupo sem faixa, pequeno.
# A célula que ainda for pequena, ou tiver complemento pequeno, sai sozinha (ver "suprimido"), e main() só grava se
# carregar.recuperaveis não achar contagem de 1 a 4 por subtração.
COMPLETOS=('listas_2018','caderno_2024','lista_oficial_2026','chapa10_2026_completa','chapa20_2026_completa')
SO_ELETIVOS=('chapa10_2026_eletivos','chapa20_2026_eletivos')
NA_FAIXA=('listas_2018','lista_oficial_2026')
ALVOS={'relacao_completa':COMPLETOS,'direcao_e_natos':(),'conselho_sem_direcao_e_natos':SO_ELETIVOS,'titular':SO_ELETIVOS,'bloco_final':SO_ELETIVOS,'faixa_C':NA_FAIXA,'faixa_I':NA_FAIXA,'faixa_P':NA_FAIXA}
# Estrutura dos recortes, para a conferência de subtração: cada nome de 2022 está num só átomo (seção, faixa no caderno).
SECOES=('direcao_e_natos','titular','bloco_final');FAIXAS=('C','I','P','sem_faixa')
ATOMOS=[(s,f) for s in SECOES for f in FAIXAS]
UNIVERSOS={'relacao_completa':set(ATOMOS),'direcao_e_natos':{a for a in ATOMOS if a[0]=='direcao_e_natos'},'conselho_sem_direcao_e_natos':{a for a in ATOMOS if a[0]!='direcao_e_natos'},
           'titular':{a for a in ATOMOS if a[0]=='titular'},'bloco_final':{a for a in ATOMOS if a[0]=='bloco_final'},
           **{'faixa_'+f:{a for a in ATOMOS if a[1]==f} for f in 'CIP'}}
MOTIVO='a contagem ou o seu complemento é menor que 5'


def contido(alvo):
    """Alvo que contém o alvo dado: só eletivos está na relação completa da chapa; a correspondência exata, na exata ou aproximada."""
    if alvo.endswith('#exato'):return alvo[:-len('#exato')]
    if alvo.endswith('_eletivos'):return alvo[:-len('eletivos')]+'completa'


def celulas(d):
    """O que dados/chapa20_2022.json publica em nomes, como {(recorte, alvo): n}; o alvo '*' é o total do recorte.
    Percorre o arquivo inteiro: tabela nova entra na conferência sem ser listada aqui."""
    cel={}
    def anda(o,caminho):
        if isinstance(o,dict) and 'nomes' in o and 'com_correspondencia' in o:
            u=('faixa_' if 'por_faixa_no_caderno_2024' in caminho else '')+caminho[-1]
            cel[(u,'*')]=o['nomes'];cel.update({(u,a):n for a,n in o['com_correspondencia'].items()})
        elif isinstance(o,dict):
            for k,v in o.items():anda(v,caminho+[k])
    anda(d,[])
    for alvo,m in d['modo_da_correspondencia'].items():
        total=m['exato']+m['aproximado'];cel[('relacao_completa',alvo+'#exato')]=m['exato']
        assert cel.setdefault(('relacao_completa',alvo),total)==total,alvo
    return cel


def recuperaveis(d):
    """Recortes de dados/chapa20_2022.json em que uma contagem de 1 a 4 sai por subtração. Vazio é o esperado."""
    cel=celulas(d)
    return c.recuperaveis(cel,UNIVERSOS,{a:contido(a) for _,a in cel if a!='*' and contido(a)})


def main():
    from chapas_2026 import Casador,relacao_2026,ELETIVOS
    raw=registros();unique={}
    for r in raw:r['secao']=SECAO.get(r['tipo'],r['tipo']);unique.setdefault(r['nome'],r)
    targets={'listas_2018':c.socios_2018(),'caderno_2024':c.caderno_2024(),'lista_oficial_2026':c.lista_oficial_2026()}
    for k in ['10','20']:
        rel=relacao_2026(c.FONTES/f'chapa{k}_2026.pdf');targets[f'chapa{k}_2026_completa']=rel;targets[f'chapa{k}_2026_eletivos']=[r for r in rel if r['tipo'] in ELETIVOS]
    cas={k:Casador(v) for k,v in targets.items()}
    # Cada nome de 2022 é consultado sozinho: o mesmo nome do alvo pode servir a mais de um (ver alvo_serve_a_mais_de_um_nome).
    matches={k:{n:matcher.acha(n,r['tok']) for n,r in unique.items()} for k,matcher in cas.items()}
    com={k:{n for n,(achado,modo) in v.items() if achado} for k,v in matches.items()}
    # Referência comparável às antigas chapas: blocos eletivos do Conselho, sem direção nem natos.
    por_secao={s:{r['nome'] for r in raw if r['secao']==s} for s in ('titular','bloco_final')}
    kmap={r['nome']:r['faixa'] for r in targets['caderno_2024']}
    faixa={n:kmap[matches['caderno_2024'][n][0]] if n in com['caderno_2024'] else 'sem_faixa' for n in unique}
    conselho=por_secao['titular']|por_secao['bloco_final']
    nomes={'relacao_completa':set(unique),'direcao_e_natos':set(unique)-conselho,'conselho_sem_direcao_e_natos':conselho,**por_secao,
           **{'faixa_'+f:{n for n in unique if faixa[n]==f} for f in sorted(set(faixa.values())-{'sem_faixa'})}}
    # A estrutura declarada em UNIVERSOS é a dos dados: cada recorte é a união dos seus átomos, e só eletivos cabe na relação completa.
    assert not por_secao['titular']&por_secao['bloco_final'] and set(nomes)==set(UNIVERSOS)
    atomo={n:(next((s for s in por_secao if n in por_secao[s]),'direcao_e_natos'),faixa[n]) for n in unique}
    assert all(nomes[u]=={n for n in unique if atomo[n] in UNIVERSOS[u]} for u in UNIVERSOS)
    assert all(com[k]<=com[contido(k)] for k in SO_ELETIVOS)
    suprimido=[]
    def count(u):
        out={}
        for k in ALVOS[u]:
            n=len(nomes[u]&com[k])
            if 0<n<5 or 0<len(nomes[u])-n<5:suprimido.append(dict(recorte=u,alvo=k,motivo=MOTIVO))
            else:out[k]=n
        return dict(nomes=len(nomes[u]),com_correspondencia=out)
    def modos(k):
        exato=sum(mode=='exato' for name,mode in matches[k].values() if name)
        return dict(exato=exato,aproximado=len(com[k])-exato)
    def reutiliza(k):
        usados=collections.Counter(name for name,mode in matches[k].values() if name)
        return any(v>1 for v in usados.values())
    out=dict(fonte='Relação final Chapa 20 Sport do Futuro de 2022; cópia arquivada, cinco páginas; leitura OCR automática sem conferência página a página',
             unidade=UNIDADE,nomes_distintos=len(unique),
             relacao_completa=count('relacao_completa'),conselho_sem_direcao_e_natos=count('conselho_sem_direcao_e_natos'),
             por_secao_em_nomes={s:count(s) for s in SECOES},
             por_faixa_no_caderno_2024={u[len('faixa_'):]:count(u) for u in sorted(nomes) if u.startswith('faixa_')},
             modo_da_correspondencia={k:modos(k) for k in COMPLETOS},
             alvo_serve_a_mais_de_um_nome={k:reutiliza(k) for k in COMPLETOS},
             suprimido=suprimido,
             limite='202 são nomes normalizados, não pessoas identificadas. O total de linhas do documento não é publicado: há nome repetido, e a diferença para os nomes é menor que 5. Direção e natos saem juntos. O bloco final tem 50 nomes e cabeçalho que repete Titulares; não foi silenciosamente convertido em suplentes. A unidade é o nome de 2022 com pelo menos uma correspondência no alvo: cada nome é consultado sozinho, e um mesmo nome do alvo pode servir a mais de um nome de 2022, de modo que a contagem não é de pares um a um nem de pessoas. Cruzamento exato ou aproximado (grafia ou parcial) usa o mesmo Casador das comparações de chapas. OCR e homônimos geram falsos negativos/positivos. Listas de 2018 têm origem não validada. Presença não demonstra continuidade, voto, pagamento ou concessão de título; ausência não demonstra inaptidão. Supressão complementar: a relação completa é comparada com as cinco fontes inteiras; o Conselho sem direção e natos e os seus dois blocos, só com os cargos eletivos das chapas de 2026; a faixa no caderno de 2024, só com as listas de 2018 e a lista oficial. Comparar o Conselho com as mesmas fontes da relação completa, ou a faixa com as chapas, entregaria por subtração contagens de 1 a 4. Pela mesma razão não sai a célula listada em "suprimido". A faixa é a do nome correspondente no caderno de 2024; quem não tem correspondência no caderno fica sem faixa.')
    falhas=recuperaveis(out)
    if falhas:raise RuntimeError(f'A83: contagem de 1 a 4 recuperável por subtração em {falhas}')
    c.gravar('chapa20_2022.json',out)
    return out


if __name__=='__main__':
    import json
    print(json.dumps(c.mascarar(main()),ensure_ascii=False,indent=2))
