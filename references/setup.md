# Setup ao instalar (primeiro uso) — cli-inteligente-creator

Ao carregar esta skill numa máquina nova, antes de codar: verifique o que falta e **peça ao dono para instalar** (ou instale direto se ele já mandou instalar tudo). Não comece com dependência faltando; liste o que falta e proponha a instalação em bloco.

Checagem rápida: `hermes skills list` · `hermes plugins list` · `manage_connections status` (MCPs) · `command -v playwright-cli ffmpeg npx` · `<python> -c "import playwright, debugpy, yaml"`.

**Skills do Hub** (pule as que já aparecem; se o install pedir login, a saída diz o passo que falta):
```bash
hermes skills install openai/skills/skills/.curated/playwright --yes
hermes skills install openai/skills/skills/.curated/playwright-interactive --yes
hermes skills install anthropics/skills/skills/webapp-testing --yes
hermes skills install anthropics/skills/skills/skill-creator --yes
hermes skills install official/software-development/python-debugpy --yes
```
Se alguma não existir no Hub, siga sem ela e diga o que faltou (não pare a tarefa).

**Plugins** (essenciais para os complementos desta skill; instale só o que fizer sentido para o CLI):
```bash
hermes plugins install advanced-delegation --enable      # rotas de delegação (escada)
hermes plugins install agentiker-code-intel --enable     # code_search / code_lsp / code_graph / code_edit
hermes plugins install locus-codegraph --enable          # mapa e impacto antes de refatorar
hermes plugins install hermes-security --enable          # security-audit / threat-model / fix-finding
hermes plugins install blastradius --enable              # impacto de comando destrutivo
hermes plugins install command-reviewer --enable         # revisão de terminal antes de executar (opcional)
```

**MCPs** (pelo gerenciador de conexões: `manage_connections` com `install` e `mcp:true`; ou registre em `mcp_servers` do config): `context7` (docs; `https://mcp.context7.com/mcp`) é o principal; `playwright` (`npx -y @playwright/mcp@latest`) ou `chrome-devtools` (`npx -y chrome-devtools-mcp@latest`) quando o CLI tiver interface web; `github` MCP quando o repo do CLI exigir PR/CI.

**Dependências de runtime** (para o aceite e as skills de teste):
```bash
npm install -g @playwright/cli@latest                          # binário playwright-cli (wrapper da skill playwright)
<python> -m pip install --user playwright debugpy pyyaml       # playwright p/ webapp-testing; debugpy p/ python-debugpy; pyyaml p/ scripts do skill-creator
<python> -m playwright install chromium                        # se o browser do Playwright não estiver no cache
brew install ffmpeg                                            # se não houver ffmpeg
```
Use um Python 3.10+ (venv do projeto ou Homebrew); no Python 3.9 do sistema o pip fica preso em versões velhas (ex.: playwright 1.60, yt-dlp 2025.10; o PyPI atual pede >=3.11). Para CLI que dirige GUI no macOS: `cua-driver` instalado e `cua-driver permissions status` mostrando Accessibility e Screen Recording.

**Estado nesta máquina em 25/12/2026**: as 5 skills do Hub acima instaladas (as que conflitavam com locais ficaram de fora: `mcp-builder`, `fastmcp`, `cli-creator`); plugins `advanced-delegation`, `agentiker-code-intel`, `blastradius`, `command-reviewer`, `hermes-security`, `locus-codegraph`; MCP `context7` configurado; `playwright-cli` 0.1.27; `playwright` Python 1.66.1 no 3.15.3 e no 3.14.9 do Hermes, 1.60.0 no 3.9.6 do sistema (com chromium_headless_shell-1223 baixado); `debugpy` 1.8.23; `pyyaml` 6.0.5; `ffmpeg` 9.1_1.
