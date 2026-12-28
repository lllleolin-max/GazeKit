import tempfile
import unittest
from pathlib import Path

from gazekit.participant_organizer import participant_number, plan


class TestPlan(unittest.TestCase):
    def test_pair_by_recording_without_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = [
                ("a", "Participant 009", root / "a"),
                ("b", "Participants-2", root / "b"),
            ]
            mapper = [("b", root / "mb"), ("a", root / "ma")]
            pairs = plan(raw, mapper, root)
            self.assertEqual(pairs[1].participant_number, "009")
            self.assertEqual(pairs[1].mapper, root / "ma")
            self.assertFalse(any(root.iterdir()))
            for invalid in [mapper[:1], mapper + mapper]:
                with self.assertRaises(ValueError):
                    plan(raw, invalid, root)
            pairs[0].destination.mkdir()
            with self.assertRaises(ValueError):
                plan(raw, mapper, root)
        with self.assertRaises(ValueError):
            participant_number("someone")
