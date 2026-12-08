"""The Alembic graph must stay linear so `upgrade head` can boot the API."""

from __future__ import annotations

import unittest
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory


def _script_directory() -> ScriptDirectory:
    root = Path(__file__).resolve().parents[1]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "alembic"))
    return ScriptDirectory.from_config(cfg)


class AlembicRevisionGraphTests(unittest.TestCase):
    def test_upgrade_head_is_a_single_revision_after_storage_metadata(self) -> None:
        script = _script_directory()
        revisions = [rev.revision for rev in script.walk_revisions()]

        self.assertEqual(script.get_current_head(), "022")
        self.assertEqual(len(revisions), len(set(revisions)))
        self.assertEqual(revisions[0], "022")
        self.assertEqual(revisions[1], "021")

        storage = script.get_revision("022")
        embedding = script.get_revision("021")
        self.assertIsNotNone(storage)
        self.assertIsNotNone(embedding)
        assert storage is not None and embedding is not None
        self.assertEqual(storage.down_revision, "021")
        self.assertEqual(embedding.down_revision, "020")
        self.assertIn("storage metadata", (storage.doc or "").lower())
        self.assertIn("embedding", (embedding.doc or "").lower())
        self.assertIn("021_embedding_dimensions_configurable.py", embedding.path)
        self.assertIn("022_document_storage_metadata.py", storage.path)


if __name__ == "__main__":
    unittest.main()
