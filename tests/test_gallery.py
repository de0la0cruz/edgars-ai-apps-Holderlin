import json
from pathlib import Path
import tempfile
import unittest
from gallery import fingerprint, read_gallery, stage


class Gallery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "private.mp4"
        self.source.write_bytes(b"fixture-not-a-real-video")
        self.asset = {"id": "asset", **fingerprint(self.source)}
        (self.root / "gallery-local.json").write_text(json.dumps({"asset": str(self.source)}))

    def test_exact_copy_does_not_claim_photos_import(self):
        dest = self.root / "transfer"
        receipt = stage(self.root, {"id": "test"}, self.asset, dest)
        self.assertEqual(receipt["status"], "staged_verified_not_imported")
        self.assertEqual(fingerprint(dest / self.source.name), fingerprint(self.source))
        with self.assertRaises(FileExistsError):
            stage(self.root, {"id": "test"}, self.asset, dest)

    def test_checksum_mismatch_blocks_export(self):
        self.source.write_bytes(b"different")
        with self.assertRaises(ValueError):
            stage(self.root, {"id": "test"}, self.asset, self.root / "transfer")
        self.assertFalse((self.root / "transfer").exists())

    def test_photos_receipt_required(self):
        row = {"id": "test", "production": "review", "apple_photos": "imported_verified", "assets": []}
        (self.root / "gallery.json").write_text(json.dumps({"videos": [row]}))
        with self.assertRaises(ValueError):
            read_gallery(self.root)
