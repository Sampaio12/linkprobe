# TESTES.md — LinkProbe 1.0.0

Runner: `python3 -m unittest discover -s tests` — **40/40 PASSOU** (26 originais + 14 de regressão da auditoria independente).

| ID | Descrição | Esperado | Obtido | Status |
|---|---|---|---|---|
| T01–T07 | classify (anchor/mailto/tel/data/external/internal) e esquemas maiúsculos | kinds corretos | corretos | PASSOU |
| T08–T14 | extração MD/HTML/imagem/título/dedupe, fence ``` e ~~~, código inline, destino `<...>` e nome com parênteses, URL nua em .rst | só links reais | idem | PASSOU |
| T15–T20 | check interno ok/quebrado, âncora ok/ausente (incl. arquivo sem âncoras), %20, ignore | broken só no que falta | idem | PASSOU |
| T21–T25 | config: defaults, chave desconhecida, regex inválida, arquivo ausente, bool rejeitado | ValueError/exit 2 | idem | PASSOU |
| T26–T31 | CLI: exit 0/1/2, extract, JSON, --output, --workers fora da faixa, --ignore inválido nomeado | exits documentados | idem | PASSOU |
| T32–T33 | report: escape HTML e summary | sem `<script>` cru | idem | PASSOU |
| T34–T40 | regressões da auditoria: slug acentuado GitHub, âncora em alvo sem âncoras, absoluto resolvido na raiz do scan, extensão não suportada | comportamento corrigido | reproduções do auditor re-executadas OK | PASSOU |

Demo real: `linkprobe check examples/site` → 9 links, 6 ok, 1 broken (intencional), 2 skipped, exit 1 — saída em docs/demo-output.txt.
Auditoria independente: rodada 1 REPROVOU com 1 Alta + 4 Médias + 7 Baixas; todas corrigidas com testes de regressão e reproduções re-executadas.
