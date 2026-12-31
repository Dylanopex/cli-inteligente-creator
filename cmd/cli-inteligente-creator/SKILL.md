---
name: cli-inteligente-creator
description: "Use em todo planejamento ou código de script e CLI."
license: MIT
metadata:
  author: "Savio (Dylan), Chrollo"
  version: "0.5.0"
---

# CLI Inteligente Creator

Cria CLIs duráveis, agent-first e otimizadas: contrato estável em JSON, comando `doctor`, verbos estreitos de leitura e escrita, startup rápido e testes de contrato. Cobre Python, Node/TS, Rust e Go. Não cobre GUI, MCP server nem script descartável.

## Regra Nível S, sempre ativa (Dylan)

Todo planejamento ou código de script começa com esta skill carregada e aplicada, sem esperar o Dylan pedir. Onde ela falhar num ponto da tarefa ou algo puder melhorá-la, corrija a cópia de trabalho na mesma tarefa, transforme a falha em lição em `Pitfalls` e sincronize as cópias (`~/.commandcode/skills/cli-inteligente-creator` e `~/.agents/skills/cli-inteligente-creator`); mudança relevante só sobe ao repositório GitHub `Dylanopex/cli-inteligente-creator` com permissão explícita do Dylan.

## When to Use

- O usuário pede CLI, comando instalável, ou "transforma esse script em ferramenta".
- Automação que será rodada de qualquer diretório por uma pessoa ou por agente.
- Modernizar CLI existente para JSON estável, exit codes, dry-run e doctor.
- Auditar, revisar ou otimizar CLI existente (seção Auditoria de CLI existente).
- Não use para: script one-off de uma execução; MCP server (use `mcp-builder` + `fastmcp`); wizard de setup humano; bash curto sem JSON.

## Variante: utilitário atômico

Use quando o pedido é um script de UM comando ou UM arquivo (converter, crop, rename, probe pontual), sem
API/service/auth. Não force discovery, resolve, config em `~/.config`, lista de verbos nem companion skill.

O que continua obrigatório:
- `--help` e `--version`; argumentos explícitos para entrada e saída (nada de escolher pasta/arquivo por conta própria).
- `--json` imprime UM objeto JSON puro no stdout (`{"ok": true, "data": {...}}` ou `{"ok": false, "error": {"code", "message"}}`), exit 0 sucesso, 1 falha de processamento, 2 uso/argumento/entrada, 130 em Ctrl+C.
- Erros com código e mensagem; segredo nunca em log/saída.
- Escrita atômica: temporário na MESMA pasta do destino + `os.replace`; em erro apaga o temporário; nunca deixa arquivo parcial; nunca toca no arquivo de entrada.
- Validar argumentos e ambiente antes de processar; se depender de lib rara, `doctor --json` checa só o que ele usa.
- Teste mínimo: `--help`, `--version`, `doctor --json` (se existir), 1 execução real e casos de rejeição; sem harness, navegador ou screenshot.

O que NÃO se aplica: discovery/resolve, auth em camadas, cursor/paginação, dry-run (quando a operação é única e o destino é arquivo novo), retry/timeout de rede, companion skill e README de pacote (só se publicar).
Exemplos: conversores e scripts de crop/imagem de um comando só.

## Prerequisites

Confira o toolchain antes de escolher runtime:

```bash
python3 --version; /opt/homebrew/bin/python3 --version; node --version; pnpm --version; cargo --version; go version; command -v uv
```

- Nesta máquina: Node 26 + pnpm 12, cargo 1.100, Go 1.27, Python 3.9.6 no PATH e Python 3.15.3 no Homebrew (`/opt/homebrew/bin/python3`). `uv` 0.14 está instalado (`uv tool`/`uvx`).
- Regra de runtime: reuse o toolchain presente; só instale outro quando o ganho for material. Matriz em `references/stacks.md`.
- Convenção: código em `~/clis/<nome>/`; binário final em `~/.local/bin/` (já no PATH).

### Sanidade de interpretador/PYTHONPATH (Python)

- Confira `which python3; python3 -V` e teste o import das libs que o script usa no interpretador que executa de fato (`#!/usr/bin/env python3`). Nesta máquina: `/usr/bin/python3` é 3.9.6 com Pillow; Homebrew 3.15.3 não tem Pillow.
- `PYTHONPATH` de outro ambiente (ex.: venv Python 3.14 de outra ferramenta) contamina um interpretador antigo e quebra `import PIL` com `cannot import name '_imaging'`. Se o primeiro import falhar, remova de `sys.path` só as entradas vindas de `PYTHONPATH` e tente de novo; detalhes e snippet em `references/ambiente-runtime.md`.
- Teste com o ambiente limpo (`env -u PYTHONPATH <py> script doctor --json`) e com `PYTHONPATH` poluído (ex.: `PYTHONPATH=<venv-3.14>/site-packages <py> script doctor --json`); os dois precisam passar.
- Não confie num import que só funciona dentro da sua ferramenta: rode pelo PATH real (`/usr/bin/env python3 ...`) e também com `/usr/bin/python3`, se for o alvo.

## Quick Reference

- Contrato completo, envelope JSON, exit codes, auth e companion skill: `references/contrato.md`.
- Skeleton Python sem dependências (stdlib, roda no 3.9+): `templates/cli_skeleton.py`.
- Empacotamento: `templates/pyproject.toml`, `templates/Makefile`.
- Stack por caso e orçamentos de performance: `references/stacks.md`.
- Checklist de auditoria de CLI existente: seção **Auditoria de CLI existente** abaixo.
- Ambiente/interpretador e `PYTHONPATH`: `references/ambiente-runtime.md`.
- Lições de campo de outros projetos: `references/pitfalls-de-campo.md`.

## Procedure

1. **Intake (fonte, jobs, nome, auth)**
   Identifique fonte (OpenAPI, docs, curl capturado, SDK, app web, script existente), jobs literais (`list drafts`, `download failed job logs`, `search messages`), nome do binário e auth. Cheque o nome com `command -v <nome>`; se já existe, escolha outro. Leia o código-fonte antes de assumir endpoints.
   Concluído quando: jobs, fonte, nome e auth estão explícitos e o usuário confirmou.

2. **Contrato do comando antes de codar**
   Esboce e tenha aprovado: `--help`, `--version`, `doctor --json`, discovery (contas/workspaces/repos), resolve (nome/URL/slug para ID estável), leitura (`list`/`get` com `--limit` e cursor), escrita estreita (um verbo por ação, com `--dry-run`/`--preview`), escape hatch (`request`/`api`), `--json` em todo comando que devolve dado. Nunca exponha só `request`.
   Concluído quando: o contrato escrito foi aprovado, com nome de cada comando e formato JSON; toda condição sobreposta, base de índice e campo opcional com arquivo está fechada ou escalada (ver "Contrato ambíguo, trabalho paralelo e relatório").

3. **Auth e config**
   Precedência: env var padrão do serviço, depois `~/.config/<nome>/config.toml` (ou `~/.<nome>/config.toml`), depois flag `--api-key` só para teste pontual. Nunca imprima token; `doctor --json` informa `auth_source` e o passo que falta; config com permissão 0600; erros e logs redigem segredos.
   Concluído quando: `doctor --json` roda sem token (reporta missing) e com token (reporta a fonte).

4. **Implementação em camadas**
   Separe: `cli` (parsing/help/exit), `settings` (objeto imutável validado antes da rede), `service` (domínio testável sem Click/Typer), `transport` (HTTP/DB), `report` (humano vs JSON). Parta de `templates/cli_skeleton.py` ou `templates/pyproject.toml` conforme o stack.
   Performance: imports pesados dentro da função (startup Python < 300 ms, binário nativo < 100 ms); `list` sempre limitado (`--limit` default <= 50, `--fetch-all` explícito); timeout default 15 s; retry só em idempotente (429/5xx, <= 3 tentativas, backoff + jitter); concorrência <= 8; streaming acima de 1000 itens; cache opt-in (`--cache`), nunca silencioso; sem N+1, pagine com `--cursor`/`--limit`.
   Concluído quando: camadas separadas, todo comando de rede tem timeout, e escrita nenhuma acontece sem `--dry-run` ou confirmação.

5. **Instalação no PATH**
   Python: console script em `[project.scripts]` e `uv tool install --editable .` (ou `make install-local`). Node: `bin` no package.json, build, link global ou wrapper em `~/.local/bin`. Rust/Go: `cargo install --path .` ou `make install-local` copiando o binário para `~/.local/bin`.
   Concluído quando: `command -v <nome>` acha o binário e `<nome> --help` roda de `/tmp`.

6. **Verificação e medição**
   Rode e registre o resultado real: `<nome> --help`; flag inválida sai 1; config ausente dá mensagem clara; `<nome> doctor --json`; `--json` de leitura validado com `python3 -m json.tool`; escrita com `--dry-run`; 1 chamada de leitura real quando houver credencial; Ctrl+C limpo (130); `time <nome> --version` para startup; teste do entry point instalado; `ruff`/`mypy` se disponíveis; pytest para request builders, paginação, schema JSON e exit codes.
   Concluído quando: todos os itens passaram e o startup está no orçamento (ou a exceção está anotada).

7. **Companion skill e README**
   Em utilitário atômico, dispense esta etapa. Nos demais, crie a skill de uso em `~/.commandcode/skills/<nome>/SKILL.md` (ou `.commandcode/skills/<nome>/SKILL.md` no repo), com frontmatter `name` igual ao nome da pasta e `description` dizendo o que faz e quando usar (padrão Agent Skills). Template em `references/contrato.md`. Inclua: como verificar instalação, primeiro comando, auth, discovery, leitura segura, escrita/dry-run, escape hatch, o que não fazer sem aprovação, 3 exemplos copiáveis. No README do projeto, documente a política JSON (envelope, sucesso, erro, exemplo por família).
   Concluído quando: `cmd skills list` mostra a skill de uso sem aviso, ela cita comandos reais testados, e a sessão seguinte opera o CLI só lendo ela.

## Contrato ambíguo, trabalho paralelo e relatório

- Antes de codar, liste decisões fechadas e dúvidas. Se regra se sobrepõe (duas classes para o mesmo token, ordem de `if`s, índice 0/1, campo opcional) ou o texto admite duas leituras, pare e pergunte; não escolha em silêncio. Condições no mesmo campo pedem ORDEM explícita; repita e teste cada ramo.
- Trabalho paralelo: um worktree/branch por agente, ownership disjunto, zero edição de doc central nos branches (o integrador escreve depois) e emenda testada em clone novo pós-merge. Módulo dependente de outro branch: implemente contra assinatura congelada, sem stubs, e declare "não verificado end-to-end (depende de X)".
- Relatório final separa "Testado" (comando + resultado) de "Não verificado" e lista "Decisões tomadas" fora do contrato. JSON: índice 1-based espelhando item/linha, classes sem sobreposição ou com prioridade declarada, arquivo opcional validado quando presente.

Detalhamento, modelo de brief e modelo de relatório em `references/paralelo-e-contrato.md`.

## Auditoria de CLI existente

Use quando o usuário pedir para revisar, melhorar ou otimizar um CLI que já existe, ou acelerar um comando instalado. Não edite antes de entregar o relatório e receber aprovação.

1. **Localizar e identificar**
   `command -v <nome>` para achar o binário; leia `pyproject.toml`/`package.json`/`Cargo.toml`/`go.mod` e o entry point; rode `<nome> --version`.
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
   Concluído quando: o relatório foi recebido e o que corrigir foi aprovado.

7. **Corrigir e medir de novo**
   Aplique só o que foi aprovado, um conjunto por vez; adicione um teste de regressão para cada P0/P1; reexecute o passo 6 do Procedure e meça startup antes/depois.
   Concluído quando: o relatório mostra antes/depois e a suíte de verificação passa.

## Complementos: skills, plugins e MCPs que elevam o CLI

Carregue só o que o caso pede. No `cmd`, veja o que existe com `cmd skills list`.

- `agent-browser` (bundled do cmd): quando o CLI serve página/HTML ou webapp — abre, clica e lê de verdade para aceitar, em vez de só testar o endpoint.
- `skill-builder` (bundled): para escrever a companion skill com frontmatter e exemplos no padrão certo.
- `command-code-knowledge` e `config` (bundled): conhecer o produto e os comandos do cmd antes de mexer.
- `cua-driver` (no terminal desta máquina): captura de janela, árvore AX e clique; é o que sustenta o aceite real de CLI que dirige GUI (ver Verification).
- `find-skills` e `agent-tool-research`: antes de instalar skill, plugin ou MCP novo, vetar procedência e ver se já existe algo pronto.
- No Hermes (quando a execução for por lá): `agentiker-code-intel` (`code_search`/`code_lsp`/`code_graph`/`code_edit`), `locus-codegraph` (mapa/impacto), `context7` (docs atuais de Typer/Click/Commander/Clap), `hermes-security` (security-audit/threat-model), `local-model-supervision`, `handoff-prompts`, `test-driven-development`, `requesting-code-review`, `simplify-code`, `systematic-debugging`, `ast-grep`, `writing-bash-scripts`, `python-cli-ops`, `cli-tool-packaging`.

### Externos para baixar (pesquisados em 25/12/2026)

- `microsoft/playwright-cli` (16,2k, Apache-2.0): CLI + skills do Playwright feito para agentes; `npm i -g @playwright/cli@latest`, depois `playwright-cli install --skills --global` (instala em `~/.agents/skills`). Bom quando o CLI serve página/HTML.
- Catálogos de skills: `anthropics/skills` (212k, oficial; skill-creator, webapp-testing, mcp-builder), `VoltAgent/claude-code-skills` (38,5k, MIT, 1.800+), `alirezarezvani/claude-skills` (31,6k, MIT, 435), `TerminalSkills/skills` (`npx terminal-skills install <nome>`), `skillmds/SkillMD` (lint/instalar SKILL.md), `ComposioHQ/awesome-claude-skills` (índice). Copiar a skill que interessa, não o repo inteiro; vetar procedência.
- MCPs, se o cliente suportar: `microsoft/playwright-mcp` (`npx @playwright/mcp@latest`), `ChromeDevTools/chrome-devtools-mcp` (`npx -y chrome-devtools-mcp@latest`), `upstash/context7` (docs), `github/github-mcp-server` (PR/CI), Semgrep MCP (agora em `semgrep/semgrep`, `cli/src/semgrep/mcp`). Shell MCP não: o terminal próprio já resolve.
- Ao carregar esta skill numa máquina nova, antes de codar confira o que falta (`cmd skills list`, `command -v playwright-cli ffmpeg`, `python -c "import playwright, debugpy, yaml"`) e peça para instalar as skills, MCPs e dependências antes de começar.

## Pitfalls

- Não use `-f` curto para duas opções (Typer/Click fica ambíguo).
- Comando interativo nunca bloqueia quando stdin não é TTY; ofereça `--yes` e defaults.
- Não esconda escrita em verbo amplo (`fix`, `sync`, `auto`); escrita é verbo nomeado com `--dry-run`.
- Não coloque dependência pesada no import de topo; startup é requisito.
- Não crie CLI com nome já ocupado no PATH; `command -v` primeiro.
- Confirme a skill de uso com `cmd skills list`; skill recém-instalada só carrega em sessão nova.
- Confira `command -v uv` antes de usar; versão e PATH podem mudar.
- Cópias desta skill: esta adaptada para o cmd em `~/.commandcode/skills/cli-inteligente-creator` e para o CLI OMP em `~/.agents/skills/cli-inteligente-creator`; as cópias Hermes em `~/.hermes/skills/software-development/cli-inteligente-creator`, `~/.hermes/profiles/command-code/skills/software-development/cli-inteligente-creator` e `~/.hermes/profiles/omp/skills/software-development/cli-inteligente-creator`. Ao mudar uma, confira as outras com `diff -r`; as adaptadas não citam ferramentas Hermes.
- Spec de CLI com condições no mesmo campo (classificação, fallback, prioridade): feche a ORDEM das condições no brief (se X então classe1 mesmo com Y; senão se Y descarta; senão classe2); se o texto soar ambíguo mesmo assim, o agente para e pergunta antes de codar.
- Quando o CLI é dividido entre agentes paralelos por módulo/arquivo, congele no plano as assinaturas cruzadas e os campos de retorno; ownership disjunto, docs centrais no integrador, emenda testada em clone novo pós-merge.
- Agente de módulo isolado, sem dependência mergeada, separa no relatório "Testado" (com comando e resultado) de "Não verificado end-to-end (depende de X)".
- Relatório JSON: índice que espelha item/linha é 1-based; classes de diferença sem sobreposição ou com prioridade; arquivo opcional citado no índice é validado quando presente.
- Lições de campo (port, modelo local, UI/HTML, fixture de ouro, uv) e verificações específicas estão em `references/pitfalls-de-campo.md`.

## Verification

- [ ] Contrato aprovado antes do código
- [ ] Decisões e ambiguidades listadas antes de codar; condições sobrepostas com ordem declarada
- [ ] Em trabalho paralelo: worktree/branch próprio, ownership disjunto, docs centrais no integrador, emenda testada em clone novo
- [ ] Relatório separa "Testado" de "Não verificado" (com dependência que faltou)
- [ ] JSON: índice 1-based quando espelha item/linha; classes exclusivas ou com prioridade; arquivo opcional validado; exemplo preenchido no README
- [ ] `doctor --json` e `--json` de leitura validam como JSON puro no stdout
- [ ] Escrita exige `--dry-run`/confirmação; auth nunca aparece em saída nem log
- [ ] `command -v <nome>` funciona e smoke test rodou de `/tmp`
- [ ] Startup medido contra o orçamento do stack
- [ ] Companion skill em `~/.commandcode/skills/<nome>/` com 3 exemplos testados (visível em `cmd skills list`) — dispensada em utilitário atômico
- [ ] Em auditoria: baseline de startup e relatório P0-P3 entregues antes de editar
- [ ] Casos específicos (GUI, UI/HTML, modelo local): ver `references/pitfalls-de-campo.md`