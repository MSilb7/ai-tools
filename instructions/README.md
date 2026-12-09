# Shared standing instructions

`PROJECT_HANDOFF.md` is the canonical, provider-neutral source for continuous handoff
readiness, early dashboard design alignment and the conditional Cloudflare-hosted build-provider preference. Edit it here, not in a local copy.
Like shared skills, installed instructions use the current checkout, including uncommitted edits.
Keep the canonical checkout on `main`.

From the repository root:

```sh
python3 scripts/install-instructions.py --dry-run
python3 scripts/install-instructions.py
python3 -m unittest discover -s scripts -p 'test_install_instructions.py'
```

The installer preserves existing Codex and Claude global instructions and adds a shared-file
pointer only when absent. Both `~/.codex/AGENTS.md` and `~/.claude/CLAUDE.md` direct agents to
`~/.agents/PROJECT_HANDOFF.md`, which links through the stable `~/.ai-tools` anchor to this
directory. An identical local handoff file can be converted to a link; differing content or
conflicting links stop installation before changes. Reconcile differences into the canonical
source before retrying. `--home` supports isolated installation and verification.

The dashboard rule requires an early visual preview and an analysis task for a new dashboard
or substantial redesign. It reuses accepted designs, exempts routine fixes, supports explicit
delegation, and separates synthetic design validation from live-data readiness. Project-specific
accepted designs still belong in each project's own maintained documents.

Local setup verified December 8, 2026: both provider instruction files already contained the
shared-file pointer. Filesystem wiring is verifiable here; a fresh Claude or Codex session must
load its global instructions to apply the rule. This does not configure hosted runtimes that
do not mount these files; those need the same pointer and canonical source installed separately.
