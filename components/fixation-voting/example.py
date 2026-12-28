from gazekit.fixation_voting import Votes, summarize

v = Votes(["eye"])
v.add(dict(face=True, nonface=False, eye=True))
v.add(None)
v.add(dict(face=False, nonface=True, eye=False))
assert v.decide().flags["eye"]
assert v.decide(0.6).label == "below_threshold"
print(summarize([(120_000_000, v.decide())])[0])
