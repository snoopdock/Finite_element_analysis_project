"""P7.1c.6: paired ownership at the real cross-store integration boundary.

This suite deliberately uses the M7.5.21 real ledger fixture and M7.5.25
failure-injection cases. It does not substitute a fake cross-store backend.
"""
from __future__ import annotations

import unittest

from test_m7525_cross_store_consistency import (
    CrossStoreConsistencyFailureInjectionTests,
)


class P71C6CrossStorePairedOwnershipTests(
    CrossStoreConsistencyFailureInjectionTests
):
    """Retain the three original integration cases and check store ownership."""

    def test_invalidation_is_owned_by_reconciliation_store_not_check_store(self):
        self._invalidate()
        reconciliation_events = self.fixture.reconciliation_store.invalidation_history(
            self.fixture.record_id
        )
        self.assertEqual(len(reconciliation_events), 1)
        self.assertEqual(len(self.fixture.check_store.history()), 0)

    def test_successful_consume_keeps_invalidation_history_empty(self):
        result = self.fixture.consume()
        self.assertTrue(result["semantic_replay_performed"])
        self.assertEqual(
            self.fixture.reconciliation_store.invalidation_history(
                self.fixture.record_id
            ), []
        )
        self.assertEqual(len(self.fixture.check_store.history()), 1)


if __name__ == "__main__":
    unittest.main()
