"""Offline tests for the Docker loader. No generator reference files required."""

import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import database as db
import ingest
import raw


class TestDelivery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.table = "inv_areas"
        self.path = self.root / "inv_areas.csv"
        self.header = b"area_id,area_name,city,region,area_type,governorate\n"
        self.row = b'1,"A, B",,"",Urban,Cairo\n'
        self.path.write_bytes(self.header + self.row)
        counts = patch.dict(raw.COUNTS, {self.table: 1}, clear=True)
        counts.start()
        self.addCleanup(counts.stop)

    def read(self):
        digest = raw.snapshot(self.root)[self.table]
        return list(raw.batches(self.table, digest, self.root))[0]

    def test_quoted_comma_null_and_empty_string(self):
        batch = self.read()
        self.assertEqual(batch.column(1)[0].as_py(), "A, B")
        self.assertIsNone(batch.column(2)[0].as_py())
        self.assertEqual(batch.column(3)[0].as_py(), "")

    def test_missing_extra_and_changed_files(self):
        before = raw.snapshot(self.root)
        self.path.write_bytes(self.header + self.row.replace(b"A, B", b"C, D"))
        after = raw.snapshot(self.root)
        self.assertNotEqual(raw.fingerprint(before), raw.fingerprint(after))
        with self.assertRaisesRegex(ValueError, "changed"):
            list(raw.batches(self.table, before[self.table], self.root))
        self.path.rename(self.root / "extra.csv")
        with self.assertRaisesRegex(
            ValueError, "Missing.*inv_areas.*Unexpected.*extra"
        ):
            raw.snapshot(self.root)

    def test_reject_structural_corruption(self):
        for data in (
            self.header.replace(b"city", b"wrong") + self.row,
            self.header,
            self.header + self.row.replace(b"1,", b"x,"),
            self.header + self.row + self.row,
            self.header + b"1,missing,fields\n",
            self.header + self.row + self.row.replace(b"1,", b"2,"),
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.path.write_bytes(data)
                self.read()

    def test_reject_oversize_strings_before_refresh(self):
        self.path.write_bytes(self.header + self.row.replace(b"A, B", b"a" * 256))
        with self.assertRaisesRegex(ValueError, "too long"):
            raw.preflight(raw.snapshot(self.root), self.root)


class TestSafety(unittest.TestCase):
    @patch.object(db.shutil, "disk_usage")
    def test_low_space_stops_before_backup(self, usage):
        usage.return_value.free = 100
        cursor = Mock()
        cursor.execute.return_value.fetchval.return_value = 200
        with self.assertRaisesRegex(ValueError, "Insufficient space"):
            db.backup(cursor)
        self.assertEqual(cursor.execute.call_count, 1)

    def test_file_copy_preserves_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input"
            target = Path(directory) / "output"
            source.write_bytes(b"test backup")
            db.copy_verified(source, target)
            self.assertEqual(source.read_bytes(), target.read_bytes())
            with self.assertRaises(FileExistsError):
                db.copy_verified(source, target)

    def test_contract_matches_ddl(self):
        self.assertEqual(len(raw.COUNTS), 34)
        self.assertEqual(sum(raw.COUNTS.values()), 3_000_000)
        sql = (db.ROOT / "sql/03_create_tables.sql").read_text()
        for table in raw.COUNTS:
            self.assertIn("CREATE TABLE " + db.source_name(table) + " (", sql)

    def test_reject_parallel_load(self):
        cursor = Mock()
        cursor.fetchval.return_value = -1
        with self.assertRaisesRegex(ValueError, "already running"):
            db.acquire(cursor)

    def test_no_overwrite_or_arbitrary_restore_path(self):
        cursor = Mock()
        with self.assertRaises(ValueError):
            db.restore(cursor, "../unsafe.bak", False)
        cursor.execute.assert_not_called()
        cursor.execute.return_value.fetchval.return_value = 7
        with self.assertRaisesRegex(ValueError, "Refusing"):
            db.restore(cursor, "ImpactGraph_Source_20250101T000000Z_00000000.bak", True)

    @patch.object(db, "ensure_login")
    @patch.object(db, "ddl")
    @patch.object(db, "marker", return_value=None)
    @patch.object(ingest, "snapshot", return_value={"test": "digest"})
    def test_refuse_unmanaged_source(self, *_):
        cursor = Mock()
        cursor.execute.return_value.fetchval.return_value = 1
        with self.assertRaisesRegex(ValueError, "Unmanaged"):
            ingest.load(cursor)

    def test_interruption_rolls_back(self):
        cursor = Mock()
        with self.assertRaises(KeyboardInterrupt), db.transaction(cursor):
            raise KeyboardInterrupt
        self.assertIn("ROLLBACK", cursor.execute.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
