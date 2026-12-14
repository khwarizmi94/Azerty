from pathlib import Path
import tempfile
import unittest
import zipfile

import sys
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from azerty.core import InventoryEntry, UnsafeArchiveError, duplicate_groups, extract_zip, inventory, restore


class CoreTests(unittest.TestCase):
  def test_inventory_deduplicates_by_sha_and_keeps_originals(self):
    with tempfile.TemporaryDirectory() as directory:
      source = Path(directory) / "export"
      source.mkdir()
      (source / "old.jpg").write_bytes(b"same")
      (source / "new.jpg").write_bytes(b"same")
      entries = inventory(source)
      self.assertEqual(len(entries), 2)
      self.assertEqual(len(duplicate_groups(entries)), 1)
      self.assertEqual((source / "old.jpg").read_bytes(), b"same")


  def test_restore_is_bit_identical(self):
    with tempfile.TemporaryDirectory() as directory:
      source = Path(directory) / "source"
      source.mkdir()
      (source / "photo.bin").write_bytes(bytes(range(256)))
      target = Path(directory) / "restore"
      restore(source, inventory(source), target)
      self.assertEqual((target / "photo.bin").read_bytes(), (source / "photo.bin").read_bytes())


  def test_missing_source_is_explicit(self):
    with tempfile.TemporaryDirectory() as directory:
      source = Path(directory) / "source"
      source.mkdir()
      entries = [InventoryEntry("missing.jpg", 1, "0" * 64, "2024-01-01T00:00:00+00:00")]
      with self.assertRaises(FileNotFoundError):
        restore(source, entries, Path(directory) / "target")


  def test_zip_path_traversal_is_rejected(self):
    with tempfile.TemporaryDirectory() as directory:
      archive = Path(directory) / "bad.zip"
      with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("../outside.txt", "no")
      with self.assertRaises(UnsafeArchiveError):
        extract_zip(archive, Path(directory) / "unpacked")


  def test_zip_duplicate_paths_are_rejected(self):
    with tempfile.TemporaryDirectory() as directory:
      archive = Path(directory) / "bad.zip"
      with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("a.txt", "one")
        handle.writestr("a.txt", "two")
      with self.assertRaises(UnsafeArchiveError):
        extract_zip(archive, Path(directory) / "unpacked")


if __name__ == "__main__":
  unittest.main()
