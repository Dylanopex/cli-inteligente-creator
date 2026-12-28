# Lições de campo e verificações específicas (referência)

Casos de projetos anteriores que não cabem no corpo enxuto da skill. Carregue quando o CLI for
desses tipos; a regra geral já está no SKILL.md.

## Pitfalls de outros projetos

- **Port de lógica JS→Python: procurar antes a mesma conta já no gerador.** Antes de criar módulo
  novo de port, grepar o gerador por onde os mesmos deltas já são assados (ex.: `_bake_panel`/
  `_bake_padroes` no `bm_cli.py`); portar/estender em vez de duplicar. Testar contra valores derivados
  da fórmula, nunca contra fixture antigo que pode estar defasado.
- **Delegar a modelo local: 1 bloco = 1 arquivo-alvo e critério de aceite.** Brief com 5 subtarefas
  faz o subagente entrar em ciclo de leitura (visto: 45 min repetindo `read_file`/`terminal` em
  loop, 0 arquivos escritos); escrever no brief "máximo 3 leituras antes de editar; >8 chamadas sem
  editar = pare e devolva o que tem". O brief tem que ser autossuficiente (o subagente não vê a conversa).
- **Modelo local com contexto gigante + outro modelo residente derruba o Metal**: `llama-server` com
  `--ctx-size` 746k e KV q8 respondeu `Insufficient Memory`/`Compute error` durante 19 retries;
  baixar o contexto no `window_overrides.json`/`presets.ini` (~65536) e reiniciar o router resolveu.
  Resposta runaway (20k+ tokens, `finish_reason=length`) também acontece: matar o child
  `llama-server` e deixar o retry do cliente; conferir em `git status`/diff se o arquivo foi
  realmente escrito (relato do subagente não é prova).
- **Testes que travam lista exata de IDs ou textos de UI/HTML**: ao adicionar um ID novo (menu,
  botão, campo), o teste que compara a lista exata quebra. Estender a lista esperada no mesmo commit
  e documentar os IDs novos. Em auditoria de qualquer diff que mexa em template/HTML/JS: rodar esse
  teste primeiro e conferir que os IDs antigos continuam na ordem.
- **Falha dupla no mesmo bloco em modelo local = fallback declarado.** Depois de 2 falhas da rota mais
  alta (ex.: `qwen-hard`) no mesmo bloco, não insistir na 3ª: o orquestrador/supervisor assume a
  escrita ou troca de rota, registra `causa` (model/spec/env) no ledger e re-testa de fora. Sem
  registro não é fallback, é atalho.
- **Fixture de ouro só vale se saiu do código atual.** Snapshot de sample gerado antes de uma mudança
  de defaults (ex.: `estado_inicial_exemplo.json` com fx antigo) reprova regressão falsa. Capturar o
  baseline rodando antes de editar, ou comparar contra fórmula/constantes; em auditoria, se não
  existe teste de "chamada sem argumento = idêntico ao atual", pedir um.
- **Hermes: skill recém-criada pode não aparecer em `skills_list` na mesma sessão** (loader cacheado);
  o índice costuma atualizar após instalar, e se não aparecer use `/reload skills` (CLI/TUI) ou sessão nova.
- **Hermes one-shot delegation**: ao entregar a criação de um CLI a um agente Hermes em sessão
  one-shot (`hermes -z` ou `hermes chat --oneshot`), suba antes `delegation.oneshot_max_children`
  (default 2) para o número de blocos planejado, no perfil que delega: cada bloco via `delegate_task`
  consome a cota e, ao estourar (`Delegation budget ... exhausted (2/2 subagents used)`), o agente
  faz o resto inline ou cai para o CLI pago fora da escada. Confira também nesse perfil
  `local_runtime.enabled: true` (o switch é por perfil mesmo com o default ligado) e o provider das
  rotas locais no config dele (ex.: glimmer-local com base_url); sem isso as rotas
  `llamacpp`/`glimmer` falham com `local model server is turned off` e o ledger só registra fail cause=env.
- **`uv tool install` aceita um pacote por vez** (`uv tool install ruff`, depois
  `uv tool install mypy`); dois nomes juntos dão `unexpected argument`.
- **`skill_manage` escreve só no perfil ativo.** Para dar a skill a outro perfil/agente (ex.:
  `command-code`), copie a pasta inteira para `~/.hermes/profiles/<nome>/skills/<categoria>/<skill>/`
  e confirme com `diff -r`.

## Verificações específicas (quando o caso for)

- [ ] CLI que dirige GUI: aceite real numa janela inócua (ex.: `open -a TextEdit /tmp/te_doc.txt`;
  nunca a janela do Hermes em sessão ativa), conferindo o efeito pela árvore AX
  (`cua-driver call get_window_state`) e não só pelo 204; aba oculta de Chromium headless não roda o
  poll JS (`document.hidden`), então teste o polling por HTTP puro e digite com ~0,8 s de pausa
  depois do clique.
- [ ] IDs/strings novos de UI/HTML entraram junto com a atualização do teste de lista exata.
- [ ] Fallback por 2 falhas de modelo local registrado (rota, causa, evidência) antes de assumir a escrita.
