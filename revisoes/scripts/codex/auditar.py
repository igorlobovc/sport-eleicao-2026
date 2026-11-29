#!/usr/bin/env python3
"""Auditoria independente; só leitores de CSV/SQLite/XLSX, sem importar src/.
Executar da raiz: python3 revisoes/scripts/codex/auditar.py
Saída: agregados mascarados em revisoes/scripts/codex/resultados.json.
Não imprime/retém identificadores; fontes ficam somente na memória.
"""
import csv, json, sqlite3, re, unicodedata, collections as C, hashlib, subprocess, math, random, difflib
from datetime import date, datetime
from pathlib import Path
import openpyxl
ROOT=Path(__file__).resolve().parents[3]; F=ROOT/'fontes'; OUT=Path(__file__).parent

def norm(s): return re.sub('[^A-Z]','',unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().upper())
def words(s): return re.findall('[A-Z]+',unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().upper())
def dt(s):
    if isinstance(s,datetime): return s.date()
    if isinstance(s,date): return s
    for fmt in ('%d/%m/%Y','%Y-%m-%d'):
        try:return datetime.strptime(str(s or '')[:10],fmt).date()
        except ValueError:pass
    return None

def fx(s):
    s=norm(s)
    return 'C' if 'CONTRIBUINTE' in s else 'P' if 'PATRIMONIA' in s else 'I' if s.startswith(('REMID','SUBSCRITOR','PROPRIETARI','BENEMERIT')) else None

def rec(n,cat='',**kw):return dict(n=norm(n),tok=words(n),f=fx(cat),cat=norm(cat),**kw)
def mask(v):
    if isinstance(v,dict):return {k:mask(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [mask(x) for x in v]
    if isinstance(v,int) and not isinstance(v,bool) and 0<v<5:return 'menos de 5'
    return v

def byname(rs):
    out=C.defaultdict(list)
    for r in rs:out[r['n']].append(r)
    return out

def read():
    b=[]
    known={'Inativo-inadimplente','Finalizado','Cancelado','Ativo','Permuta','Inativo-não-renovado','Desligado','Ativo-não-renovado','Upgrade','Downgrade'}
    with (F/'contratos_nov2025.csv').open(encoding='utf-8',errors='strict') as file:
        rd=csv.reader(file);next(rd)
        for row in rd:
            assert len(row)==7
            if row[2] in known:plan,_,st,n,cpf,email,birth=row
            else:plan,_,n,cpf=row[:4];st='';birth='';email=''
            b.append(rec(n,plan,st=st,active=st in {'Ativo','Ativo-não-renovado','Permuta'},cpf=re.sub(r'\D','',cpf),birth=dt(birth),email=email))
    k=[]
    wb=openpyxl.load_workbook(F/'caderno_2024.xlsx',read_only=True,data_only=True)
    for i,ws in enumerate(wb):
        for r in ws.values:
            if not r or not isinstance(r[0],(float,int)):continue
            if i==0:_,title,n,cpf,ad,cat,urn,birth=r[:8]
            else:_,title,n,cpf,birth,ad,cat,urn=r[:8]
            try:u=int(float(urn))
            except (ValueError,TypeError):continue
            x=rec(n,cat,adm=dt(ad),urn=u);x['f']='I' if u<=2 else 'P' if u<=8 else 'C';k.append(x)
    wb.close()
    db=sqlite3.connect('file:'+str(F/'checagem.sqlite')+'?mode=ro',uri=True)
    l25=[rec(n,cpf=re.sub(r'\D','',cpf or ''),birth=dt(d)) for n,cpf,d in db.execute('select nome,cpf_masc,nascimento from aptos_2025 order by seq')]
    l04=[rec(n,c) for n,c in db.execute('select nome,categoria from socios_2026 order by id')];db.close()
    with (F/'lista_oficial_2026.csv').open() as file:lo=[rec(r['nome'],r['categoria']) for r in csv.DictReader(file,delimiter=';')]
    s18=[]; raw18=[];seen=set();filecounts={}
    for path in sorted(F.glob('socios_2018_*.xlsx')):
        wb=openpyxl.load_workbook(path,read_only=True,data_only=True);header=None;allrows=[]
        for row in wb.worksheets[0].values:
            if header is None:
                vals=[norm(v) for v in row]
                if 'NOME' in vals:header={key:next(i for i,v in enumerate(vals) if v.startswith(key)) for key in ['TITULO','NOME','CATEGORIA','ADMISS','NASC']}
                continue
            n=row[header['NOME']];cat=row[header['CATEGORIA']]
            if not n or not fx(cat):continue
            x=rec(n,cat,adm=dt(row[header['ADMISS']]),birth=dt(row[header['NASC']]))
            raw18.append(x);allrows.append(x);key=(str(row[header['TITULO']]).strip(),x['n'])
            if key not in seen:s18.append(x);seen.add(key)
        filecounts[path.name]={'linhas':len(allrows),'nomes':len({r['n'] for r in allrows}),'corte':str(max(r['adm'] for r in allrows if r['adm']))};wb.close()
    return b,k,l25,l04,lo,s18,raw18,filecounts

PART={'DE','DA','DO','DAS','DOS','E'};GEN={'FILHO','JUNIOR','JR','NETO','SOBRINHO','SEGUNDO','FILHA','NETA','II','III'}
def near_index(rs):
    ix=C.defaultdict(dict)
    for r in rs:
        if r['tok']:ix[r['tok'][0]][r['n']]=r['tok']
    return ix

def near(x,ix):
    a=[t for t in x['tok'] if t not in PART]
    if len(a)<2:return False
    for n,bt in ix.get(x['tok'][0],{}).items():
        if n==x['n']:continue
        b=[t for t in bt if t not in PART]
        if len(b)<2 or set(a)&GEN != set(b)&GEN:continue
        if min(len(a),len(b))>=3 and (n.startswith(x['n']) or x['n'].startswith(n)):return True
        if (a[0],a[-1])!=(b[0],b[-1]):continue
        sm,bg=sorted([a,b],key=len);pos=1;ok=True
        for t in sm[1:-1]:
            while pos<len(bg)-1 and not (t==bg[pos] or len(t)==1 and bg[pos].startswith(t) or len(bg[pos])==1 and t.startswith(bg[pos])):pos+=1
            if pos>=len(bg)-1:ok=False;break
            pos+=1
        if ok and len(sm)>=3 and (len(sm)<len(bg) or any(len(t)==1 for t in a[1:-1]+b[1:-1])):return True
        if difflib.SequenceMatcher(None,n,x['n']).ratio()>=.93:return True
    return False

def main():
    B,K,L25,L04,LO,S18,RAW,fc=read();bn,kn,en=map(byname,[B,K,S18]);n25={r['n'] for r in L25};iso=[r for r in LO if r['f']=='I'];cut=max(r['adm'] for r in S18 if r['adm'])
    def status(n):
        rows=bn.get(n,[])
        return 'sem_contrato' if not rows else 'ativo' if any(r['active'] for r in rows) else 'inadimplente' if any(r['st']=='Inativo-inadimplente' for r in rows) else 'encerrado'
    def f25(n):
        if n in kn:return min(kn[n],key=lambda r:r['urn'])['f']
        v=[r for r in bn.get(n,[]) if r['f']];v=[r for r in v if r['active']] or v
        return v[0]['f'] if v else None
    def novel(r):return r['n'] not in kn and r['n'] not in n25
    def stage(n):return 'fora' if n not in en else 'isento' if any(r['f']=='I' for r in en[n]) else 'pagante'
    def adstage(n):
        a=[r['adm'] for r in kn.get(n,[]) if r['adm']]
        return 'sem_caderno' if not a else 'ate_corte' if min(a)<=cut else 'depois_corte'
    out={};ix=near_index(B);cs=[r for r in LO if r['f']=='C'];absent=[r for r in cs if status(r['n'])=='sem_contrato'];nnear=sum(near(r,ix) for r in absent)
    out['A62']={'situacoes':dict(C.Counter(status(r['n']) for r in cs)),'sem_nome_parecido':len(absent)-nnear,'sem_ativo':sum(status(r['n'])!='ativo' for r in cs)}
    out['A64']={'n':sum(novel(r) for r in cs),'situacoes':dict(C.Counter(status(r['n']) for r in cs if novel(r)))}
    active={r['n'] for r in B if r['active'] and r['f']=='C'}
    cohorts={}
    for key,start,end in [('jan_nov',date(2023,1,1),date(2023,11,30)),('dez',date(2023,12,1),date(2023,12,16))]:
        rows=[r for r in K if r['f']=='C' and r['adm'] and start<=r['adm']<=end];cohorts[key]=[len(rows),sum(r['n'] not in bn for r in rows)]
    out['A71']={'coortes':cohorts,'ativos':[len(active),len(active&set(kn)),len(active-set(kn))],'oficial_fora':[sum(novel(r) for r in cs),sum(novel(r) and r['n'] not in bn for r in cs)],'oficial_dentro':[sum(not novel(r) for r in cs),sum(not novel(r) and r['n'] not in bn for r in cs)]}
    c04=C.Counter(r['n'] for r in L04);co=C.Counter(r['n'] for r in LO);rep=set((c04-co))&set(co)
    out['A72']={'nomes':len(rep),'cpfs_base':sum(len({r['cpf'] for r in bn.get(n,[]) if r['active'] and r['f']=='I' and r['cpf']})>=2 for n in rep),'cpfs_2025':sum(len({r['cpf'] for r in L25 if r['n']==n})>=2 for n in rep)}
    def mark(r):return any(t.startswith('FALECID') or t=='OBITO' for t in r['tok'])
    def clean(r):
        t=[]
        for s in r['tok']:
            if s.startswith('FALECID') or s=='OBITO':break
            t.append(s)
        return ''.join(t)
    tagged={key:[r for r in rs if mark(r)] for key,rs in [('2024',K),('2025',L25),('0411',L04),('oficial',LO)]};keys={clean(r) for rs in tagged.values() for r in rs}
    out['A74']={'marcadas':{k:len(v) for k,v in tagged.items()},'sem_marca':{key:sum(r['n'] in keys for r in rs) for key,rs in [('2024',K),('2025',L25),('0411',L04),('oficial',LO),('2018',S18)]},'base':[sum(mark(r) for r in B),len({clean(r) for r in B if mark(r)})],'categoria_igual':{r['cat'] for r in LO if r['n'] in keys}=={r['cat'] for r in tagged['0411']},'2018':sum(mark(r) and clean(r) in keys for r in S18)}
    out['A75']={'linhas':len(S18),'nomes':len(en),'faixas':dict(C.Counter(r['f'] for r in S18)),'categorias_isentas':dict(C.Counter(r['cat'] for r in S18 if r['f']=='I')),'corte':str(cut),'sem_admissao':sum(not r['adm'] for r in S18),'arquivos':fc,'controle':{f:[len(z:=[r for r in K if r['f']==f and r['adm'] and r['adm']<=cut]),sum(r['n'] in en for r in z)] for f in 'IPC'}}
    outside=[r for r in iso if stage(r['n'])=='fora'];rem=[r for r in outside if r['cat'].startswith('REMID') and adstage(r['n'])=='depois_corte'];years=C.Counter(min(x['adm'] for x in kn[r['n']] if x['adm']).year for r in rem)
    ix18=near_index(S18);rnd=random.Random(1);control=rnd.sample([r for r in iso if r['n'] in en],1200)
    out['A76']={'presentes':len(iso)-len(outside),'fora':len(outside),'fora_categoria':dict(C.Counter(r['cat'] for r in outside)),'so_pagante':dict(C.Counter(r['cat'] for r in iso if stage(r['n'])=='pagante')),'admissao':dict(C.Counter(adstage(r['n']) for r in outside)),'remidos':{'n':len(rem),'anos':{'2018_a_2020':sum(years[y] for y in [2018,2019,2020]),'2021':years[2021],'2022':years[2022],'2023':years[2023]},'em2025':sum(r['n'] in n25 for r in rem),'isento_base':sum(any(b['f']=='I' for b in bn[r['n']]) for r in rem),'pagante_base':sum(bool(bn[r['n']]) and not any(b['f']=='I' for b in bn[r['n']]) for r in rem)},'parecido':sum(near(r,ix18) for r in outside),'controle':sum(near(r,ix18) for r in control)/1200}
    i24={r['n'] for r in K if r['f']=='I'};i25={r['n'] for r in L25 if f25(r['n'])=='I'};new=[r for r in iso if r['n'] not in i24 and not any(b['f']=='I' for b in bn[r['n']])];entr={r['n']:r for r in iso if r['n'] not in i25}
    out['A77']={'sem_titulo':dict(C.Counter(stage(r['n']) for r in new)),'entraram':dict(C.Counter(stage(r['n']) for r in entr.values())),'C_sem_contrato_2018':sum(r['n'] in en for r in absent),'C_fora_duas_2018':sum(r['n'] in en for r in cs if novel(r)),'P_fora_duas_2018':sum(r['n'] in en for r in LO if r['f']=='P' and novel(r))}
    births=C.defaultdict(set)
    for r in S18:
        if r['f']=='I' and r['birth']:births[r['n']].add(r['birth'])
    day=date(2026,12,12)
    def age(d):return day.year-d.year-((day.month,day.day)<(d.month,d.day))
    unique=[(r,next(iter(births[r['n']]))) for r in iso if len(births[r['n']])==1];old=[(r,d) for r,d in unique if age(d)>=100]
    out['A78']={'com_data':len(unique),'sem_data_unica':len(iso)-len(unique),'faixas':[sum(age(d)<=89 for r,d in unique),sum(90<=age(d)<=99 for r,d in unique),sum(100<=age(d)<=109 for r,d in unique),sum(age(d)>=110 for r,d in unique)],'centenarios':[len(old),sum(r['n'] in kn for r,d in old),sum((d.day,d.month)==(1,1) for r,d in old),sum(d.year==1900 for r,d in old)],'referencia_2018':[sum(len(v)==1 for v in births.values()),sum(len(v)==1 and age(next(iter(v)))>=100 for v in births.values())]}
    bb=C.defaultdict(set)
    for r in B:
        if r['birth']:bb[r['n']].add(r['birth'])
    withdate=[r for r in iso if bb[r['n']]];minor=[r for r in withdate if all(age(d)<18 for d in bb[r['n']])]
    out['A80']={'base':[len(B),sum(bool(r['birth']) for r in B)],'todos_2000':all(r['birth'].year>=2000 for r in B if r['birth']),'isentos':[len(withdate),len(minor),sum(any(k['adm'] and k['adm']<min(bb[r['n']]) for k in kn[r['n']]) for r in minor)]}
    # onze frentes: cobertura e revocação por segunda chave; não depende de nome.
    cpfindex=C.defaultdict(set)
    for r in B:
        if len(r['cpf'])>=5:cpfindex[r['cpf'].lstrip('0')].add(r['n'])
    eligible=[r for r in L25 if len(r['cpf'])>=6 and cpfindex.get(r['cpf'].lstrip('0'))]
    cov=[r for r in K if r['f']=='C'];rate=sum(r['n'] not in bn for r in cov)/len(cov);se=math.sqrt(rate*(1-rate)/len(cov))
    out['identidade_cobertura']={'cpf_sem_nome':[len(eligible),sum(r['n'] in cpfindex[r['cpf'].lstrip('0')] for r in eligible)],'C_caderno':[len(cov),sum(r['n'] not in bn for r in cov)],'esperados_em_2074':[rate*2074,(rate-1.96*se)*2074,(rate+1.96*se)*2074],'remido_taxa':[53,1699,2074*53/1699]}
    movements={f:{'antes':sum(r['f']==f for r in L04),'depois':sum(r['f']==f for r in LO),'linhas_saem':sum((c04-co)[r['n']] for r in {x['n']:x for x in L04 if x['f']==f}.values()),'linhas_entram':sum((co-c04)[r['n']] for r in {x['n']:x for x in LO if x['f']==f}.values())} for f in 'CPI'}
    out['A61']=movements
    gone=[r for r in L04 if r['f']=='C' and r['n'] not in co];total=C.Counter(status(r['n']) for r in L04 if r['f']=='C');gcnt=C.Counter(status(r['n']) for r in gone);g=total['sem_contrato']+total['encerrado'];a=gcnt['sem_contrato']+gcnt['encerrado'];b=len(gone)-a;other=sum(total.values())-g;p=(a+b)/(g+other);z=(a/g-b/other)/math.sqrt(p*(1-p)*(1/g+1/other))
    out['A70']={'sai_grupo':[a,g],'sai_demais':[b,other],'z':z,'p':math.erfc(abs(z)/math.sqrt(2)),'situacoes':dict(gcnt)}
    out['modelo']=model()
    out['manifesto']={'arquivos':0,'hash_ok':0,'ausentes':0}
    for r in csv.DictReader((F/'MANIFESTO.csv').open()):
        out['manifesto']['arquivos']+=1;p=F/r['arquivo']
        if not p.exists():out['manifesto']['ausentes']+=1
        else:out['manifesto']['hash_ok']+=hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    out['privacidade']=privacy(B+K+L25+L04+LO+S18)
    (OUT/'resultados.json').write_text(json.dumps(mask(out),ensure_ascii=False,indent=2)+'\n')
    print('Auditoria independente concluída; somente agregados mascarados em resultados.json.')

def model():
    rows=list(csv.DictReader((ROOT/'dados/apuracao_urnas.csv').open()));blocks={f:C.Counter() for f in 'IPC'};sep={u:C.Counter() for u in (3,9)};totals=C.Counter()
    for r in rows:
        if not r['votos']:continue
        totals[r['eleicao']+' '+r.get('data','')]+=int(r['votos'])
        if r['eleicao']!='2025':continue
        u=int(r['urna']);f='I' if u<=2 else 'P' if u<=8 else 'C';k='s' if r['candidato'].startswith('Chapa 20') else 'o' if r['candidato'].startswith('Chapa') else 'nb';blocks[f][k]+=int(r['votos'])
        if u in sep:sep[u][k]+=int(r['votos'])
    denomin={'I':2996,'P':1082,'C':2084};extra={'I':0,'P':758,'C':670};apt={'I':3324,'P':1192,'C':2074}
    rates={};shares={};valids={}
    for f in 'IPC':
        cnt=blocks[f];v=sum(cnt.values());ls=v-(sum(sep[3].values()) if f=='P' else sum(sep[9].values()) if f=='C' else 0)
        rates[f]=(ls/denomin[f],v/(denomin[f]+extra[f]));shares[f]=cnt['s']/(cnt['s']+cnt['o']);valids[f]=(cnt['s']+cnt['o'])/v
    def calc(pos=.5,d=0,apt=apt):
        S=O=V=0
        for f in 'IPC':
            v=apt[f]*(rates[f][0]+pos*(rates[f][1]-rates[f][0]));s=min(1,max(0,shares[f]+d));S+=v*valids[f]*s;O+=v*valids[f]*(1-s);V+=v
        return O-S,O,S,V
    D,O,S,V=calc();votes=O+S;group=932*sum(rates['C'])/2;sv=group*valids['C'];sim={}
    for sd in [.02,.05,.08,.12]:
        rng=random.Random(26);n=20000;wins=0
        for _ in range(n):
            bal,oo,ss,v=calc(rng.random(),rng.gauss(0,sd));vv=round(oo+ss);p=ss/(oo+ss);sit=round(rng.gauss(vv*p,math.sqrt(vv*p*(1-p))));wins+=vv-2*sit>0
        sim[str(sd)]=wins/n
    z=(148/251-305/515)/math.sqrt((453/766)*(313/766)*(1/251+1/515))
    return {'central':{'saldo':D,'oposicao':O,'situacao':S,'votantes':V,'grupo_comparece':group,'grupo_parte_situacao':shares['C']},'A73':{'simulacoes':sim,'perda_abstencao':D/O,'perda_migracao':D/(2*O),'votos_migram':D/2,'deslocamento':D/(2*votes),'voto_grupo_zera':shares['C']+D/(2*sv),'separado9':D+sep[9]['o']-sep[9]['s'],'separado3e9':D+sum(x['o']-x['s'] for x in sep.values())},'A50':{'z':z,'p':math.erfc(abs(z)/math.sqrt(2)),'IC_diferenca_pp':[(148/251-305/515-1.96*math.sqrt((148/251)*(103/251)/251+(305/515)*(210/515)/515))*100,(148/251-305/515+1.96*math.sqrt((148/251)*(103/251)/251+(305/515)*(210/515)/515))*100]},'votantes_historicos':dict(totals),'delta_lista':D-calc(apt={'I':3365,'P':1233,'C':2180})[0],'coeficientes':{f:(sum(rates[f])/2)*valids[f]*(1-2*shares[f]) for f in 'IPC'}}

def privacy(rs):
    # Automato Aho-Corasick: nomes completos normalizados, sem gravar chaves.
    names={r['n'] for r in rs if len(r['n'])>=12 and len(r['tok'])>=2};nodes=[{}];fail=[0];ends=[set()]
    for key in names:
        i=0
        for ch in key:
            if ch not in nodes[i]:nodes[i][ch]=len(nodes);nodes.append({});fail.append(0);ends.append(set())
            i=nodes[i][ch]
        ends[i].add(key)
    q=C.deque(nodes[0].values())
    while q:
        i=q.popleft()
        for ch,j in nodes[i].items():
            q.append(j);k=fail[i]
            while k and ch not in nodes[k]:k=fail[k]
            fail[j]=nodes[k].get(ch,0);ends[j]|=ends[fail[j]]
    paths=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0');hits={};cpfs={};emails={};textcount=0
    def validcpf(s):
        x=[int(c) for c in re.sub(r'\D','',s)]
        if len(x)!=11 or len(set(x))==1:return False
        return all((sum(x[i]*(n+1-i) for i in range(n))*10%11)%10==x[n] for n in [9,10])
    for rel in paths:
        if not rel:continue
        data=(ROOT/rel).read_bytes()
        try:txt=data.decode('utf-8')
        except UnicodeDecodeError:continue
        textcount+=1;txt=re.sub('<[^>]*>',' ',txt) if rel.endswith('.html') else txt;stream=norm(txt);state=0;found=set()
        for ch in stream:
            while state and ch not in nodes[state]:state=fail[state]
            state=nodes[state].get(ch,0);found|=ends[state]
        if found:hits[rel]=len(found)
        cand=re.findall(r'(?<!\d)\d{3}\.?\d{3}\.?\d{3}[-.]?\d{2}(?!\d)',txt);v={s for s in cand if validcpf(s)}
        if v:cpfs[rel]=len(v)
        e=set(re.findall(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',txt))
        if e:emails[rel]=len(e)
    return {'arquivos_texto':textcount,'arquivos_com_nome_de_fonte':hits,'arquivos_com_cpf_valido':cpfs,'arquivos_com_email':emails,'limite':'Nome de fonte pode ser candidato público. Varredura não prova ausência de título ou nascimento sem contexto. Nenhum identificador é emitido.'}

if __name__=='__main__':main()
