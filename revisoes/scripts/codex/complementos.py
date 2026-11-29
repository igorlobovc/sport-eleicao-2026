"""Conferências adicionais, sempre com saídas agregadas. Não importa src/."""
import sys, json, csv, math, itertools, collections as C, urllib.request, hashlib, re, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import auditar as a

def run():
    B,K,L25,L04,LO,S18,RAW,fc=a.read();bn=a.byname(B);kn=a.byname(K);co=C.Counter(r['n'] for r in LO);c04=C.Counter(r['n'] for r in L04)
    out={};titles=C.defaultdict(set);spec=C.defaultdict(set);paircat=C.defaultdict(set)
    for path in sorted(a.F.glob('socios_2018_*.xlsx')):
        wb=a.openpyxl.load_workbook(path,read_only=True,data_only=True);col=None
        for row in wb.worksheets[0].values:
            if col is None:
                h=[a.norm(v) for v in row]
                if 'NOME' in h:col={key:next(i for i,v in enumerate(h) if v.startswith(key)) for key in ['TITULO','NOME','CATEGORIA','ADMISS','NASC']}
                continue
            n=row[col['NOME']];cat=row[col['CATEGORIA']]
            if not n or not a.fx(cat):continue
            t=str(row[col['TITULO']]).strip();n=a.norm(n);titles[t].add(n);spec[(t,n)].add((a.norm(cat),str(a.dt(row[col['ADMISS']])),str(a.dt(row[col['NASC']]))));paircat[(a.fx(cat),t)].add(n)
        wb.close()
    out['chave_2018']={'titulos_sem_categoria':len(titles),'titulo_nome':len(spec),'titulos_com_varios_nomes':sum(len(v)>1 for v in titles.values()),'pares_titulo_nome_com_campos_divergentes':sum(len(v)>1 for v in spec.values()),'faixa_titulo':len(paircat),'faixa_titulo_com_varios_nomes':sum(len(v)>1 for v in paircat.values())}
    # Homonimia: documento parcial e estado agregado por CPF; falta de CPF não vira certeza.
    ambiguity=0
    for r in LO:
        if r['f']!='C':continue
        groups=C.defaultdict(list)
        for b in bn.get(r['n'],[]):
            if len(b['cpf'])>=5:groups[b['cpf'].lstrip('0')].append(b)
        sts={('ativo' if any(x['active'] for x in v) else 'inadimplente' if any(x['st']=='Inativo-inadimplente' for x in v) else 'encerrado') for v in groups.values()}
        ambiguity+=len(sts)>1
    out['homonimos_C_situacao_ambigua']=ambiguity
    # Pares entre saída e entrada: mesmo grupo, similaridade de sequência >=85%; emparelhamento guloso de peso máximo.
    gone=[r for r in L04 if r['n'] not in co];entered=[r for r in LO if r['n'] not in c04];pairs=[]
    for i,x in enumerate(gone):
        for j,y in enumerate(entered):
            if x['f']!=y['f']:continue
            score=a.difflib.SequenceMatcher(None,x['n'],y['n']).ratio()
            if score>=.85:pairs.append((score,i,j))
    usedx=set();usedy=set();accepted=[]
    for score,i,j in sorted(pairs,reverse=True):
        if i not in usedx and j not in usedy:usedx.add(i);usedy.add(j);accepted.append((gone[i],entered[j]))
    out['grafia_fluxo_independente']={'pares':len(accepted),'C_pares':sum(x['f']=='C' for x,y in accepted),'C_nome_novo_fora_base':sum(x['f']=='C' and y['n'] not in bn for x,y in accepted),'apos_pares':[len(gone)-len(accepted),len(entered)-len(accepted)]}
    # Denominadores extremos de comparecimento (apenas 2024 e 2025 têm seções).
    rows=list(csv.DictReader((a.ROOT/'dados/apuracao_urnas.csv').open()));v=C.defaultdict(C.Counter);blk={f:C.Counter() for f in 'IPC'};history=C.Counter()
    for r in rows:
        if not r['votos']:continue
        year=r['eleicao'];n=int(r['votos']);period=r.get('data','')
        history[(year,period)]+=n
        if year not in ['2024','2025']:continue
        u=int(r['urna']);f='I' if u<=2 else 'P' if u<=8 else 'C';v[year][f]+=n
        if year=='2025':blk[f]['s' if r['candidato'].startswith('Chapa 20') else 'o' if r['candidato'].startswith('Chapa') else 'nb']+=n
    d24={'I':3305,'P':2889,'C':7341};d25={'I':2996,'P':1082,'C':2084};apt={'I':3324,'P':1192,'C':2074}
    # Lista de 2024 exclui separado para a taxa da lista, como a auditoria anterior.
    ls24=C.Counter();ls25=C.Counter()
    for r in rows:
        if r['eleicao'] not in ['2024','2025'] or not r['votos']:continue
        u=int(r['urna']);f='I' if u<=2 else 'P' if u<=8 else 'C'
        if u not in [3,9]: (ls24 if r['eleicao']=='2024' else ls25)[f]+=int(r['votos'])
    opts={f:[v['2024'][f]/d24[f],ls25[f]/d25[f],v['2025'][f]/d25[f]] for f in 'IPC'};scenarios=[]
    for rr in itertools.product(*(opts[f] for f in 'IPC')):
        V=D=0
        for f,rate in zip('IPC',rr):
            c=blk[f];vv=sum(c.values());V+=apt[f]*rate;D+=apt[f]*rate*(c['o']-c['s'])/vv
        scenarios.append((V,D))
    out['grade_comparecimento']={'votantes_min':min(x[0] for x in scenarios),'votantes_max':max(x[0] for x in scenarios),'saldo_min':min(x[1] for x in scenarios),'saldo_max':max(x[1] for x in scenarios),'taxas24_lista':{f:ls24[f]/d24[f] for f in 'IPC'},'taxas25_lista':{f:ls25[f]/d25[f] for f in 'IPC'}}
    out['cobertura_minima_alternativa']={'observacao':'Se 2024 usar apenas urnas da lista, o extremo inferior de presença diminui; a grade principal usa todas as urnas de 2024, como a auditoria anterior.'}
    # Validação 2024 para 2025: mesma estrutura de reponderação e linhagem assumida.
    b24={f:C.Counter() for f in 'IPC'}
    sums24=C.Counter()
    for r in rows:
        if r['eleicao']=='2024' and r['votos'] and r['candidato'] not in ['Nulos','Brancos']:sums24[r['candidato']]+=int(r['votos'])
    winner24=sums24.most_common(1)[0][0]
    for r in rows:
        if r['eleicao']!='2024' or not r['votos']:continue
        u=int(r['urna']);f='I' if u<=2 else 'P' if u<=8 else 'C';key='nb' if r['candidato'] in ['Nulos','Brancos'] else 's' if r['candidato']==winner24 else 'o';b24[f][key]+=int(r['votos'])
    pred=sum(d25[f]*(b24[f]['o']-b24[f]['s'])/d24[f] for f in 'IPC')
    out['validacao_2024_2025']={'saldo_previsto':pred,'saldo_observado':80,'erro_saldo':80-pred,'limite':'Linhagem politica suposta; não mede erro calibrado em uma população de eleições.'}
    out['46_votos']={'saldo_inicial':a.model()['central']['saldo'],'saldo_apos46':a.model()['central']['saldo']-92,'minimo_inteiro':math.ceil(a.model()['central']['saldo']/2)}
    # Somente bytes em memória, sem persistir PDF nominal.
    url='https://sportrecife.com.br/wp-content/uploads/2026/11/LISTA_SOCIOS_APTOS_VOTAR_2026.pdf'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=30) as f:data=f.read()
        out['pdf_site']={'bytes':len(data),'igual_ao_local':hashlib.sha256(data).digest()==hashlib.sha256((a.F/'lista_oficial_2026-11-27.pdf').read_bytes()).digest(),'sha256':hashlib.sha256(data).hexdigest()}
    except Exception as e:out['pdf_site']={'falha_tipo':type(e).__name__}
    if not out['pdf_site'].get('igual_ao_local'):
        proc=subprocess.run(['curl','--fail','--location','--silent','--show-error','--max-time','30',url],capture_output=True)
        if proc.returncode==0:
            out['pdf_site']={'bytes':len(proc.stdout),'igual_ao_local':hashlib.sha256(proc.stdout).digest()==hashlib.sha256((a.F/'lista_oficial_2026-11-27.pdf').read_bytes()).digest(),'sha256':hashlib.sha256(proc.stdout).hexdigest(),'via':'curl sem arquivo local'}
    note='https://sportrecife.com.br/o-clube/eleicoes-2026-proxima-terca-13-e-ultimo-dia-para-regularizacao-de-adimplencia/'
    proc=subprocess.run(['curl','--fail','--location','--silent','--show-error','--max-time','30',note],capture_output=True)
    if proc.returncode==0:
        t=a.norm(re.sub('<[^>]*>',' ',proc.stdout.decode('utf-8',errors='replace')))
        out['A79_A81_documento']={'idade18':'ANOSDEIDADENODIADAELEICAO' in t,'tempo_total':'NOTOTALDETEMPO' in t,'soma_anterior':'OTEMPODESOCIODOPLANOANTERIORSERASOMADOAOPERIODOATUAL' in t}
    else:out['A79_A81_documento']={'erro_http':True}
    # Soma de pessoas por título pode mudar; nunca imprime os títulos.
    (Path(__file__).parent/'complementos.json').write_text(json.dumps(a.mask(out),ensure_ascii=False,indent=2)+'\n')
    print('Complementos concluídos; somente agregados mascarados.')
if __name__=='__main__':run()
