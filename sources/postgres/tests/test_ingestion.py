"""Offline tests for the Docker loader. No generator reference files required."""

import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import database as db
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


class TestPostgres(unittest.TestCase):
    def test_routing(self):
        groups = [db.tables(database) for database in db.DBS]
        self.assertEqual(list(map(len, groups)), [14, 6, 14])
        self.assertCountEqual(sum(groups, []), raw.COUNTS.keys())
        self.assertEqual(db.name("network_metrics"), "monitoring.network_metrics")
        self.assertEqual(db.name("inv_sites"), "inventory.sites")
        self.assertEqual(db.name("crm_customers"), "crm.customers")
        self.assertEqual(db.name("cdr_call_records"), "cdr.call_records")

    def test_source_contract(self):
        self.assertEqual(sum(raw.COUNTS.values()), 3_000_000)
        for database in db.DBS:
            statements = list(db.ddl(database))
            self.assertEqual(
                sum("PRIMARY KEY" in s for s in statements), len(db.tables(database))
            )
            self.assertFalse(any("FOREIGN KEY" in s for s in statements))
