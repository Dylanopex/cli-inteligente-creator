# cli-inteligente-creator

Skill de Hermes Agent (formato Agent Skills, `SKILL.md` + `references/` + `templates/`) para criar, auditar e otimizar CLIs agent-first: contrato JSON estável (`{ok,data,error,meta}`), `doctor --json`, verbos estreitos, `--dry-run`, exit codes, startup abaixo de 300 ms, README e companion skill. A 0.4.0 acrescenta o protocolo de contrato ambíguo, trabalho paralelo com worktrees e convenções de JSON/relatório.

Versão atual: 0.5.1 · Licença: MIT · Criador: Savio (Dylan) ([github.com/Dylanopex](https://github.com/Dylanopex)) · Autoria: Savio (Dylan), Chrollo

## Instalar no seu Hermes

**Opção A — clone direto para a pasta de skills** (o `SKILL.md` fica na raiz do repo, então o clone precisa ir para a pasta da skill):
```bash
git clone https://github.com/Dylanopex/cli-inteligente-creator.git \
  ~/.hermes/skills/software-development/cli-inteligente-creator
```
Depois abra uma sessão nova e confirme com `hermes skills list` (vai aparecer como `local`/`enabled`). Para usar em outro perfil, copie a pasta para `~/.hermes/profiles/<nome>/skills/software-development/`.

**Opção B — tap do GitHub**:
```bash
hermes skills tap add Dylanopex/cli-inteligente-creator
hermes skills search cli-inteligente-creator
hermes skills install <identificador que o search mostrar> --yes
```

## Para o Command Code (cmd)

O mesmo conteúdo existe adaptado para o harness do `cmd` na pasta `cmd/cli-inteligente-creator/` (SKILL.md 0.5.1, sem referências às ferramentas Hermes, com caminhos e companion skill próprios do cmd). Instalação:

```bash
cp -R cmd/cli-inteligente-creator ~/.commandcode/skills/cli-inteligente-creator
cmd skills list        # deve listar cli-inteligente-creator em Global
```

Também vale copiar para `.commandcode/skills/` do projeto quando a skill for só daquele repo. A versão do cmd tem a mesma base Hermes adaptada: contrato JSON, procedure, auditoria, pitfalls, complementos compactos e a checagem de primeiro uso (skills, MCPs e dependências antes de codar).

## Para o OMP (oh-my-pi)

O CLI `omp` descobre skills pessoais em `~/.agents/skills/`. A cópia adaptada (sem ferramentas Hermes) fica em:

```bash
cp -R cmd/cli-inteligente-creator ~/.agents/skills/cli-inteligente-creator
omp skills list        # deve listar cli-inteligente-creator
```


## Primeiro uso: a skill pede para instalar os complementos

Ao carregar a skill numa máquina nova, o agente lê `references/setup.md` e confere o que já existe (`hermes skills list`, `hermes plugins list`, `manage_connections status`, `command -v playwright-cli ffmpeg`). O que faltar, ele lista e pede para você instalar antes de começar a codar: skills do Hub (`playwright`, `playwright-interactive`, `webapp-testing`, `skill-creator`, `python-debugpy`), plugins (`agentiker-code-intel`, `locus-codegraph`, `hermes-security`, `blastradius`, `command-reviewer`, `advanced-delegation`), MCPs (`context7`, `playwright`/`chrome-devtools`, `github`) e dependências de runtime (`@playwright/cli` no npm, `playwright`/`debugpy`/`pyyaml` no seu Python 3.10+, `ffmpeg`, `cua-driver` no macOS quando o CLI dirige GUI).

## O que tem dentro

- `SKILL.md` — a skill em si: quando usar, setup, procedure, auditoria de CLI existente, pitfalls, verification.
- `references/contrato.md` — envelope JSON, exit codes, auth/config, README e companion skill.
- `references/stacks.md` — matriz de stack por caso e orçamentos de performance.
- `references/setup.md` — checklist de instalação numa máquina nova (a skill pede os complementos ao ser carregada).
- `references/complementos.md` — skills, plugins e MCPs que elevam o CLI, skills do Hub e MCPs externos com identificador/comando, catálogos do GitHub para garimpar.
- `references/ambiente-runtime.md` — sanidade de interpretador Python e `PYTHONPATH` (qual `python3` tem a lib, armadilha do PYTHONPATH de outro venv).
- `references/paralelo-e-contrato.md` — protocolo de contrato ambíguo antes de codar, trabalho paralelo com worktrees, dependência entre módulos, convenções de JSON (índice 1-based, classes, campo opcional), modelo de brief e de relatório final (Testado x Não verificado).
- `references/pitfalls-de-campo.md` — lições de campo e verificações específicas de outros projetos (port JS→Python, modelo local, UI/HTML, delegação one-shot, uv).
- `templates/` — `cli_skeleton.py`, `pyproject.toml`, `Makefile`.

## Novidades da 0.5.1

- `references/ambiente-runtime.md`: armadilha do user site criado depois do boot do processo (`~/.local/lib/python3.X/site-packages` fora do `sys.path` mesmo com o pacote no disco; `invalidate_caches()` sozinho não resolve); correção com `_ensure_user_site_on_path()` antes de `find_spec`/`import`.
- Regra Nível S: a regra também mora no `SOUL.md` de cada perfil e cada perfil precisa da cópia da skill para ser carregável; sincronizar cópias com `cp` de arquivo, nunca `cp -R` sobre pasta existente.

## Novidades da 0.5.0

- Regra Nível S: todo planejamento ou código de script começa com esta skill carregada, em qualquer agente, sem o Dylan digitar o nome.
- Descrição ampla (`Use em todo planejamento ou código de script e CLI.`), que serve de gatilho na lista de skills.
- Falha ou melhoria vira lição em `Pitfalls` na mesma tarefa; cópias sincronizadas; mudança relevante só sobe ao repositório com permissão explícita do Dylan.

## Novidades da 0.4.0

- Antes de codar, listar decisões fechadas e ambiguidades; regra sobreposta ou texto com duas leituras para e pergunta.
- Condições no mesmo campo (classificação, fallback, prioridade) com ordem explícita.
- Trabalho paralelo com um worktree/branch por agente, ownership disjunto, docs centrais com o integrador e emenda testada em clone novo pós-merge.
- Relatório separa `Testado` (comando + resultado) de `Não verificado` (dependência ausente), mais `Decisões tomadas` e `Desvios`.
- JSON: índice 1-based espelhando item/linha, classes sem sobreposição ou com prioridade declarada, arquivo opcional validado quando presente.