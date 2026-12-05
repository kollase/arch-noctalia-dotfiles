#!/usr/bin/env python3
"""Preview/copy selected dotfiles, or restore a previous snapshot. No root actions."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent.parent


def source_files(directory):
    return {p.relative_to(directory).as_posix(): p
            for p in directory.rglob('*') if p.is_file()}


def check_target(home, relative):
    target = home / relative
    # Refuse parent symlinks that would redirect a write outside this home.
    if not target.parent.resolve().is_relative_to(home):
        raise ValueError(f'Parent directory points outside HOME: {relative}')
    if target.is_dir() and not target.is_symlink():
        raise ValueError(f'Expected a file, found a directory: {relative}')
    return target


def copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    # Replace an existing file/link atomically, without writing through a link.
    with tempfile.TemporaryDirectory(prefix='.dotfiles-', dir=target.parent) as tmp:
        staged = Path(tmp) / 'file'
        shutil.copy2(source, staged, follow_symlinks=False)
        os.replace(staged, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='write files; default is preview')
    parser.add_argument('--terminal-only', action='store_true', help='only Foot, Zsh and Fastfetch')
    parser.add_argument('--thinkbook', action='store_true', help='also copy ThinkBook display/camera profile')
    parser.add_argument('--restore', type=Path, metavar='BACKUP', help='restore a backup from this script')
    args = parser.parse_args()
    if args.terminal_only and args.thinkbook:
        parser.error('--terminal-only and --thinkbook are separate modes')
    if args.restore and (args.terminal_only or args.thinkbook):
        parser.error('--restore cannot be combined with profile options')
    if args.apply and os.geteuid() == 0:
        parser.error('Run as your desktop user, without sudo')
    if os.environ.get('XDG_CONFIG_HOME') not in (None, '', str(Path.home() / '.config')):
        parser.error('This snapshot expects the standard ~/.config location')

    home = Path.home().resolve()
    sources = source_files(ROOT / 'home')
    profile = source_files(ROOT / 'profiles/thinkbook-13x/home')
    if args.restore:
        backup = args.restore.expanduser().resolve()
        records = json.loads((backup / 'manifest.json').read_text())
        allowed = sources.keys() | profile.keys()
        if not isinstance(records, dict) or not records.keys() <= allowed:
            parser.error('Backup contains unknown paths')
        for relative, existed in records.items():
            target = check_target(home, relative)
            if not isinstance(existed, bool):
                parser.error('Invalid backup record')
            saved = backup / 'home' / relative
            if existed and not (saved.exists() or saved.is_symlink()):
                parser.error(f'Backup file is missing: {relative}')
            print(('RESTORE ' if existed else 'REMOVE  ') + str(target))
        if args.apply:
            for relative, existed in records.items():
                target = check_target(home, relative)
                if existed:
                    copy_file(backup / 'home' / relative, target)
                elif target.exists() or target.is_symlink():
                    target.unlink()
            print('Restored. Reload Noctalia and open a new terminal.')
        else:
            print('Preview only. Add --apply to restore these files.')
        return

    if args.terminal_only:
        sources = {name: path for name, path in sources.items()
                   if name == '.zshrc' or name.startswith(('.config/foot/', '.config/fastfetch/'))
                   or name == '.config/noctalia/60-foot.toml'}
    if args.thinkbook:
        sources.update(profile)
    sources = dict(sorted(sources.items()))
    for relative in sources:
        print('COPY    ' + str(check_target(home, relative)))
    if not args.apply:
        print('Preview only. Add --apply to back up and copy these files.')
        return

    base = home / '.local/state/arch-noctalia-dotfiles'
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup = Path(tempfile.mkdtemp(prefix=datetime.now().strftime('%Y%m%d-%H%M%S-'), dir=base))
    records = {}
    # Back up every original before replacing any live configuration.
    for relative in sources:
        target = check_target(home, relative)
        records[relative] = target.exists() or target.is_symlink()
        if records[relative]:
            saved = backup / 'home' / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved, follow_symlinks=False)
    (backup / 'manifest.json').write_text(json.dumps(records, indent=2) + '\n')
    print(f'Backup: {backup}', flush=True)
    print(f'Restore: python3 scripts/apply.py --restore "{backup}" --apply', flush=True)

    for relative, source in sources.items():
        copy_file(source, check_target(home, relative))
    for relative in ('.cache/zsh', '.cache/zsh/completions', '.local/state/zsh'):
        directory = home / relative
        if not directory.resolve().is_relative_to(home):
            raise ValueError(f'Directory points outside HOME: {relative}')
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        directory.chmod(0o700)
    history = home / '.local/state/zsh/history'
    if not history.exists():
        history.touch(mode=0o600)
    print('Copied. Next: follow the validation/reload steps in docs/install.md.')


if __name__ == '__main__':
    main()
