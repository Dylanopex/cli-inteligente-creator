#!/usr/bin/env python3
"""Skeleton de CLI agent-first, sem dependências (Python 3.9+).

stdout = dados (humano ou JSON puro com --json); stderr = diagnóstico.
Exit codes: 0 ok, 1 uso/validação, 2 falha operacional, 130 cancelado.
Troque APP_TOKEN, CONFIG_PATH, o transporte e os comandos pelos do serviço.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path
from typing import Any, Optional

VERSION = "0.1.0"
EXIT_OK = 0
EXIT_USAGE = 1
EXIT_OP = 2
EXIT_CANCEL = 130

ENV_TOKEN = "APP_TOKEN"  # nome padrão do serviço
CONFIG_PATH = Path.home() / ".config" / "meu-cli" / "config.json"
SECRET_HINTS = ("token", "secret", "password", "api_key", "apikey", "authorization")


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if any(h in k.lower() for h in SECRET_HINTS) and isinstance(v, str):
                out[k] = "***"
            else:
                out[k] = redact(v)
        return out
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def emit_json(payload: dict) -> None:
    sys.stdout.write(json.dumps(redact(payload), ensure_ascii=False, sort_keys=True) + "\n")
    sys.stdout.flush()


def emit_error(args: argparse.Namespace, command: str, started: float, code: str, message: str, hint: str = "") -> None:
    if getattr(args, "json", False):
        emit_json({
            "ok": False,
            "error": {"code": code, "message": message, "hint": hint},
            "meta": {"command": command, "duration_ms": int((time.monotonic() - started) * 1000)},
        })
    else:
        print("erro [{}]: {}".format(code, message), file=sys.stderr)
        if hint:
            print("dica: {}".format(hint), file=sys.stderr)


def emit_ok(args: argparse.Namespace, command: str, started: float, data: Any, human: Optional[str] = None) -> None:
    if getattr(args, "json", False):
        emit_json({
            "ok": True,
            "data": data,
            "meta": {"command": command, "duration_ms": int((time.monotonic() - started) * 1000)},
        })
    else:
        print(human if human is not None else json.dumps(data, ensure_ascii=False, indent=2))


class CliError(Exception):
    def __init__(self, code: str, message: str, hint: str = "", exit_code: int = EXIT_OP):
        super().__init__(message)
        self.code = code
        self.message = message
        self.hint = hint
        self.exit_code = exit_code


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}
    try:
        return json.loads(CONFIG_PATH.read_text())
    except Exception:
        return {}


def auth_source() -> str:
    if os.environ.get(ENV_TOKEN):
        return "env"
    if load_config().get("token"):
        return "config"
    return "missing"


def cmd_doctor(args: argparse.Namespace) -> tuple:
    source = auth_source()
    data = {
        "version": VERSION,
        "python": platform.python_version(),
        "ready": source != "missing",
        "auth_source": source,
        "config_path": str(CONFIG_PATH),
        "config_exists": CONFIG_PATH.exists(),
        "endpoint": "(defina aqui)",
    }
    human = "\n".join("{}: {}".format(k, v) for k, v in data.items())
    if source == "missing":
        human += "\npasso que falta: export {} ou crie {}".format(ENV_TOKEN, CONFIG_PATH)
    return data, human


def cmd_read(args: argparse.Namespace) -> tuple:
    if auth_source() == "missing":
        raise CliError(
            "AUTH_MISSING",
            "Token ausente.",
            "export {}=... ou crie {} com chave token".format(ENV_TOKEN, CONFIG_PATH),
            EXIT_USAGE,
        )
    # TODO: transporte real com timeout; exemplo:
    # data = transport.get_json("/items", limit=args.limit, timeout=args.timeout)
    data = {"items": [], "limit": args.limit, "note": "substitua por chamada real"}
    return data, None


def cmd_write(args: argparse.Namespace) -> tuple:
    plan = {"action": "create", "target": args.name, "dry_run": bool(args.dry_run)}
    if args.dry_run:
        return {"planned": plan, "executed": False}, None
    if not args.yes and not sys.stdin.isatty():
        raise CliError(
            "CONFIRM_REQUIRED",
            "Escrita exige --dry-run ou --yes quando stdin não é TTY.",
            "rode com --dry-run primeiro",
            EXIT_USAGE,
        )
    # TODO: execute a escrita real só aqui
    return {"planned": plan, "executed": True}, None


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="saída JSON estável")

    parser = argparse.ArgumentParser(prog="meu-cli", description="CLI agent-first de exemplo.")
    parser.add_argument("--version", action="version", version="%(prog)s {}".format(VERSION))
    parser.add_argument("--json", action="store_true", default=False, help="saída JSON estável")

    sub = parser.add_subparsers(dest="command", required=True, metavar="comando")

    sub.add_parser("doctor", parents=[common], help="verifica config, auth e versão")

    p_read = sub.add_parser("read", parents=[common], help="exemplo de leitura com limite")
    p_read.add_argument("--limit", type=int, default=20)
    p_read.add_argument("--timeout", type=float, default=15.0)

    p_write = sub.add_parser("write", parents=[common], help="exemplo de escrita estreita")
    p_write.add_argument("name")
    p_write.add_argument("--dry-run", action="store_true")
    p_write.add_argument("--yes", action="store_true")

    return parser


HANDLERS = {
    "doctor": cmd_doctor,
    "read": cmd_read,
    "write": cmd_write,
}


def main(argv: Optional[list] = None) -> int:
    started = time.monotonic()
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_OK if exc.code in (0, None) else EXIT_USAGE

    command = getattr(args, "command", "") or ""
    try:
        data, human = HANDLERS[command](args)
        emit_ok(args, command, started, data, human)
        return EXIT_OK
    except CliError as err:
        emit_error(args, command, started, err.code, err.message, err.hint)
        return err.exit_code
    except KeyboardInterrupt:
        emit_error(args, command, started, "CANCELLED", "Cancelado.")
        return EXIT_CANCEL
    except Exception as exc:  # noqa: BLE001
        emit_error(args, command, started, "UNEXPECTED", str(exc), "verifique logs e tente com --verbose")
        return EXIT_OP


if __name__ == "__main__":
    sys.exit(main())
