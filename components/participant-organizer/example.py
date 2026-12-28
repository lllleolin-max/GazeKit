from pathlib import Path
from tempfile import TemporaryDirectory

from gazekit.participant_organizer import plan

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    pair = plan(
        [("r", "Participant 007", root / "raw")], [("r", root / "mapper")], root
    )[0]
    assert pair.participant_number == "007"
    assert not pair.destination.exists()
    print(pair.destination.name)
