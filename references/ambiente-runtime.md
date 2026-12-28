# Ambiente e interpretador (Python) — sanidade antes de entregar

## Interpretadores desta máquina

- `python3` no PATH (shell normal): `/usr/bin/python3` 3.9.6, com Pillow do sistema (medido 11.3.0 no
  ambiente limpo). É o alvo do shebang `#!/usr/bin/env python3`.
- Homebrew: `/opt/homebrew/bin/python3` 3.15.3, sem Pillow.
- Hermes: venv Python 3.14.9 dentro de `~/.hermes/installs/.../venv`.
- Regra: `python3 -V` e teste o import das libs que o script usa no interpretador que executa de fato;
  não diga que falta dependência sem conferir qual Python tem a lib.

## Armadilha real: `PYTHONPATH` de outro Python

O terminal de ferramentas pode exportar `PYTHONPATH` apontando para o venv de outro interpretador
(ex.: `.../venv/lib/python3.14/site-packages`). Um `/usr/bin/python3` 3.9 então tenta importar o
Pillow errado e falha com `cannot import name '_imaging' from 'PIL'`. O script morre com
`DEPENDENCY_MISSING` mesmo tendo Pillow bom no sistema.

Solução no script que precisa de Pillow (tentar limpo primeiro e, se falhar, tirar do `sys.path`
apenas as entradas vindas de `PYTHONPATH`):

```python
import os
import sys

def import_pillow():
    try:
        from PIL import Image
        return Image
    except Exception as first_error:
        raw = os.environ.get("PYTHONPATH", "")
        polluted = [p for p in raw.split(os.pathsep) if p]
        sys.path[:] = [p for p in sys.path if p not in polluted]
        try:
            from PIL import Image
            return Image
        except Exception:
            raise RuntimeError(f"Pillow (PIL) indisponível: {first_error}") from first_error
```

Mesma ideia vale para qualquer lib compilada (numpy, etc.). Não apague `PYTHONPATH` do ambiente do
usuário; filtre só dentro do processo do script.

## Testes obrigatórios de ambiente (dois cenários)

```bash
# ambiente limpo
env -u PYTHONPATH /usr/bin/python3 script.py doctor --json

# ambiente poluído (simula o terminal de ferramentas)
PYTHONPATH=/Users/dylanmac/.hermes/installs/755d18fbe26cd996/environments/486de310435d4ab4961f6c992afb9ad4/venv/lib/python3.14/site-packages \
  /usr/bin/python3 script.py doctor --json

# execução real pelo PATH, como o usuário/chamador vai fazer
/usr/bin/env python3 script.py --input ... --output ... --json
```

- Os dois cenários precisam sair 0. Se só o limpo passar, o script não está pronto.
- `doctor --json` deve reportar o interpretador/versão e as libs que o script realmente usa
  (ex.: `pillow`), não um inventário de coisas que ele não importa.

## Sintaxe e versão

- `python3` do PATH é 3.9.6: evite sintaxe 3.10+ (`match`, `X | Y`, `zip(strict=...)`) em script que
  roda com `/usr/bin/env python3`; use `typing.Optional`, `from __future__ import annotations` se precisar.
- Para ver se o shebang funciona de verdade, execute o arquivo direto (`./script.py --help`), não só
  `python3 script.py`.
