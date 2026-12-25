# Escolha de stack e orçamentos

## Matriz de decisão

| Caso | Stack | Defaults | Pasta |
|---|---|---|---|
| API com SDK oficial em JS/TS, auth OAuth, browser flows | Node/TS | commander ou cac, fetch nativo ou SDK, zod, tsup/tsc, `bin` no package.json | `~/clis/<nome>/` |
| Dados, CSV, SQLite, arquivos, texto, admin Python | Python | argparse (simples) ou typer + rich (subcomandos), httpx/requests, stdlib para arquivos | `~/clis/<nome>/` |
| Binário único, startup mínimo, distribuir para outra máquina | Rust | clap derive, serde/serde_json, reqwest, anyhow, toml | `~/clis/<nome>/` |
| Rede/serviço simples em binário único sem runtime | Go | cobra ou flag, net/http, encoding/json | `~/clis/<nome>/` |
| Orquestração curta (encadear comandos) | Bash | `set -euo pipefail`, shellcheck, jq para JSON | `~/clis/<nome>/` |

Regras:
- Preferir o runtime já instalado nesta máquina: Node 26 + pnpm 12, cargo 1.100, Go 1.27, Python 3.9.6 (PATH) e 3.15.3 (Homebrew), Python Hermes 3.14 no `execute_code`.
- Python moderno (3.10+) via `uv tool` ou venv com `/opt/homebrew/bin/python3`; não escrever código 3.10+ esperando rodar no `python3` do PATH (3.9.6).
- Rust/Go valem quando há chamadas em massa, streaming ou distribuição; não como padrão para ferramenta pessoal pequena.
- Bash só abaixo de ~100 linhas, sem parsing de JSON/HTML; acima disso virar Python/Go.

## Orçamentos de performance

| Métrica | Alvo |
|---|---|
| Startup nativo (Rust/Go) | < 100 ms (medir `time <nome> --version`) |
| Startup Python | < 300 ms |
| Startup Node | < 300 ms |
| Lista padrão | <= 50 itens, paginada com cursor |
| Timeout de rede | connect 5 s, total 15 s |
| Retry | <= 3, só idempotente, backoff + jitter |
| Concorrência | <= 8 por padrão |
| Saída grande | streaming acima de 1000 itens |
| Cache | apenas opt-in (`--cache`), local em `~/.cache/<nome>/` |

Anti-padrões a evitar: import de `requests`/`pandas`/SDK no topo do módulo; carregar tudo em lista antes de imprimir; comando interativo sem `--yes`/TTY check; escrita escondida em verbo genérico; loop N+1 em API paginada; retry em POST não idempotente.

## Gates de qualidade

- Python: `uv run ruff check .`, `uv run mypy src` (opcional), `uv run pytest -q`; `python3 -m py_compile` no skeleton; testar entry point instalado (`uv tool install --editable . --force`) e rodar de `/tmp`.
- Node/TS: `pnpm build` (tsc/tsup), `pnpm test` (vitest/node test), lint se configurado; `<nome> --help` via `pnpm link --global` ou wrapper.
- Rust: `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`, `cargo install --path .`.
- Go: `go vet ./...`, `go test ./...`, `go build -o ~/.local/bin/<nome> .`.
- Bash: `bash -n <script>` e `shellcheck <script>`.

## Testes mínimos por CLI

1. `--help` e `--version` saem 0.
2. Flag inválida sai 1 e mensagem em stderr.
3. `doctor --json` sem credencial reporta `auth_source: missing`; com credencial reporta `env`/`config`.
4. `--json` de leitura passa em `python3 -m json.tool` e contém `ok: true`.
5. Escrita com `--dry-run` não altera nada e devolve plano.
6. Escrita sem TTY e sem `--yes` falha com `CONFIRM_REQUIRED`.
7. Request builder/paginação com fixture (sem rede).
8. Exit code 130 no Ctrl+C (teste de sinal quando viável).
