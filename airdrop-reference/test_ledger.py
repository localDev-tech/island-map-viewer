import concurrent.futures
import sqlite3
import tempfile
import unittest
from pathlib import Path
from ledger import Ledger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'demo.sqlite'
        self.ledger = Ledger(self.path)
        self.ledger.create_drop('drop-1', 25)

    def tearDown(self):
        self.temp.cleanup()

    def test_retry_returns_same_receipt_without_double_credit(self):
        first = self.ledger.claim('drop-1', 'alice')
        self.assertEqual(first, self.ledger.claim('drop-1', 'alice'))
        self.assertEqual(self.ledger.balance('alice'), 25)
        self.assertEqual(self.ledger.claim('drop-1', 'bob')['status'], 'already_claimed')

    def test_concurrent_agents_have_one_winner(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(lambda i: self.ledger.claim('drop-1', f'agent-{i}'), range(40)))
        self.assertEqual(sum(r['status'] == 'claimed' for r in results), 1)
        self.assertEqual(sum(self.ledger.balance(f'agent-{i}') for i in range(40)), 25)

    def test_concurrent_retries_are_idempotent(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(lambda _: self.ledger.claim('drop-1', 'alice'), range(40)))
        self.assertTrue(all(r == results[0] for r in results))
        self.assertEqual(self.ledger.balance('alice'), 25)

    def test_restart_preserves_receipt(self):
        receipt = self.ledger.claim('drop-1', 'alice')
        reopened = Ledger(self.path)
        self.assertEqual(reopened.claim('drop-1', 'alice'), receipt)
        self.assertEqual(reopened.balance('alice'), 25)

    def test_missing_and_invalid_drops(self):
        self.assertEqual(self.ledger.claim('missing', 'alice')['status'], 'missing')
        with self.assertRaises(ValueError):
            self.ledger.create_drop('bad', 0)
        with self.assertRaises(sqlite3.IntegrityError):
            self.ledger.create_drop('drop-1', 50)


if __name__ == '__main__':
    unittest.main()
