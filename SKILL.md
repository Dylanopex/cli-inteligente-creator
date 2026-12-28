---
name: cli-inteligente-creator
description: "Cria CLIs agent-first, rápidas e verificáveis."
license: MIT
compatibility: "macOS, Linux"
metadata:
  author: "Savio (Dylan), Hermes Agent"
  version: 0.2.8
  hermes:
    tags: [cli, scripts, python, node, rust, go, agent-first]
    related_skills: [test-driven-development, requesting-code-review, systematic-debugging]
---

# CLI Inteligente Creator

Cria CLIs duráveis, agent-first e otimizadas: contrato estável em JSON, comando `doctor`, verbos estreitos de leitura e escrita, startup rápido e testes de contrato. Cobre Python, Node/TS, Rust e Go. Não cobre GUI, MCP server nem script descartável.

## When to Use

- Dylan pede CLI, comando instalável, ou "transforma esse script em ferramenta".
- Automação que será rodada por ele ou por agente, de qualquer diretório.
- Modernizar CLI existente para JSON estável, exit codes, dry-run e doctor.
- Auditar, revisar ou otimizar CLI existente (seção Auditoria de CLI existente).
- Não use para: script one-off de uma execução; MCP server (use `mcp-builder` + `official/mcp/fastmcp`); wizard de setup humano (`official/devops/setup-wizard-generator`); bash curto sem JSON.

## Setup ao instalar (primeiro uso)

Numa máquina nova, ANTES de codar: leia `references/setup.md` e rode o checklist (checar o que falta com `hermes skills list`, `hermes plugins list`, `manage_connections status`, `command -v playwright-cli ffmpeg`). Liste o que falta e **peça ao dono para instalar** (ou instale direto se ele mandou). Não comece com dependência faltando.

## Prerequisites

Confira o toolchain antes de escolher runtime, via `terminal`:

```bash
python3 --version; /opt/homebrew/bin/python3 --version; node --version; pnpm --version; cargo --version; go version; command -v uv
```

- Nesta máquina: Node 26 + pnpm 12, cargo 1.100, Go 1.27, Python 3.9.6 no PATH e Python 3.15.3 no Homebrew (`/opt/homebrew/bin/python3`). `uv` 0.14.0, `ruff` 0.17.8, `mypy` 2.5.0, `shellcheck` 0.12.0 e `bats` 1.14.0 instalados (brew, `uv tool`). Em outra máquina: `brew install uv shellcheck bats-core` e `uv tool install ruff` (um pacote por vez).
- Regra de runtime: reuse o toolchain presente; só instale outro quando o ganho for material. Matriz em `references/stacks.md`.
- **Dependência faltando ou desatualizada: proponha instalar/atualizar na hora**, antes de contornar com o que existe — Dylan trata isso como o mínimo esperado. Cheque versões (`brew outdated`, `npm outdated -g --depth=0`, `pip list --outdated`, `uv tool list`) e proponha o fix no mesmo turno: pip --user ou `uv pip --python ... --break-system-packages`, `npm install -g <pkg>@latest`, `brew upgrade`. Nesta máquina convivem Python 3.9.6 do PATH (`/usr/bin/python3`), 3.14.9 do venv Hermes e 3.15.3 do Homebrew — confira qual tem a lib pedida antes de dizer que falta; browsers baixam com `python3 -m playwright install chromium` e um pip antigo pode exigir um build específico de browser.
- API de biblioteca (typer, click, commander, clap, SDK): consulte o MCP Context7 antes de codar (`mcp__context7__resolve_library_id`, depois `query_docs`); não confie de memória numa versão antiga.
- Convenção: código em `~/clis/<nome>/`; binário final em `~/.local/bin/` (já no PATH).

## Quick Reference

- Contrato completo, envelope JSON, exit codes, auth e companion skill: `references/contrato.md`.
- Skeleton Python sem dependências (stdlib, roda no 3.9+): `templates/cli_skeleton.py`.
- Empacotamento: `templates/pyproject.toml`, `templates/Makefile`.
- Stack por caso e orçamentos de performance: `references/stacks.md`.
- Checklist de auditoria de CLI existente: seção **Auditoria de CLI existente** abaixo.
- Complementos (skills, plugins, MCPs, hub/externos): `references/complementos.md`.
- Setup em máquina nova (o que checar e instalar antes de codar): `references/setup.md`.

## Procedure

1. **Intake (fonte, jobs, nome, auth)**
   Identifique fonte (OpenAPI, docs, curl do DevTools, SDK, app web, script existente), jobs literais (`list drafts`, `download failed job logs`, `search messages`), nome do binário e auth. Cheque o nome com `command -v <nome>`; se já existe, escolha outro. Leia o código-fonte com `read_file`/`search_files`; não presuma endpoints.
   Concluído quando: jobs, fonte, nome e auth estão explícitos e Dylan confirmou.

2. **Contrato do comando antes de codar**
   Esboce no chat e tenha aprovado: `--help`, `--version`, `doctor --json`, discovery (contas/workspaces/repos), resolve (nome/URL/slug para ID estável), leitura (`list`/`get` com `--limit` e cursor), escrita estreita (um verbo por ação, com `--dry-run`/`--preview`), escape hatch (`request`/`api`), `--json` em todo comando que devolve dado. Nunca exponha só `request`.
   Concluído quando: contrato escrito no chat e aprovado, com nome de cada comando e formato JSON.

3. **Auth e config**
   Precedência: env var padrão do serviço, depois `~/.config/<nome>/config.toml` (ou `~/.<nome>/config.toml`), depois flag `--api-key` só para teste pontual. Nunca imprima token; `doctor --json` informa `auth_source` e o passo que falta; config com permissão 0600; erros e logs redigem segredos.
   Concluído quando: `doctor --json` roda sem token (reporta missing) e com token (reporta a fonte).

4. **Implementação em camadas**
   Separe: `cli` (parsing/help/exit), `settings` (objeto imutável validado antes da rede), `service` (domínio testável sem Click/Typer), `transport` (HTTP/DB), `report` (humano vs JSON). Parta de `templates/cli_skeleton.py` ou `templates/pyproject.toml` conforme o stack. Antes de escrever contra uma biblioteca, confirme a API atual no Context7.
   Performance: imports pesados dentro da função (startup Python < 300 ms, binário nativo < 100 ms); `list` sempre limitado (`--limit` default <= 50, `--fetch-all` explícito); timeout default 15 s; retry só em idempotente (429/5xx, <= 3 tentativas, backoff + jitter); concorrência <= 8; streaming acima de 1000 itens; cache opt-in (`--cache`), nunca silencioso; sem N+1, pagine com `--cursor`/`--limit`.
   Concluído quando: camadas separadas, todo comando de rede tem timeout, e escrita nenhuma acontece sem `--dry-run` ou confirmação.

5. **Instalação no PATH**
   Python: console script em `[project.scripts]` e `uv tool install --editable .` (ou `make install-local`). Node: `bin` no package.json, build, link global ou wrapper em `~/.local/bin`. Rust/Go: `cargo install --path .` ou `make install-local` copiando o binário para `~/.local/bin`.
   Concluído quando: `command -v <nome>` acha o binário e `<nome> --help` roda de `/tmp`.

6. **Verificação e medição**
   Rode e registre o resultado real: `<nome> --help`; flag inválida sai 1; config ausente dá mensagem clara; `<nome> doctor --json`; `--json` de leitura validado com `python3 -m json.tool`; escrita com `--dry-run`; 1 chamada de leitura real quando houver credencial; Ctrl+C limpo (130); `time <nome> --version` para startup; teste do entry point instalado; `ruff`/`mypy` se disponíveis; pytest para request builders, paginação, schema JSON e exit codes.
   Concluído quando: todos os itens passaram e o startup está no orçamento (ou a exceção está anotada).

7. **Companion skill e README**
   Crie a skill de uso com `skill_manage(action="create")` em `~/.hermes/skills/<nome>/SKILL.md` (template em `references/contrato.md`): como verificar instalação, primeiro comando, auth, discovery, caminho seguro de leitura, escrita/dry-run, escape hatch, o que não fazer sem aprovação, 3 exemplos copiáveis. No README, documente a política JSON (envelope, sucesso, erro, exemplo por família).
   Concluído quando: a skill de uso existe, cita comandos reais testados, e a sessão seguinte opera o CLI só lendo ela.

## Auditoria de CLI existente

Use quando Dylan pedir para revisar, melhorar ou otimizar um CLI que já existe, ou acelerar um comando instalado. Não edite antes de entregar o relatório e receber aprovação.

1. **Localizar e identificar**
   `command -v <nome>` para achar o binário; leia `pyproject.toml`/`package.json`/`Cargo.toml`/`go.mod` e o entry point com `read_file`/`search_files`; rode `<nome> --version`.
   Concluído quando: entry point, runtime, versão e origem (repo ou instalado) estão identificados.

2. **Medir o estado atual sem alterar nada**
   Rode `<nome> --help`, `<nome> doctor --json` (se existir), `time <nome> --version`, e um comando de leitura com `--json` validado por `python3 -m json.tool`. Guarde os números de startup.
   Concluído quando: startup em ms e saídas atuais estão registrados como baseline.

3. **Auditar contra o contrato (`references/contrato.md`)**
   Verifique: superfície de comandos (discovery, resolve, leitura limitada, escrita estreita, dry-run, escape hatch), envelope `{ok, data, error, meta}`, exit codes 0/1/2/130, auth env → config → flag com 0600, redação de segredos, timeout em toda chamada de rede, retry só em idempotente, concorrência e paginação limitadas, `--yes`/TTY, startup dentro do orçamento do stack.
   Concluído quando: cada item tem veredito `ok`, `falta` ou `quebrado`, com evidência (arquivo:linha ou saída real).

4. **Ler o código em camadas**
   Siga entrypoint, settings, service, transport, report. Procure: import pesado no topo, escrita sem dry-run/confirmação, token em log/argv, retry em POST não idempotente, N+1, saída sem limite, chamada sem timeout, erro que engole exceção.
   Concluído quando: cada suspeita tem arquivo e linha citados.

5. **Testar bordas sem side effects**
   Flag inválida ou comando ausente (espera exit 1, mensagem em stderr), stdin não-TTY sem `--yes` (espera `CONFIRM_REQUIRED`), credencial ausente (espera mensagem e dica), `--json` de erro ainda é JSON puro no stdout, `--dry-run` não altera nada.
   Concluído quando: todos os casos acima foram rodados e classificados.

6. **Relatório priorizado antes de editar**
   Agrupe por severidade: P0 segurança/perda de dados (segredo vazado, escrita sem confirmação, delete amplo), P1 contrato (JSON quebrado, exit codes errados, sem timeout), P2 performance (startup acima do orçamento, list sem limite, N+1), P3 UX (help fraco, sem `--version`). Para cada achado: evidência, correção proposta e risco da correção.
   Concluído quando: Dylan recebeu o relatório e aprovou o que corrigir.

7. **Corrigir e medir de novo**
   Aplique só o que foi aprovado, um conjunto por vez; adicione um teste de regressão para cada P0/P1; reexecute o passo 6 do Procedure e meça startup antes/depois.
   Concluído quando: o relatório mostra antes/depois e a suíte de verificação passa.

## Complementos e conjuntos externos

Para elevar o nível do CLI: leia `references/complementos.md` — skills, plugins e MCPs com gatilho por item, skills do Hub e MCPs externos com identificador/comando de instalação, e catálogos do GitHub para garimpar. Carregue só o que o passo pede; não despeje catálogo inteiro em `~/.hermes/skills`.

## Entregar a skill pronta (para outra pessoa ou máquina)

Quando o CLI (ou esta skill) vai ser usado por outra pessoa:

1. **Zip da pasta**: `SKILL.md` + `references/` + `templates/`. O destino descompacta em `~/.hermes/skills/<categoria>/<nome>/` e abre sessão nova; `hermes skills list` deve mostrar como `local`. Em outro perfil, copie para `~/.hermes/profiles/<nome>/skills/<categoria>/`.
2. **GitHub**: repo com a pasta da skill (SKILL.md na raiz) → no destino `hermes skills tap add <owner>/<repo>`, `hermes skills search <nome>`, `hermes skills install <id> --yes`; ou clone direto para a pasta de skills. `hermes skills publish <path> --to clawhub|github` publica em registry.
3. **README para quem chega**: diga o que a skill pede no primeiro uso (`references/setup.md`) e, se o destino também roda Command Code, inclua a cópia adaptada em `cmd/<nome>/` (instala em `~/.commandcode/skills/<nome>/`; `cmd skills list` deve listar em Global).
4. **URL direta de um SKILL.md** (`hermes skills install https://raw.../SKILL.md`) baixa só o arquivo: as referências e os templates ficam para trás; para levar a pasta inteira use clone ou tap.
5. **Conferir o remoto**: `gh api repos/<owner>/<repo>/contents --jq '.[].name'` e a versão em `.../contents/SKILL.md` (base64 -d). Sem chave SSH registrada o push falha com `Permission denied (publickey)`: troque o remote para HTTPS e rode `gh auth setup-git` (detalhe na skill `github`).
6. Ao publicar versão nova, atualize as cópias locais (default, command-code, cmd) e confira com `diff -r`; a cópia do cmd permanece sem referências Hermes.

## Pitfalls
- **Port de lógica JS→Python: procurar antes a mesma conta já no gerador.** Antes de criar módulo novo de port, grepar o gerador por onde os mesmos deltas já são assados (ex.: `_bake_panel`/`_bake_padroes` no `bm_cli.py`); portar/estender em vez de duplicar. Testar contra valores derivados da fórmula, nunca contra fixture antigo que pode estar defasado.
- **Delegar a modelo local: 1 bloco = 1 arquivo-alvo e critério de aceite.** Brief com 5 subtarefas faz o subagente entrar em ciclo de leitura (visto: 45 min repetindo `read_file`/`terminal` em loop, 0 arquivos escritos); escrever no brief "máximo 3 leituras antes de editar; >8 chamadas sem editar = pare e devolva o que tem". O brief tem que ser autossuficiente (o subagente não vê a conversa).
- **Modelo local com contexto gigante + outro modelo residente derruba o Metal**: `llama-server` com `--ctx-size` 746k e KV q8 respondeu `Insufficient Memory`/`Compute error` durante 19 retries; baixar o contexto no `window_overrides.json`/`presets.ini` (~65536) e reiniciar o router resolveu. Resposta runaway (20k+ tokens, `finish_reason=length`) também acontece: matar o child `llama-server` e deixar o retry do cliente; conferir em `git status`/diff se o arquivo foi realmente escrito (relato do subagente não é prova).
- **Testes que travam lista exata de IDs ou textos de UI/HTML**: ao adicionar um ID novo (menu, botão, campo), o teste que compara a lista exata quebra. Estender a lista esperada no mesmo commit e documentar os IDs novos. Em auditoria de qualquer diff que mexa em template/HTML/JS: rodar esse teste primeiro e conferir que os IDs antigos continuam na ordem.
- **Falha dupla no mesmo bloco em modelo local = fallback declarado.** Depois de 2 falhas da rota mais alta (ex.: `qwen-hard`) no mesmo bloco, não insistir na 3ª: o orquestrador/supervisor assume a escrita ou troca de rota, registra `causa` (model/spec/env) no ledger e re-testa de fora. Sem registro não é fallback, é atalho.
- **Fixture de ouro só vale se saiu do código atual.** Snapshot de sample gerado antes de uma mudança de defaults (ex.: `estado_inicial_exemplo.json` com fx antigo) reprova regressão falsa. Capturar o baseline rodando antes de editar, ou comparar contra fórmula/constantes; em auditoria, se não existe teste de "chamada sem argumento = idêntico ao atual", pedir um.
- `python3` no terminal é 3.9.6: não use sintaxe 3.10+ (`match`, `X | Y`) sem venv do Homebrew/uv. Verifique o interpretador antes.
- Não use `-f` curto para duas opções (Typer/Click fica ambíguo).
- Comando interativo nunca bloqueia quando stdin não é TTY; ofereça `--yes` e defaults.
- Não esconda escrita em verbo amplo (`fix`, `sync`, `auto`); escrita é verbo nomeado com `--dry-run`.
- Não coloque dependência pesada no import de topo; startup é requisito.
- Não crie CLI com nome já ocupado no PATH; `command -v` primeiro.
- Skill recém-criada pode não aparecer em `skills_list` na mesma sessão (loader cacheado); neste desktop o índice se atualizou após instalar, e se não aparecer use `/reload skills` (CLI/TUI) ou sessão nova.
- Ao entregar a criação de um CLI a um agente Hermes em sessão one-shot (`hermes -z` ou `hermes chat --oneshot`), suba antes `delegation.oneshot_max_children` (default 2) para o número de blocos planejado, no perfil que delega: cada bloco via `delegate_task` consome a cota e, ao estourar (`Delegation budget ... exhausted (2/2 subagents used)`), o agente faz o resto inline ou cai para o CLI pago fora da escada. Confira também nesse perfil `local_runtime.enabled: true` (o switch é por perfil mesmo com o default ligado) e o provider das rotas locais no config dele (ex.: glimmer-local com base_url); sem isso as rotas `llamacpp`/`glimmer` falham com `local model server is turned off` e o ledger só registra fail cause=env.
- `uv tool install` aceita um pacote por vez (`uv tool install ruff`, depois `uv tool install mypy`); dois nomes juntos dão `unexpected argument`.
- `skill_manage` escreve só no perfil ativo. Para dar a skill a outro perfil/agente (ex.: `command-code`), copie a pasta inteira para `~/.hermes/profiles/<nome>/skills/<categoria>/<skill>/` e confirme com `diff -r`.
- SKILL.md carrega inteiro no contexto de toda sessão que a usa: mantenha o corpo enxuto (perto de 200 linhas) e mova profundidade para `references/<tópico>.md` com um ponteiro no corpo. O lint de skill acusa `oversized-body` quando passa disso.
- Cópias desta skill: default em `~/.hermes/skills/software-development/cli-inteligente-creator` (texto com ferramentas Hermes), perfil command-code em `~/.hermes/profiles/command-code/skills/software-development/cli-inteligente-creator`, e versão adaptada para o cmd em `~/.commandcode/skills/cli-inteligente-creator` (sem `terminal`/`skill_manage`/`~/.hermes`; companion skill em `~/.commandcode/skills/<nome>/`). Ao editar a default, sincronize as duas cópias e mantenha a do cmd sem referências Hermes; confirme com `diff -r` e `cmd skills list`.

## Verification

- [ ] Contrato aprovado por Dylan antes do código
- [ ] `doctor --json` e `--json` de leitura validam como JSON puro no stdout
- [ ] Escrita exige `--dry-run`/confirmação; auth nunca aparece em saída nem log
- [ ] `command -v <nome>` funciona e smoke test rodou de `/tmp`
- [ ] Startup medido contra o orçamento do stack
- [ ] Companion skill em `~/.hermes/skills/<nome>/` com 3 exemplos testados
- [ ] CLI que dirige GUI: aceite real numa janela inócua (ex.: `open -a TextEdit /tmp/te_doc.txt`; nunca a janela do Hermes em sessão ativa), conferindo o efeito pela árvore AX (`cua-driver call get_window_state`) e não só pelo 204; aba oculta de Chromium headless não roda o poll JS (`document.hidden`), então teste o polling por HTTP puro e digite com ~0,8 s de pausa depois do clique.
- [ ] Em auditoria: baseline de startup e relatório P0-P3 entregues antes de editar
- [ ] IDs/strings novos de UI/HTML entraram junto com a atualização do teste de lista exata
- [ ] Fallback por 2 falhas de modelo local registrado (rota, causa, evidência) antes de assumir a escrita
