import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_public import check  # noqa: E402


class ValidatePublicTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "index.html").write_text("<h1>iBME Lab</h1>", encoding="utf-8")
        (self.root / "style.css").write_text("body{}", encoding="utf-8")
        (self.root / "public-records.json").write_text("[]\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_site_passes(self):
        self.assertEqual(check(self.root), [])

    def test_stray_file_fails(self):
        (self.root / "notes.md").write_text("internal", encoding="utf-8")
        self.assertTrue(any("allowlist" in e for e in check(self.root)))

    def test_record_with_extra_field_fails(self):
        (self.root / "public-records.json").write_text(
            json.dumps([{"id": "a-1", "title": "T", "summary": "S", "evidence": "x"}]),
            encoding="utf-8")
        self.assertTrue(any("fields" in e for e in check(self.root)))

    def test_email_in_site_fails(self):
        (self.root / "index.html").write_text("contact someone@example.org", encoding="utf-8")
        self.assertTrue(any("email" in e for e in check(self.root)))

    def test_hash_mismatch_fails(self):
        hashes = {n: hashlib.sha256((self.root / n).read_bytes()).hexdigest()
                  for n in ("index.html", "style.css", "public-records.json")}
        (self.root / "release-hashes.json").write_text(json.dumps(hashes), encoding="utf-8")
        self.assertEqual(check(self.root), [])
        (self.root / "index.html").write_text("<h1>changed</h1>", encoding="utf-8")
        self.assertTrue(any("sha256" in e for e in check(self.root)))


if __name__ == "__main__":
    unittest.main()
