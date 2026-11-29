# Versões dos verificadores de revisão

`f10_identidades.py` e `f10_painel_dossie.py` documentam a auditoria de 28/11 e o esquema anterior às renomeações de campos. Sua versão-alvo reproduzível é `beb1965`; executar no checkout isolado desse commit, com as mesmas fontes locais. No esquema posterior, as chaves antigas foram retiradas: não interpretar `KeyError` como falha da apuração. Os scripts históricos são preservados como evidência, sem reescrever sua crítica.

Para o esquema corrente, usar os testes em `testes/`, incluindo a validação explícita das duas unidades de Isentos. Os scripts de `codex/` usam leitores independentes; seus JSON registrados documentam a primeira auditoria, não uma atualização automática do checkout corrente.
