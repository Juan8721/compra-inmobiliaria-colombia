#!/usr/bin/env python3
"""
Instalador multiagente y multiplataforma (macOS, Linux y Windows) para el Agent Skill
`compra-inmobiliaria-colombia`.

Compatible con:
- Claude Code (`~/.claude/skills/compra-inmobiliaria-colombia`)
- Gemini CLI (`~/.gemini/skills/compra-inmobiliaria-colombia`)
- Google Antigravity (`~/.gemini/config/skills/compra-inmobiliaria-colombia`)
- OpenAI Codex (`~/.codex/skills/compra-inmobiliaria-colombia`)
- Estándar Agent Skills (`~/.agents/skills/compra-inmobiliaria-colombia`)
- Empaquetado ZIP listo para subir en Claude.ai / Claude Desktop (`--package-claude-zip`)

Sin dependencias externas (Python 3.10+ estándar).
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, List

SKILL_NAME = "compra-inmobiliaria-colombia"

DESTINOS_RELATIVOS: Dict[str, str] = {
    "claude": f".claude/skills/{SKILL_NAME}",
    "gemini": f".gemini/skills/{SKILL_NAME}",
    "antigravity": f".gemini/config/skills/{SKILL_NAME}",
    "codex": f".codex/skills/{SKILL_NAME}",
    "agents": f".agents/skills/{SKILL_NAME}",
}

IGNORAR_EN_COPIA = {
    ".git",
    "__pycache__",
    ".DS_Store",
    ".pytest_cache",
    ".mypy_cache",
}


def _reconfigure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _rmtree_safe(path: Path) -> None:
    def _handle_readonly(func, target_path, _exc):
        os.chmod(target_path, stat.S_IWRITE | stat.S_IREAD)
        func(target_path)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_handle_readonly)
    else:  # pragma: no cover
        shutil.rmtree(path, onerror=_handle_readonly)


def _ignore_filter(_src: str, names: List[str]) -> List[str]:
    return [n for n in names if n in IGNORAR_EN_COPIA or n.endswith((".pyc", ".pyo", ".tmp"))]


def _validar_home(raw_home: Path, parser: argparse.ArgumentParser) -> Path:
    expanded = Path(raw_home).expanduser()
    if expanded.is_symlink():
        parser.error(f"El directorio --home no puede ser un enlace simbólico: {expanded}")
    if not expanded.exists() or not expanded.is_dir():
        parser.error(f"El directorio --home no existe o no es válido: {expanded}")
    home_root = expanded.resolve(strict=True)
    if home_root == Path(home_root.anchor):
        parser.error(f"Se rechaza usar la raíz del sistema como --home: {home_root}")
    return home_root


def _validar_destino(
    home_root: Path, rel_dest: str, force: bool, parser: argparse.ArgumentParser
) -> Path:
    parts = Path(rel_dest).parts
    if len(parts) < 2:
        parser.error(f"Ruta de instalación demasiado superficial: {rel_dest}")

    cursor = home_root
    for segment in parts[:-1]:
        cursor = cursor / segment
        if cursor.is_symlink():
            parser.error(f"Se detectó un enlace simbólico inesperado en la ruta padre: {cursor}")
        if cursor.exists() and not cursor.is_dir():
            parser.error(f"Un componente padre no es un directorio: {cursor}")

    target = home_root / rel_dest
    if target.is_symlink():
        parser.error(f"No se permite sobrescribir un enlace simbólico en destino: {target}")

    if target.exists():
        if not force:
            parser.error(f"Ya existe {target}. Usa --force para actualizar la instalación existente.")
        if not target.is_dir():
            parser.error(f"El destino existente no es un directorio válido: {target}")
        real_target = target.resolve(strict=True)
        if not real_target.is_relative_to(home_root) or len(real_target.relative_to(home_root).parts) < 2:
            parser.error(f"El destino resuelto escapa de --home: {real_target}")
        skill_md = real_target / "SKILL.md"
        if not skill_md.is_file() or skill_md.is_symlink():
            parser.error(f"Se rechaza sobrescribir {target}: falta SKILL.md verificable.")
        header = skill_md.read_text(encoding="utf-8", errors="replace")[:1024]
        if f"name: {SKILL_NAME}" not in header:
            parser.error(f"Se rechaza sobrescribir {target}: SKILL.md no pertenece a {SKILL_NAME}.")
    return target


def _instalar_atomico(source: Path, target: Path) -> None:
    if source.resolve() == target.resolve():
        print(f"Omitido (el destino coincide con el origen): {target}")
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    staging_root = Path(tempfile.mkdtemp(prefix=f".{SKILL_NAME}-stage-", dir=target.parent))
    staged_pkg = staging_root / SKILL_NAME
    backup_path: Path | None = None

    try:
        shutil.copytree(source, staged_pkg, ignore=_ignore_filter)
        if target.exists():
            backup_path = target.parent / f".{SKILL_NAME}-backup-{os.getpid()}"
            if backup_path.exists():
                _rmtree_safe(backup_path)
            target.rename(backup_path)
        staged_pkg.rename(target)
        if backup_path and backup_path.exists():
            _rmtree_safe(backup_path)
    except Exception:
        if backup_path and backup_path.exists() and not target.exists():
            backup_path.rename(target)
        raise
    finally:
        if staging_root.exists():
            _rmtree_safe(staging_root)


def empaquetar_zip_claude(source: Path, destino_zip: Path) -> Path:
    """
    Genera un archivo .zip limpio con `compra-inmobiliaria-colombia/SKILL.md` en la raíz del paquete,
    listo para subir en Claude.ai / Claude Desktop (Settings -> Capabilities -> Skills) o compartir.
    """
    destino_zip = destino_zip.expanduser().resolve()
    destino_zip.parent.mkdir(parents=True, exist_ok=True)

    excluir_dirs = {".git", ".github", "__pycache__", ".pytest_cache", ".mypy_cache"}
    with zipfile.ZipFile(destino_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for ruta in sorted(source.rglob("*")):
            if not ruta.is_file():
                continue
            rel = ruta.relative_to(source)
            if any(part in excluir_dirs for part in rel.parts):
                continue
            if ruta.name == ".DS_Store" or ruta.suffix in (".pyc", ".pyo", ".tmp"):
                continue
            arcname = Path(SKILL_NAME) / rel
            zf.write(ruta, arcname.as_posix())
    return destino_zip


def main(argv: List[str] | None = None) -> int:
    _reconfigure_stdio()
    parser = argparse.ArgumentParser(
        description=(
            f"Instala el Agent Skill '{SKILL_NAME}' en Claude Code, Gemini CLI, "
            "Google Antigravity, Codex y/o ~/.agents/skills."
        )
    )
    parser.add_argument(
        "--agent",
        choices=["all", "claude", "gemini", "antigravity", "codex", "agents"],
        default="all",
        help="Agente destino (por defecto 'all': instala en todos).",
    )
    parser.add_argument(
        "--home",
        type=Path,
        default=Path.home(),
        help="Directorio home alternativo (útil para pruebas aisladas).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Actualiza instalaciones previas verificadas si ya existen.",
    )
    parser.add_argument(
        "--package-claude-zip",
        type=Path,
        default=None,
        help="Genera un .zip portable para subir en Claude.ai / Claude Desktop en la ruta indicada.",
    )
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[1]
    if not (repo_root / "SKILL.md").is_file():
        parser.error(f"No se encontró SKILL.md en el directorio origen: {repo_root}")

    if args.package_claude_zip is not None:
        zip_path = empaquetar_zip_claude(repo_root, args.package_claude_zip)
        print(f"Paquete ZIP generado: {zip_path}")
        return 0

    home_root = _validar_home(args.home, parser)
    selected = list(DESTINOS_RELATIVOS) if args.agent == "all" else [args.agent]
    targets = [_validar_destino(home_root, DESTINOS_RELATIVOS[k], args.force, parser) for k in selected]

    for target in targets:
        _instalar_atomico(repo_root, target)
        print(f"Instalado: {target}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as exc:
        print(f"Error de sistema: {exc}", file=sys.stderr)
        sys.exit(1)
