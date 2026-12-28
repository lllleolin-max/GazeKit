"""Hold valid gaze fixed, then measure threshold dependence of one decision."""

from gazekit.fixation_voting import Votes


def run():
    votes = Votes(["target"])
    for i in range(10):
        votes.add({"face": i < 8, "nonface": i >= 8, "target": i < 6})
    votes.add(None)
    result = []
    for cutoff in (0.5, 0.6, 0.7, 0.9):
        decision = votes.decide(cutoff)
        result.append((cutoff, decision.label, decision.flags["target"]))
    assert result == [
        (0.5, "face", True),
        (0.6, "face", True),
        (0.7, "face", False),
        (0.9, "below_threshold", False),
    ]
    return result


if __name__ == "__main__":
    print(run())
