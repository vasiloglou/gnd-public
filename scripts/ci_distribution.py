"""Decide whether the development workflow can omit distribution acceptance."""

import json
import os
import subprocess
import sys
import tomllib
from pathlib import PurePosixPath


def git(*args):
    return subprocess.check_output(['git', *args])


def other_settings(revision, name):
    """Remove only DVT entries from the shared client settings."""
    text = git('show', f'{revision}:{name}').decode()
    claude = name == '.claude/settings.json'
    settings = json.loads(text) if claude else tomllib.loads(text)
    if claude:
        settings.get('extraKnownMarketplaces', {}).pop('dvt', None)
    plugins = settings.get('enabledPlugins' if claude else 'plugins', {})
    for key in ('dvtm@dvt', 'dvtp@dvt', 'dvt-phase@dvt'):
        plugins.pop(key, None)
    return settings


def devtools_only(event, base):
    if not base or event not in ('pull_request', 'push'):
        return False
    try:
        if event == 'pull_request':
            # Compare the whole PR, excluding unrelated work merged into its base.
            base, = git('merge-base', '--all', base, 'HEAD').decode().splitlines()
        # A push compares both endpoints directly. A rename must check both paths.
        diff = git('diff', '--no-renames', '--name-only', '-z', '--ignore-submodules=none',
                   base, 'HEAD', '--')
        if not diff:
            return False
        # Never let a proposed receipt declare another changed file to be tooling.
        managed = json.loads(git('show', f'{base}:.devtools-receipt.json'))['files']
        if not isinstance(managed, dict):
            return False
        for raw in diff.removesuffix(b'\0').split(b'\0'):
            name = os.fsdecode(raw)
            path = PurePosixPath(name)
            if name in ('.devtools.toml', '.devtools-receipt.json') or path.is_relative_to('.devtools'):
                continue
            if name in managed and any(path.is_relative_to(root) for root in (
                '.claude/skills', '.codex/skills', 'scripts',
            )):
                continue
            if (name in ('.claude/settings.json', '.codex/config.toml')
                    and other_settings(base, name) == other_settings('HEAD', name)):
                continue
            return False
        return True
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f'Cannot establish a dev-tools-only change. Running distribution checks. {error}',
              file=sys.stderr)
        return False


if __name__ == '__main__':
    skip = devtools_only(os.environ['GITHUB_EVENT_NAME'], os.environ['BASE_SHA'])
    print(f'devtools_only={str(skip).lower()}')
