# Ask the researcher and try to disprove the answer

Every development task gets two adversarial passes. Keep detailed working records local. Never paste private protocols, recordings or identifying text into external services. Use an independent reviewer only where authorized. Otherwise describe the exercise as a structured self-review. The researcher should see short questions and a worked example, not an internal checklist.

## Clarify the requirement in conversation

Extract what the researcher already specified. In your own words trace **intent → observable data → computation → one output row → permissible interpretation**. Locate the first broken link. Which two competent analysts could deliver different answers to the same request? Ask the researcher where the difference matters. Do not let a software preset settle a scientific choice.

- A question such as “Which group looks more?” might refer to first look, visits, fixation count, dwell time or share of observable time. Ask what decision the result should inform, what exactly to compare, and which measure matters. Name the unit of comparison and its denominator.
- Ask about the data only where it constrains the measure. Distinguish gaze samples from already detected events, observed frames from state changes, a moving object from a screen location, and participants from targets. Check clocks, trial boundaries, missingness, multiple people, overlap and weighting where relevant.
- Resolve consequential conflicts among the request, prior protocol, actual fields and existing software. Ask which rule is primary. If a change follows inspection of outcomes, preserve the original result and mark the change exploratory. Never invent an approval or preregistration. A request for a favorable answer cannot determine the rule.
- Clarify the intended platform, task flow and export if they affect the deliverable. Choose routine engineering details yourself. Treat privacy or rights constraints as real constraints. Do not request raw video or identifiers merely to clarify an idea.

**How to ask.** Start with one sentence stating what you understand. Ask the most consequential one to three related questions in plain language. Offer meaningful options, their effect, and an “unsure, show me a demo” route. Do not issue a long checklist or ask the researcher to pick packages. Wait for the reply before finalizing affected rules. A partial answer resolves only the items it actually covers. Briefly replay the chosen example, then ask the next necessary question or proceed. If the user corrects you, update the rule, regenerate predictions and rerun related checks.

### English

> I understand you want to compare attention to two words in each trial. Two choices will change the result.
>
> 1. When the words swap places, should I keep tracking each word or compare the left and right positions? The same gaze point will end up in different columns.
> 2. Of four valid samples, two land on the left word, one on the right and one outside. Should the left share be 50% of all valid samples, or about 67% of samples on either word? If you're unsure, I can show both on practice data.

### 简体中文

> 我理解你想按每轮比较两个词获得的注意。先确认两件会改变结果的事。
>
> 1. 词换位置以后，你想跟着「这个词」统计，还是始终比较「左边和右边」？换到右边以后，这两种算法会把同一个点记到不同的列。
> 2. 一轮有 4 个有效点，左词 2 个、右词 1 个、词外 1 个。你希望左词显示 50%（全部有效点）还是约 67%（只算落在词上的点）？如果还不确定，我可以先给两列试算。

Use only the version appropriate to the conversation. Respond in Chinese to a Chinese-speaking researcher even if they want an English report. Use different questions when the researcher already specified these rules. “Looks good” about a layout does not reconcile an unresolved scientific conflict. Do not force extra turns when the protocol already answers everything.

Keep a brief local decision record with the chosen rule, its source, open questions and consequences. Separate explicit protocol or user instructions, actual answers, provisional assumptions and conflicts. If the user requests no questions, do not ask. Show a provisional synthetic result with the alternatives and unresolved choices clearly labelled. Keep the formal path for that measure pending.

## Pass A · Challenge the design before implementation

Adopt a skeptical researcher's perspective. State the strongest plausible competing interpretation or confound, the observable evidence that distinguishes it and what cannot be learned from the available data. A different algorithm is only one possible rival. For example, unequal tracking loss or unequal target visibility could explain a group difference even when the program counts perfectly. Identify the effect on the claim and an appropriate diagnostic. If no diagnostic is possible, narrow the claim.

Write the expected answer for a tiny invented case **before** running code. Write the plausible wrong answer as well. The two predictions must differ or the fixture does not test that risk. Include a boundary, missing-data or failure case separate from the typical example. Use hand calculations, an independent reference implementation, or an externally established fixture. Do not use the implementation being tested to set its own expected values.

| Vulnerable choice | Deliberate counterexample | What to verify |
|---|---|---|
| Denominator | 2 hits, 2 other valid samples, 1 missing | 2/4 vs 2/5 changes the decision at 50% |
| Stimulus clock | A changes to B at 100 ms, samples at 99, 100 and at trial end | Under a change log with half-open intervals, choose A, B and excluded. Nearest-frame code could choose B too early |
| Visual tracking | One face disappears, or two people swap positions | Unobservable is not a negative look. A track index does not establish identity |
| Overlap | Two nested regions hit by one 120 ms fixation | Each independent region can receive 120 ms. The parent receives 120 ms once |
| Time weighting | Two hits in four points, with long and short gaps | Equal counts do not imply equal dwell. Require an integration rule, interval end and gap policy |
| Missingness | Trials with zero hits, all invalid, or no input rows | Preserve different states and reasons. A zero denominator yields an undefined share |
| Group comparison | One participant has 1/1 hit, another 0/9 | A participant mean of 50% and pooled share of 10% target different quantities |
| Output or UI change | IDs 007 and 7, duplicated event IDs across trials, or input with no permission | Preserve keys, empty states and access restrictions through the actual export |

Pick cases that discriminate the researcher's rules. For a presentation-only change challenge an invariant such as preserved values or identifiers. Avoid unrelated tests.

## Pass B · Attack the implemented behavior

1. From the agreed rule alone, independently derive expected results and a rival prediction. Run the new program using the synthetic fixture. Read the table that the researcher will actually receive. Compare rows, units, blanks, round-off and aggregates, not only internal functions.
2. Try to falsify at least one critical claim. Use a known-bad alternative on a disposable copy or show that a separately calculated rival produces a different answer rejected by the test. Do not damage the user's project. Include appropriate invariants such as relabeling IDs, duplicating one participant's samples or changing the time origin.
3. Document the risk, predicted values, observed values, command and verdict. For a mismatch preserve evidence, diagnose and correct the implementation or ask the researcher if the definition is uncertain. Rerun the failed case and the baseline. Never retrofit expected values to pass. Keep a dated distinction between a legitimate protocol change and a software fix.
4. Reconsider the scientific claim even if all examples match. Report confounding, untested hardware, data limitations and the minimum additional evidence needed. Only claim the verified scope. Do not call a self-review independent peer review.

## Optional automation for numerical checks

Use [review.py](../scripts/review.py) to compare planned predictions with independently obtained observations. The agent builds the files. Never ask the researcher to write JSON. For a different environment retain an equivalent audit trail. This helper cannot prove how a value was collected or that the user's answers are authentic.

1. Adapt [the synthetic example plan](example-plan.json) to the actual request. Set `scope` to `prototype` or `study`. Give each decision an ID, a rule, a state and a basis. States are `explicit`, `confirmed`, `open`, `conflict` or `provisional`. For any unsettled decision include its concrete question. Do not use the example's values as defaults.
2. Run `python "<skill>/scripts/review.py" prepare plan.json --out review-01`. Keep the returned plan digest with the test inputs. Each case includes `id`, `risk`, `fixture`, `expected`, and `rival`. Values can be numbers, labels, booleans, null or structured JSON. Set a justified numeric `tolerance` before the run when needed. State units in the fixture.
3. Run the program, then build a separate observations JSON from the actual outputs. It must contain `plan_sha256` from the prepared plan, `run` describing how values were obtained and `actual` mapping case IDs to observed values. Missing keys are failures, even when a null is expected. Never copy expected values into observations. Keep both files local.
4. Run `python "<skill>/scripts/review.py" verify review-01/locked.json observed.json --out findings-01`. Inspect review.json and review.md. [Report language](research-methods.md#report-language) defaults to English. Use `--lang zh` for Chinese or `--lang both` for paired copies. Exit 0 means only that the specified cases matched. Exit 1 indicates a mismatch, missing observation or unresolved decision. Exit 2 indicates invalid input. Matching prototype results remain prototype-only. Revisit any unresolved decision with the researcher. Use a fresh directory for each revision.
