#!/usr/bin/env python3
"""Install shared instructions without replacing divergent local content."""
import argparse
from pathlib import Path


def install(home, repo, dry_run=False):
    anchor = home / '.ai-tools'
    source = repo / 'instructions/PROJECT_HANDOFF.md'
    shared = home / '.agents/PROJECT_HANDOFF.md'
    target = anchor / 'instructions/PROJECT_HANDOFF.md'
    providers = [home / '.codex/AGENTS.md', home / '.claude/CLAUDE.md']
    # Preflight every conflict before any mutation.
    if (anchor.exists() or anchor.is_symlink()) and anchor.resolve() != repo.resolve():
        raise ValueError(f'Conflicting repository anchor: {anchor}')
    if shared.is_symlink():
        if shared.resolve() != source.resolve():
            raise ValueError(f'Conflicting shared instruction link: {shared}')
    elif shared.exists() and shared.read_bytes() != source.read_bytes():
        raise ValueError(f'Local instructions differ; reconcile before installing: {shared}')
    for path in providers:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f'Provider instructions require manual reconciliation: {path}')
    pointer = f'Read and follow the shared standing instructions in `{shared}`.'
    for path in providers:
        text = path.read_text() if path.exists() else ''
        if str(shared) not in text:
            print(f'{"Would append" if dry_run else "Appending"} shared pointer: {path}')
            if not dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text.rstrip() + '\n\n' + pointer + '\n')
        else:
            print(f'Existing shared pointer: {path}')
    print(f'{"Would link" if dry_run else "Linking"} {shared} -> {target}')
    if dry_run:
        return
    if not anchor.exists():
        anchor.parent.mkdir(parents=True, exist_ok=True)
        anchor.symlink_to(repo, target_is_directory=True)
    shared.parent.mkdir(parents=True, exist_ok=True)
    if not shared.is_symlink():
        if shared.exists():
            shared.unlink()  # Content equality was checked above; canonical copy is retained.
        shared.symlink_to(target)
    assert shared.resolve() == source.resolve()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--home', type=Path, default=Path.home(), help='Installation home (for isolated setup/tests)')
    args = parser.parse_args()
    try:
        install(args.home.resolve(), Path(__file__).resolve().parent.parent, args.dry_run)
    except (ValueError, OSError) as exc:
        parser.exit(1, f'install-instructions: {exc}\n')
