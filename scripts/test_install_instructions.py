import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('installer', Path(__file__).with_name('install-instructions.py'))
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallInstructionsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / 'home'
        self.repo = self.root / 'repo'
        self.source = self.repo / 'instructions/PROJECT_HANDOFF.md'
        self.source.parent.mkdir(parents=True)
        self.source.write_text('Shared rules\n')

    def test_install_preserves_provider_text_and_is_idempotent(self):
        claude = self.home / '.claude/CLAUDE.md'
        claude.parent.mkdir(parents=True)
        claude.write_text('Existing rules\n')
        installer.install(self.home, self.repo)
        first = claude.read_text()
        installer.install(self.home, self.repo)
        self.assertEqual(claude.read_text(), first)
        self.assertTrue(first.startswith('Existing rules\n'))
        shared = self.home / '.agents/PROJECT_HANDOFF.md'
        self.assertEqual(shared.resolve(), self.source.resolve())
        for path in [claude, self.home / '.codex/AGENTS.md']:
            self.assertIn(str(shared), path.read_text())

    def test_dry_run_does_not_create_home(self):
        installer.install(self.home, self.repo, dry_run=True)
        self.assertFalse(self.home.exists())

    def test_divergent_content_stops_before_provider_changes(self):
        shared = self.home / '.agents/PROJECT_HANDOFF.md'
        shared.parent.mkdir(parents=True)
        shared.write_text('Local custom rules\n')
        with self.assertRaises(ValueError):
            installer.install(self.home, self.repo)
        self.assertEqual(shared.read_text(), 'Local custom rules\n')
        self.assertFalse((self.home / '.codex').exists())

    def test_identical_local_file_becomes_link(self):
        shared = self.home / '.agents/PROJECT_HANDOFF.md'
        shared.parent.mkdir(parents=True)
        shared.write_bytes(self.source.read_bytes())
        installer.install(self.home, self.repo)
        self.assertTrue(shared.is_symlink())
        self.assertEqual(shared.read_bytes(), self.source.read_bytes())

    def test_conflicting_anchor_stops_without_provider_changes(self):
        self.home.mkdir()
        (self.home / '.ai-tools').symlink_to(self.root / 'different-repo')
        with self.assertRaises(ValueError):
            installer.install(self.home, self.repo)
        self.assertFalse((self.home / '.codex').exists())


if __name__ == '__main__':
    unittest.main()
