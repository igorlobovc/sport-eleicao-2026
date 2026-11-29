"""Varredura contextual, sem imprimir valores pessoais ou linhas de arquivos."""
import json,re,subprocess
from pathlib import Path
import auditar as a

def run():
    B,*_=a.read();known={r['email'].casefold() for r in B if r.get('email')};names={r['n'] for r in B};results={};files=subprocess.check_output(['git','ls-files','-z'],cwd=a.ROOT).decode().split('\0');birth={};titles={};masked={};same_email={}
    for rel in files:
        if not rel:continue
        txt=(a.ROOT/rel).read_text(encoding='utf-8');lines=txt.splitlines();bc=tc=mc=0
        for line in lines:
            # Datas ao lado da palavra nascimento; revisar a semântica antes de chamar de vazamento.
            if re.search(r'(?:nascimento|birth|nasc)[^\n]{0,50}(?:\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2})',line,re.I):bc+=1
            if re.search(r'(?:t[íi]tulo|matr[íi]cula)\s*[:=,;]\s*["\']?\d{5,}',line,re.I):tc+=1
            if re.search(r'(?:\*{2,}|[xX]{2,})[.\s-]*\d{3}[.\s-]*\d{3}|\d{3}\.\d{3}\.[*xX]{2,}',line):mc+=1
        emails=set(re.findall(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',txt))
        matches=sum(e.casefold() in known for e in emails)
        if matches:same_email[rel]=matches
        if bc:birth[rel]=bc
        if tc:titles[rel]=tc
        if mc:masked[rel]=mc
    results={'arquivos':len(files)-1,'candidatos_contextuais_nascimento':birth,'candidatos_contextuais_titulo_matricula':titles,'candidatos_cpf_mascarado':masked,'emails_que_tambem_constam_na_base':same_email,'fontes_nominais_versionadas':[p for p in files if p.startswith('fontes/') and p not in ['fontes/LEIA-ME.md','fontes/MANIFESTO.csv']]}
    (Path(__file__).parent/'privacidade.json').write_text(json.dumps(a.mask(results),ensure_ascii=False,indent=2)+'\n')
    print('Varredura contextual concluída; valores pessoais não são emitidos.')
if __name__=='__main__':run()
