# Contrato CLI agent-first

## Envelope JSON (stdout)

Sucesso:

```json
{"ok": true, "data": {"items": [], "next_cursor": null}, "meta": {"command": "items list", "duration_ms": 42}}
```

Erro:

```json
{"ok": false, "error": {"code": "AUTH_MISSING", "message": "Token ausente.", "hint": "export APP_TOKEN=... ou ~/.config/<nome>/config.toml"}, "meta": {"command": "items list", "duration_ms": 3}}
```

Regras:
- `--json`: stdout é um único objeto JSON, sem texto extra, sem ANSI, sem registro de log.
- Sem `--json`: stdout é dado humano; stderr é diagnóstico, progresso e erro.
- Erro nunca contém credencial; passe tudo por redação (`token`, `secret`, `password`, `api_key`, `authorization`).
- `meta.duration_ms` ajuda a medir performance sem ferramenta externa.

Códigos de erro: `AUTH_MISSING`, `CONFIG_MISSING`, `VALIDATION_ERROR`, `NOT_FOUND`, `RATE_LIMITED`, `NETWORK_ERROR`, `CONFIRM_REQUIRED`, `CANCELLED`, `UNEXPECTED`.

## Exit codes

| Código | Significado |
|---|---|
| 0 | sucesso |
| 1 | uso/validação (flag errada, auth ou config ausente) |
| 2 | falha operacional/parcial (rede, serviço, parte dos alvos) |
| 130 | cancelado (Ctrl+C) |

## Superfície de comandos

- `--help` em todo comando, `--version` no topo.
- `doctor --json`: `ready`, `auth_source` (`env`/`config`/`flag`/`missing`), `config_path`, `python`/versão, `endpoint`, passo que falta.
- Discovery: acha contêineres (contas, projetos, workspaces, repos, filas).
- Resolve: nome, URL ou slug para ID estável.
- Leitura: `list` com `--limit` (default <= 50), `--cursor`/`--page`; `get` por ID.
- Escrita: um verbo nomeado por ação (`create`, `update`, `delete`, `upload`, `retry`). Aceita o ID mais estreito. `--dry-run` mostra o plano sem executar; sem `--dry-run`, exige `--yes` ou confirmação em TTY.
- Escape hatch: `request`/`api` aceita método e caminho; não-GET só com pedido explícito.
- Saída: `--output human|json` ou `--json`.

## Auth e config

1. Variável de ambiente com o nome padrão do serviço (`GITHUB_TOKEN`, `APP_TOKEN`).
2. Arquivo `~/.config/<nome>/config.toml` (ou JSON), permissão 0600, diretório 0700.
3. Flag `--api-key` só em teste pontual (pode vazar em history/ps).

`doctor --json` nunca imprime token, só `auth_source`.

## Paginação

- Lista sempre limitada: `--limit N` (default <= 50), `--cursor` devolve `next_cursor`.
- `--fetch-all` explícito quando o usuário quiser o conjunto completo, com streaming.

## Timeout, retry e concorrência

- Toda chamada de rede tem timeout (connect 5 s, total 15 s default, `--timeout` para mudar).
- Retry só em idempotente: 429 e 5xx, timeout; no máximo 3 tentativas; backoff 0.5 s, 1 s, 2 s com jitter; honra `Retry-After`.
- Concorrência limitada a 8 (`--concurrency`).

## README do CLI (obrigatório)

- Instalação e `doctor`.
- Política JSON: envelope, forma de sucesso, forma de erro, um exemplo por família de comando.
- Tabela de exit codes e variáveis de ambiente.
- O que cada verbo de escrita altera e como usar `--dry-run`.

## Companion skill (skill de uso em ~/.commandcode/skills/<nome>/SKILL.md)

```markdown
---
name: <nome>-cli
description: "Usa o CLI <nome> para <tarefa principal>. "
---

# <nome> CLI

## Quando usar

## Verificar instalação
`command -v <nome>` e `<nome> doctor --json`.

## Auth
<variável de ambiente / arquivo de config e passo que falta se missing>.

## Ordem de uso
1. `<nome> --help`
2. Discovery: `<nome> <comando discovery>` acha o ID comum.
3. Leitura segura: `<nome> list --limit 20 --json` ou `<nome> get <id> --json`.
4. Escrita: `<nome> create ... --dry-run`, depois sem `--dry-run --yes`.
5. Escape hatch: `<nome> request --method GET /path`.

## Não fazer sem aprovação
<escritas, delete, raw não-GET, envio de mensagem, cobrança>.

## Três exemplos copiáveis
```bash
<nome> --json doctor
<nome> list --limit 20 --json | python3 -m json.tool
<nome> <verbo de escrita> <args> --dry-run --json
```
```
