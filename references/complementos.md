# Complementos e conjuntos externos — cli-inteligente-creator

Carregue só o que o caso pede; cada linha tem gatilho e o que resolve.

- `python-cli-ops` — CLI em Python com typer/click/argparse/rich: padrões de aplicação, layout e TUI. Complementa a camada `cli`; não substitui o contrato desta skill.
- `cli-tool-packaging` — CLI como pacote Python instalável (pyproject, Typer/Click, Rich, logging estruturado, controles operacionais): empacotamento e publicação.
- `writing-bash-scripts` — CLI em bash ou wrapper shell: guia de estilo e erro; obrigatória antes de escrever `.sh`.
- `test-driven-development` — feature ou correção com critério de aceite claro: ciclos RED-GREEN-REFACTOR; os testes aprovados no contrato viram o ciclo TDD.
- `requesting-code-review` — pré-entrega: varredura de segurança, gates de qualidade e auto-fix; rode depois da etapa 6 e antes do relatório final.
- `simplify-code` — limpeza paralela de mudanças recentes: chame quando o CLI já passa por completo, para reduzir duplicação e over-engineering.
- `systematic-debugging` — CLI que falha no aceite ou em produção: 4 fases de causa raiz antes de patch.
- `ast-grep` — busca e reescrita estrutural quando o CLI existente tem parsing/regex espalhado ou refatoração de comandos repetidos.
- `local-model-supervision` — blocos do CLI delegados a modelos locais (Qwen/Glimmer): auditoria de saída e limites; use junto com a escada.
- `handoff-prompts` — criação do CLI delegada a outro agente/chat: spec/build prompt no padrão de quem vai executar (foi o que comandou a spec do `tela-remota`).
- `computer-use` (cua-driver) — CLI que dirige GUI: captura de janela/região, árvore AX e clique; é o que sustenta o aceite real do item de GUI no Verification.
- `macos-gui-automation` — atalhos de macOS para janelas/teclado quando o aceite precisa de app nativo.
- `hermes-security:security-audit`, `threat-model`, `fix-finding` — quando o CLI lida com credencial, rede ou segredo: auditoria de segurança antes de instalar.
- `agent-tool-research` — antes de instalar skill/plugin/MCP novo ou vetar procedência.
- `app-production-playbook` — quando o CLI vai ficar rodando/servindo em produção (deploy, logs, monitoramento); não é para CLI local de chamada.

Plugins e MCPs disponíveis nesta máquina:

- `agentiker-code-intel` (plugin): `code_search`, `code_lsp`, `code_graph`, `code_edit` — símbolos, navegação, impacto e refactor seguro; use antes de alterar CLI existente (etapa Auditoria).
- `locus-codegraph` (plugin): `locus_map`, `locus_symbol`, `locus_impact`, `locus_hotspots`, `locus_rehearse` — mapa arquitetônico e blast radius antes de refatorar.
- `context7` (MCP): `resolve_library_id` + `query_docs` — documentação atual de Typer/Click/Commander/Clap/SDK antes de codar (já citado na Procedure).
- `hermes-security` (plugin): `security-audit`, `threat-model`, `validate-finding`, `verify-fix` — política de segurança e verificação de achado.
- `blastradius` (plugin): anteprévia e explicação de comandos destrutivos; use quando o aceite inclui remoção para ver o impacto antes de rodar.
- `manage_connections` / `manage_catalog` / `tool_search`: antes de montar integração manual, ver se já existe conector ou MCP pronto para a API; se existir, o CLI fica com menos escopo.
- `command-reviewer` (plugin): revisa todo comando de terminal/execute_code; conta como gate extra quando o CLI precisa de comando arriscado.

## Conjuntos externos para baixar (pesquisados em 25/12/2026)

Regra: baixar só o item que o passo atual pede, rodar `agent-tool-research` quando a fonte for comunitária, e nunca despejar catálogo inteiro dentro de `~/.hermes/skills`. Estrelas e licenças conferidas pela API do GitHub nesta data. Ao atualizar esta lista, faça pesquisa de verdade e registre a fonte: `hermes skills search <termo> --json` / `hermes skills inspect <id>` para o Hub, `curl https://api.github.com/repos/<o>/<r>` para estrelas, licença e último push, e confira URL de SKILL.md com HTTP 200 antes de citar — não apresente como "para baixar" só o que já está instalado na máquina.

### Skills do Hub do Hermes (`hermes skills install <id> --yes`)

| Identificador | O que eleva | Quando chamar |
|---|---|---|
| `openai/skills/skills/.curated/playwright` | Automação de browser real pelo terminal (navegação, formulários, snapshots, screenshots) | Aceite de página/HTML que o CLI serve ou que tem que ser testado (o que o Chromium headless não resolve) |
| `openai/skills/skills/.curated/playwright-interactive` | Browser/Electron persistente via js_repl | Depuração iterativa de UI/Electron |
| `anthropics/skills/skills/webapp-testing` | Toolkit Playwright para apps web locais | Verificação funcional de front-end |
| `anthropics/skills/skills/skill-creator` | Criar/melhorar skill e medir desempenho | Elevar a companion skill e as demais skills |
| `official/software-development/python-debugpy` | pdb + debugpy remoto (DAP) | Bug difícil de CLI Python |
| `anthropics/skills/skills/mcp-builder`, `official/mcp/fastmcp` | Criar MCP | Só quando o entregável certo for MCP, não CLI |

`openai/skills/skills/.curated/cli-creator` (e o `cli-creator` local) cobrem o mesmo campo desta skill: ler antes de duplicar. Instalar skill avulsa de qualquer repo também funciona por URL do SKILL.md: `hermes skills install https://raw.githubusercontent.com/anthropics/skills/main/skills/webapp-testing/SKILL.md` (URLs conferidas em 200 em 25/12/2026).

### Catálogos do GitHub para garimpar (copiar a skill, não o repositório inteiro)

- `anthropics/skills` (212k estrelas, oficial Anthropic): referência do padrão Agent Skills; contém skill-creator, webapp-testing, mcp-builder e mais.
- `VoltAgent/claude-code-skills` (38,5k, MIT): 1.800+ skills de times oficiais e da comunidade, compatíveis com Claude Code, Codex, Gemini CLI, Cursor; bom para achar skill de nicho.
- `alirezarezvani/claude-skills` (31,6k, MIT): 435 skills e 137 agentes, bundles como engineering-skills; cita Hermes Agent entre os agentes suportados.
- `TerminalSkills/skills` (247, Apache-2.0): biblioteca enxuta de SKILL.md standalone; `npx terminal-skills install <nome>`.
- `skillmds/SkillMD` (47, MIT): CLI + MCP para buscar, instalar e lintar SKILL.md; útil para lintar as companion skills.
- `sickn33/agentic-awesome-skills` (55k, MIT): 3.946+ skills com catálogo local e CLI/MCP; volume alto, vetar procedência antes.
- `ComposioHQ/awesome-claude-skills` (82k): índice curado para descobrir skills e plugins; não instalar em bloco.

### MCPs que complementam o CLI (instalar via `manage_connections install` mcp:true, nunca em bando)

- `microsoft/playwright-cli` (16,2k, Apache-2.0): CLI + skills do Playwright feito para agentes; `npm i -g @playwright/cli@latest` e `playwright-cli install --skills --global` (instala em `~/.agents/skills`). O próprio repo diz que agente prefere CLI+skill a MCP (menos tokens por chamada).
- `microsoft/playwright-mcp` (41,4k, Apache-2.0): MCP do Playwright; `npx @playwright/mcp@latest`.
- `ChromeDevTools/chrome-devtools-mcp` (64,7k, BSD-3): console, rede e performance do Chrome para depurar página/Electron; `npx -y chrome-devtools-mcp@latest`.
- `upstash/context7` (66,9k, MIT): documentação atualizada de bibliotecas; já configurado neste Hermes (`mcp_servers.context7`); pacote npm `@upstash/context7-mcp`.
- `github/github-mcp-server` (35,5k, MIT): PR, issue e CI do repo do CLI; remoto em `https://api.githubcopilot.com/mcp/`.
- Semgrep MCP: saiu do repo `semgrep/mcp` para o principal `semgrep/semgrep` (`cli/src/semgrep/mcp`); varredura estática de segurança antes de entregar.
- MCP de shell/execução de comando não entra: o Hermes já tem `terminal` próprio, um shell MCP só adiciona superfície sem ganho.
