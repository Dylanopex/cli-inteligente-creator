# Contrato ambíguo, trabalho paralelo e relatório final

Detalhe das regras resumidas em `SKILL.md`. Ler antes de despachar ou executar tarefa de CLI, em especial quando houver mais de um agente em paralelo.

## 1. Antes de codar: decisões e ambiguidades

Ao ler o brief/contrato, antes de tocar em arquivo, produza uma lista curta com:
- decisões já fechadas pelo contrato;
- dúvidas em aberto e regras que se cruzam.

Se o texto admite duas leituras, pare e pergunte ao dono. Exemplos reais de ambiguidade:
- uma palavra cai em duas classes ao mesmo tempo (`cada quilo`: conector e unidade?);
- ordem de `if`s: um template contém `cada` e `quilo`; qual teste vem primeiro?;
- índice 0-based ou 1-based em lista que espelha tabela;
- campo opcional no schema: existe? pode faltar? se citado, valida existência?;
- span contíguo que pode virar um `replace` único ou vários.

Escolher a leitura mais natural em silêncio é o caminho para bug que passa nos testes de exit code.

## 2. Condições no mesmo campo

Classificação, fallback e prioridade precisam de ORDEM explícita no contrato:

> "Se X, então classe A mesmo com Y; senão se Y, descarta; senão classe B."

Repita a ordem no plano e teste cada ramo. Se o brief não fechar a ordem, pergunte antes de implementar.

## 3. Trabalho paralelo com worktrees

- Um `git worktree` + branch por agente, todos a partir de um commit limpo. Nunca dois agentes na mesma working tree.
- Ownership disjunto: cada agente só toca no(s) arquivo(s) listados no brief.
- Documentação central (`README.md`, `agent.md`, `Intelligence_Log.md`) não é editada em branch paralelo: o integrador escreve e commita a doc final depois do merge. Se o brief autorizar uma seção no `agent.md`, ela entra só no fim do arquivo, sem tocar no resto.
- O worktree termina limpo: sem `__pycache__`/`.pyc`, sem jobs ou estado de runtime, sem arquivo fora do escopo; um commit na branch com mensagem clara. Não fazer merge, não trocar de branch, não fazer push.
- O integrador faz merge numa branch principal local e testa as emendas num clone novo (não no worktree do agente), conferindo efeito real (string, JSON, arquivo), não só exit 0.

## 4. Dependência entre módulos (agente isolado)

Se o seu módulo depende de outro branch ainda não mergeado:
- congele no plano assinatura, ordem de parâmetros, defaults e campos de retorno;
- implemente contra esse contrato, sem inventar stubs e sem alterar arquivo de outro agente;
- teste o que a sua camada permite: parsing, helpers, casos sintéticos;
- declare no relatório: `nao_verificado: ["end-to-end X (depende de Y)"]`;
- nunca apresente como testado o que só rodou por leitura ou simulação.

## 5. Convenções de saída JSON e escrita

- Índice que espelha linha/item de tabela é **1-based** (`item`, `linha`), igual ao resto do projeto. Não invente 0-based nem misture bases no mesmo relatório.
- Classificações de diferença/status devem ser mutuamente exclusivas ou ter **prioridade declarada** (se o span é só conector, não marque também quantidade/unidade).
- Ordem de arrays e de chaves é determinística (ordem de entrada; depois `(-len(chave), chave)` quando a ordem de aplicação importa).
- Campo opcional que aponta para arquivo: se presente, valide existência e tipo na entrada; campo só de referência fica explícito como não lido.
- Todo campo aninhado novo entra com exemplo preenchido no README e teste `json.loads` real.

## 6. Modelo de brief para agente paralelo

```
Papel/perfil: ...
Worktree/branch (caminho absoluto): ...
Arquivo(s) permitidos (SOMENTE): ...
NÃO editar: README/agent.md/Intelligence_Log/regras/base.json/corpus/outros arquivos; não fazer merge/push.
Plano/contrato: ler <caminho>, seção X.
Decisões fechadas: ... (condições na ordem)
Ambiguidades conhecidas: ...
Interfaces cruzadas congeladas: assinatura(...), retorno com campos ...
Testes obrigatórios (em cópia de teste, nunca no worktree): comando -> critério
Commit: um único, na branch, mensagem clara.
Relatório final: status, files_changed, commit, tests, nao_verificado, decisions, deviations.
```

## 7. Modelo de relatório final do agente

```
{
  "status": "ok|parcial|bloqueado",
  "files_changed": ["..."],
  "commit": "<hash>",
  "tests": ["comando real -> resultado real"],
  "nao_verificado": ["end-to-end X (depende de Y)"],
  "decisions": ["decisão tomada fora do contrato, para aprovação"],
  "deviations": ["desvio do plano e motivo"]
}
```

Separar "Testado" de "Não verificado" é obrigatório: o integrador usa essa separação para saber o que ainda falta rodar após o merge.

## 8. Checklist do integrador pós-merge

- [ ] Todas as branches merged sem conflito; docs centralizados fora das branches.
- [ ] Clone novo da main após merge; `py_compile`/lint; `--help`, `--version`, `doctor --json`.
- [ ] Testes reais de cada dimensão nova; corpus/golden byte a byte quando existir.
- [ ] Casos de rejeição/erro e ausência de estado residual.
- [ ] Commits finais na main com docs; registrar rodada no log/agent.md.
