---
name: cli-inteligente-creator
description: "Use em todo planejamento ou código de script e CLI."
license: MIT
compatibility: "macOS, Linux"
metadata:
  author: "Savio (Dylan), Hermes Agent"
  version: 0.5.1
  hermes:
    tags: [cli, scripts, python, node, rust, go, agent-first]
    related_skills: [test-driven-development, requesting-code-review, systematic-debugging]
---

# CLI Inteligente Creator

Cria CLIs duráveis, agent-first e otimizadas: contrato estável em JSON, comando `doctor`, verbos estreitos de leitura e escrita, startup rápido e testes de contrato. Cobre Python, Node/TS, Rust e Go. Não cobre GUI nem MCP server; script descartável de um comando cai na variante "utilitário atômico" abaixo.

## Regra Nível S, sempre ativa (Dylan)

Todo planejamento ou código de script, em qualquer agente (Chrollo, command-code, omp, machi, shalnark, uvogin, cmd, OMP CLI), começa com esta skill carregada e aplicada; ninguém espera o Dylan digitar o nome da skill. A regra fica no `SOUL.md` de cada perfil (sempre carregado, ao contrário de `AGENTS.md`, que só vale no diretório de trabalho), e cada perfil precisa ter a cópia em `skills/software-development/` para a skill existir no índice e ser carregável. Onde ela falhar num ponto da tarefa ou aparecer algo que a melhore, corrija a cópia default (`~/.hermes/skills/software-development/cli-inteligente-creator`, fonte de verdade) na mesma tarefa, transforme a falha em lição em `Pitfalls` ou na seção certa (nunca em observação solta) e sincronize as cópias (perfis command-code, omp, machi, shalnark, uvogin, pakunoda; cmd em `~/.commandcode/skills/`; OMP CLI em `~/.agents/skills/`) conferindo com `diff -r`. Mudança relevante só vai ao repositório GitHub `Dylanopex/cli-inteligente-creator` com permissão explícita do Dylan; até lá, registre a mudança no relatório final como pendente de publicação.

## When to Use

- Dylan pede CLI, comando instalável, ou "transforma esse script em ferramenta".
- Automação que será rodada por ele ou por agente, de qualquer diretório.
- Modernizar CLI existente para JSON estável, exit codes, dry-run e doctor.
- Auditar, revisar ou otimizar CLI existente (seção Auditoria de CLI existente).
- **Regra OURO (Dylan, todas as situações):** escrever script é sempre delegado ao @command-code com esta skill carregada na tarefa, inclusive harness de teste, utilitário de um arquivo e descartável de uma execução. Chrollo não escreve script à mão; rodar o script pronto e conferir a saída real é do agente principal, e o relato do filho não substitui essa conferência. No brief do filho a verificação para em `py_compile`, `--help` e `--version` (no máximo um caso sintético); nunca mande o filho rodar os links/arquivos/serviços reais — isso é teste do agente principal e só atrasa a rodada. No `goal`/`context` do delegate_task não escreva nada entre `<` e `>` (tags HTML, placeholders tipo `<URL>`): o runtime rejeita com `unexpanded template marker` antes de despachar; escreva sem os sinais (ex.: "tag vip-root").
- Não use para: MCP server (use `mcp-builder` + `official/mcp/fastmcp`); wizard de setup humano (`official/devops/setup-wizard-generator`); bash curto sem JSON; GUI.

## Variante: utilitário atômico

Use quando o pedido é um script de UM comando ou UM arquivo (converter, crop, rename, probe pontual),
sem API/service/auth. Não force discovery, resolve, config em `~/.config`, lista de verbos nem companion skill.

O que continua obrigatório:
- `--help` e `--version`; argumentos explícitos para entrada e saída (nada de escolher pasta/arquivo por conta própria).
- `--json` imprime UM objeto JSON puro no stdout (`{"ok": true, "data": {...}}` ou `{"ok": false, "error": {"code", "message"}}`), exit 0 sucesso, 1 falha de processamento, 2 uso/argumento/entrada, 130 em Ctrl+C.
- Erros com código e mensagem; segredo nunca em log/saída.
- Escrita atômica: temporário na MESMA pasta do destino + `os.replace`; em erro apaga o temporário; nunca deixa arquivo parcial; nunca toca no arquivo de entrada.
- Validar argumentos e ambiente antes de processar; se depender de lib rara, `doctor --json` checa só o que ele usa.
- Teste mínimo: `--help`, `--version`, `doctor --json` (se existir), 1 execução real e casos de rejeição; sem harness, navegador ou screenshot.

O que NÃO se aplica: discovery/resolve, auth em camadas, cursor/paginação, dry-run (quando a operação é única e o destino é arquivo novo), retry/timeout de rede, companion skill e README de pacote (só se publicar).
Exemplos: `converter_png_webp_q95.py` e `smart_crop.py` em `~/Desktop/Conversao`.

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

### Sanidade de interpretador/PYTHONPATH (Python)

- Confira `which python3; python3 -V` e teste o import das libs que o script usa no interpretador que executa de fato (`#!/usr/bin/env python3`). Nesta máquina: `/usr/bin/python3` é 3.9.6 com Pillow; Homebrew 3.15.3 não tem Pillow.
- `PYTHONPATH` de outro ambiente (ex.: venv Python 3.14 do Hermes) contamina um interpretador antigo e quebra `import PIL` com `cannot import name '_imaging'`. Se o primeiro import falhar, remova de `sys.path` só as entradas vindas de `PYTHONPATH` e tente de novo; detalhes e snippet em `references/ambiente-runtime.md`.
- Teste com o ambiente limpo (`env -u PYTHONPATH <py> script doctor --json`) e com `PYTHONPATH` poluído (ex.: `PYTHONPATH=<venv-3.14>/site-packages <py> script doctor --json`); os dois precisam passar.
- Não confie num import que só funciona dentro da sua ferramenta: rode pelo PATH real (`/usr/bin/env python3 ...`) e também com `/usr/bin/python3`, se for o alvo.
- Em script de projeto que importa módulo local, `sys.dont_write_bytecode = True` antes do import evita `__pycache__` na árvore do projeto durante as execuções.

## Quick Reference

- Contrato completo, envelope JSON, exit codes, auth e companion skill: `references/contrato.md`.
- Skeleton Python sem dependências (stdlib, roda no 3.9+): `templates/cli_skeleton.py`.
- Empacotamento: `templates/pyproject.toml`, `templates/Makefile`.
- Stack por caso e orçamentos de performance: `references/stacks.md`.
- Checklist de auditoria de CLI existente: seção **Auditoria de CLI existente** abaixo.
- Complementos (skills, plugins, MCPs, hub/externos): `references/complementos.md`.
- Setup em máquina nova (o que checar e instalar antes de codar): `references/setup.md`.
- Ambiente/interpretador e `PYTHONPATH`: `references/ambiente-runtime.md`.
- Lições de campo de outros projetos: `references/pitfalls-de-campo.md`.

## Procedure

1. **Intake (fonte, jobs, nome, auth)**
   Identifique fonte (OpenAPI, docs, curl do DevTools, SDK, app web, script existente), jobs literais (`list drafts`, `download failed job logs`, `search messages`), nome do binário e auth. Cheque o nome com `command -v <nome>`; se já existe, escolha outro. Leia o código-fonte com `read_file`/`search_files`; não presuma endpoints.
   Com o Dylan, o escopo do intake é o script isolado: pense no script como projeto independente e não pergunte nem suponha qual app vai consumir o resultado. Quando faltam decisões, mande UMA pergunta por vez no texto do chat (não o formulário `clarify`, que tem timer), espere a resposta e formule a próxima a partir dela; não despeje uma bateria de perguntas de uma vez.
   Concluído quando: jobs, fonte, nome e auth estão explícitos e Dylan confirmou.

2. **Contrato do comando antes de codar**
   Esboce no chat e tenha aprovado: `--help`, `--version`, `doctor --json`, discovery (contas/workspaces/repos), resolve (nome/URL/slug para ID estável), leitura (`list`/`get` com `--limit` e cursor), escrita estreita (um verbo por ação, com `--dry-run`/`--preview`), escape hatch (`request`/`api`), `--json` em todo comando que devolve dado. Nunca exponha só `request`.
   Concluído quando: contrato escrito no chat e aprovado, com nome de cada comando e formato JSON; toda condição sobreposta, base de índice e campo opcional com arquivo está fechada ou escalada (ver "Contrato ambíguo, trabalho paralelo e relatório").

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
   Em utilitário atômico, dispense esta etapa. Nos demais, crie a skill de uso com `skill_manage(action="create")` em `~/.hermes/skills/<nome>/SKILL.md` (template em `references/contrato.md`): como verificar instalação, primeiro comando, auth, discovery, caminho seguro de leitura, escrita/dry-run, escape hatch, o que não fazer sem aprovação, 3 exemplos copiáveis. No README, documente a política JSON (envelope, sucesso, erro, exemplo por família).
   Concluído quando: a skill de uso existe, cita comandos reais testados, e a sessão seguinte opera o CLI só lendo ela.

## Contrato ambíguo, trabalho paralelo e relatório

- Antes de codar, liste decisões fechadas e dúvidas. Se regra se sobrepõe (duas classes para o mesmo token, ordem de `if`s, índice 0/1, campo opcional) ou o texto admite duas leituras, pare e pergunte; não escolha em silêncio. Condições no mesmo campo pedem ORDEM explícita; repita e teste cada ramo.
- Trabalho paralelo: um worktree/branch por agente, ownership disjunto, zero edição de doc central nos branches (o integrador escreve depois) e emenda testada em clone novo pós-merge. Módulo dependente de outro branch: implemente contra assinatura congelada, sem stubs, e declare "não verificado end-to-end (depende de X)".
- Relatório final separa "Testado" (comando + resultado) de "Não verificado" e lista "Decisões tomadas" fora do contrato. JSON: índice 1-based espelhando item/linha, classes sem sobreposição ou com prioridade declarada, arquivo opcional validado quando presente.

Detalhamento, modelo de brief e modelo de relatório em `references/paralelo-e-contrato.md`.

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
6. Ao publicar versão nova, atualize as cópias locais (default, command-code, omp, cmd e `~/.agents/skills/cli-inteligente-creator`) e confira com `diff -r`; as cópias do cmd e do OMP CLI permanecem sem referências Hermes.
7. **Frontmatter no schema Agent Skills** (para o `quick_validate` do skill-creator aceitar): no topo só `name`, `description`, `license`, `compatibility`, `metadata` (e `allowed-tools`); `author`, `version` e `platforms` vão dentro de `metadata` (tags e related_skills em `metadata.hermes`). Valide com `python3 ~/.hermes/skills/skill-creator/scripts/quick_validate.py <pasta-da-skill>` (requer `pyyaml` no Python que roda). A mensagem `Unexpected key(s) in SKILL.md frontmatter: author, platforms, version` é esse desvio; o Hermes carrega os dois formatos, mas validator e registry olham as chaves permitidas. Ao subir versão, acerte também a versão citada no README e o `metadata.version` de **cada** cópia.
8. **Clone de prova depois do push**: `git clone --depth 1 <URL> ~/.hermes/cache/scratch/clone-check-<hora>`, confira `git rev-parse --short HEAD` igual ao `gh api repos/<owner>/<repo>/commits/main --jq '.sha[0:7]'`, e no clone as versões de `SKILL.md`, `cmd/<nome>/SKILL.md` e o texto/versão do README. Só isso prova que quem instalar por clone pega a versão nova; `push` com sucesso não é a resposta final.

## Pitfalls
- Não use `-f` curto para duas opções (Typer/Click fica ambíguo).
- Comando interativo nunca bloqueia quando stdin não é TTY; ofereça `--yes` e defaults.
- Não esconda escrita em verbo amplo (`fix`, `sync`, `auto`); escrita é verbo nomeado com `--dry-run`.
- Não coloque dependência pesada no import de topo; startup é requisito.
- Não crie CLI com nome já ocupado no PATH; `command -v` primeiro.
- Ao delegar a escrita de um script, liste no brief os únicos caminhos que o filho pode criar/alterar (o script, o atalho) e proíba arquivos de probe/teste no scratch e skill companion fora do pedido; sem isso ele deixa sobras que o Dylan manda limpar.
- SKILL.md carrega inteiro no contexto de toda sessão que a usa: mantenha o corpo enxuto e mova profundidade para `references/<tópico>.md` com um ponteiro no corpo. O lint de skill acusa `oversized-body` quando passa disso.
- Cópias desta skill: default em `~/.hermes/skills/software-development/cli-inteligente-creator` (texto com ferramentas Hermes); perfis command-code, omp, machi, shalnark, uvogin e pakunoda em `~/.hermes/profiles/<nome>/skills/software-development/cli-inteligente-creator` (idênticas à default); versão adaptada para o cmd em `~/.commandcode/skills/cli-inteligente-creator` e para o CLI OMP em `~/.agents/skills/cli-inteligente-creator` (sem `terminal`/`skill_manage`/`~/.hermes`; companion skill em `~/.commandcode/skills/<nome>/`). Ao editar a default, sincronize as cópias e mantenha as adaptadas sem referências Hermes; confirme com `diff -r` e `cmd skills list`. Ao sincronizar uma cópia, copie arquivos (`cp <origem>/SKILL.md <destino>/SKILL.md`) ou use `rsync`; `cp -R <origem> <destino-que-já-existe>` aninha a pasta de origem dentro do destino (skills/.../cli-inteligente-creator/cli-inteligente-creator), então confira com `diff -rq` depois.
- Contrato que promete bloquear divergência em várias dimensões (preço, quantidade, unidade, validade): escreva um caso de teste por dimensão. O corpus/input de referência costuma exercitar só uma delas e as outras passam batido na verificação, ficando só no README.
- Projeto com saída de referência byte a byte (corpus/golden): rode a geração sobre o corpus e compare com `diff`/hash depois de CADA correção; o golden é o teste de regressão e precisa seguir idêntico para o ajuste valer.
- No README/contrato, exemplifique cada campo aninhado (lista de objetos, mapa chave→valor) com um exemplo preenchido; campo vazio (`[]` ou `{}`) não mostra o schema e vira ambiguidade quando o campo evolui.
- Ponta solta apontada no próprio relatório (typo, singular/plural, exemplo faltando, limitação) se corrige antes de encerrar, não fica como observação; o dono cobra que não fique ponta solta.
- Escrita atômica com `tempfile.mkstemp` + `os.replace` cria o arquivo de destino com permissão 0600; se o consumidor espera leitura ampla, defina 0644 no contrato (chmod antes do replace) e documente.
- Spec de CLI com condições no mesmo campo (classificação, fallback, prioridade): feche a ORDEM das condições no brief (se X então classe1 mesmo com Y; senão se Y descarta; senão classe2). Agente segue o texto literalmente; condição fora de ordem vira bug silencioso que passa nos testes de exit code. Se o texto do brief soar ambíguo mesmo assim, o agente para e pergunta antes de codar.
- Quando o CLI é dividido entre agentes paralelos por módulo/arquivo, congele no plano as assinaturas cruzadas e os campos de retorno; cada agente valida só a própria camada, e o integrador faz merge e testa as emendas num clone novo, conferindo efeito final (string, JSON, arquivo) e não só exit 0.
- Agente de módulo isolado, sem a dependência mergeada, separa no relatório "Testado" (com comando e resultado) de "Não verificado end-to-end (depende de X)"; nunca cola os dois nem escreve "ok" para o que só leu.
- Em relatório JSON, não invente indexação: item/linha espelhando tabela é 1-based; classes de diferença não se sobrepõem ou têm prioridade declarada; arquivo opcional citado no índice é validado quando presente.
- Rodada paralela: documentação central (README/agent.md/log) fica com o integrador; branch de agente não edita doc central. Drift de docs entre branches vira conflito e retrabalho.
- Ao verificar CLI entregue por outro agente, rode você mesmo um script em scratch com a matriz de casos (args, exit esperado, código de erro esperado, stdout que precisa ser JSON puro validado por `json.loads`) cobrindo cada código declarado no README; o relato do agente não substitui isso.
- CLI que seleciona ou extrai entre candidatas (maior imagem, melhor correspondência) tem um critério de aceite além do contrato: exit 0 e JSON puro podem carregar o item errado. Rode nas entradas reais do dono e confira o resultado semântico (o arquivo baixado é a foto do produto, não logo, banner ou item vizinho) antes de dizer que passou; a matriz de exit code/JSON não vê isso. Em imagem, meça com Pillow (`env -u PYTHONPATH /usr/bin/python3`) e olhe com `vision_analyze` o produto e o fundo; nome de arquivo, URL e `alt` mentem.
- Lições de campo de outros projetos (port JS→Python, modelo local, UI/HTML, delegação one-shot, uv) e verificações específicas (GUI, UI/HTML, fallback local) estão em `references/pitfalls-de-campo.md`.

## Verification

- [ ] Contrato aprovado por Dylan antes do código
- [ ] Decisões e ambiguidades do contrato listadas antes de codar; condições sobrepostas com ordem declarada
- [ ] Em trabalho paralelo: worktree/branch próprio, ownership disjunto, docs centrais no integrador, emenda testada em clone novo depois do merge
- [ ] Relatório separa "Testado" (com comando e resultado) de "Não verificado" (com dependência que faltou)
- [ ] JSON: índice 1-based quando espelha item/linha; classes exclusivas ou com prioridade; arquivo opcional existente validado; exemplo preenchido no README
- [ ] `doctor --json` e `--json` de leitura validam como JSON puro no stdout
- [ ] Em CLI de seleção/extração: resultado semântico conferido nas entradas reais do dono, não só exit code e JSON
- [ ] Escrita exige `--dry-run`/confirmação; auth nunca aparece em saída nem log
- [ ] `command -v <nome>` funciona e smoke test rodou de `/tmp`
- [ ] Startup medido contra o orçamento do stack
- [ ] Companion skill em `~/.hermes/skills/<nome>/` com 3 exemplos testados (dispensada em utilitário atômico)
- [ ] Em auditoria: baseline de startup e relatório P0-P3 entregues antes de editar
- [ ] Skill publicada: frontmatter no schema Agent Skills passa no `quick_validate.py` e um clone raso confirma no `HEAD` remoto a versão nova (SKILL.md, cópia cmd e README)
- [ ] Casos específicos (GUI, UI/HTML, modelo local): ver `references/pitfalls-de-campo.md`

