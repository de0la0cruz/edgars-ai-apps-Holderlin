from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import tempfile
import unittest
from eventlog import anchor, append, projection, read, verify_anchor


class EventLog(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "journal" / "updates.jsonl"

    def test_prefix_and_dedup(self):
        self.assertEqual(read(self.path), [])
        append(self.path, 1, "active")
        first = anchor(read(self.path))
        self.assertEqual(set(first), {"schema", "height", "head_sha256"})
        self.assertFalse(append(self.path, 1, "active")["added"])
        append(self.path, 1, "verified")
        rows = read(self.path)
        self.assertEqual(len(rows), 2)
        self.assertTrue(verify_anchor(rows, first))
        self.assertFalse(verify_anchor(rows, {**first, "head_sha256": "0" * 64}))
        with self.assertRaises(ValueError):
            verify_anchor(rows, {**first, "height": 4})
        self.assertEqual(projection(rows)["lanes"][0]["state"], "verified")
        self.assertFalse(projection(rows)["live"])

    def test_tampering_and_partial_stop(self):
        append(self.path, 2, "review")
        original = self.path.read_bytes()
        self.path.write_bytes(original.replace(b'"review"', b'"active"'))
        with self.assertRaisesRegex(ValueError, "validation at line 1"):
            append(self.path, 3, "blocked")
        self.path.write_bytes(original[:-1])
        with self.assertRaisesRegex(ValueError, "partial"):
            read(self.path)

    def test_refuses_shared_permissions_symlink_and_freeform(self):
        with self.assertRaises(ValueError):
            append(self.path, 2, "raw transcript")
        append(self.path, 2, "review")
        os.chmod(self.path, 0o644)
        with self.assertRaises(PermissionError):
            read(self.path)
        os.chmod(self.path, 0o600)
        with self.assertRaises(ValueError):
            verify_anchor(read(self.path), {**anchor(read(self.path)), "payload": "not allowed"})
        link = self.path.with_name("link")
        link.symlink_to(self.path)
        with self.assertRaises(OSError):
            append(link, 3, "active")
        self.assertNotIn("raw transcript", self.path.read_text())

    def test_concurrent_writers_serialize(self):
        with ThreadPoolExecutor(max_workers=7) as pool:
            rows = list(pool.map(lambda lane: append(self.path, lane, "prepared"), range(1, 8)))
        self.assertEqual(len({r["seq"] for r in rows}), 7)
        self.assertEqual(len(read(self.path)), 7)


if __name__ == "__main__":
    unittest.main()
