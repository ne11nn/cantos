# Writing Thresholds, Gates, Checks and Metrics

One line per rule, for anyone who designs or audits a gate, a health check, a rubric, a probe or a metric. Other files may cite the numbers, so add new rules at the end.

**The governing fact:** every gate measures something easy that stands in for the quality, and it fails in the gap between the two.

1. Test a threshold against the bad thing that also passes it, and against the good thing that it wrongly rejects.
2. Do not decide the common case from a hand-kept list of allowed words. Test the structure, and keep a list only for the rare tail.
3. Validate against real data, not only cases that you invented. Write the reject list and the must-never-touch list before the rule exists. Check a repair script on one real instance of each shape that it will change.
4. Be able to list every check the system performs in one place.
5. When asked if something is ready, sort its failure modes into "prevented by structure" and "only discouraged", and report the second list.
6. Prove that an instrument can fail before you trust its green, and name the assertion that went red. Print the number of subjects beside the verdict. If success is an absence, first build the check that asserts presence.
7. Run a check across a range. A defect reported where the result is plainly fine means that the check is broken.
8. Block on a provable fact, and report on a distribution. Make a gate read the constant that already governs the quantity, and make prose point to that constant. An exemption needs a counted alternative in the same edit.
9. When a requirement moves, move its checks in the same edit. A gate that asserts today's limit names the change that would end it.
10. State which question the source answers before you derive a number from it.
11. A metric for a perceived quality must match it in weighting, domain, window, extent and anchor. Check that your change does not move the anchor.
12. A fix that changes what a shared part means affects everything built on the old meaning. Check every consumer.
13. Feedback about a whole set becomes a gate for the set, not a correction to each item.
14. A hardcoded list of a real-world set will drift, so derive it from one source. When a constant changes meaning, rename it, so every reader shows up.
15. On a system with randomness, measure the variation between runs before you call a difference a signal. Check if the spread is in every unit or in one outlier.
16. An instruction that looks ignored has three possible causes: it never arrived, it was ignored, or it was obeyed and something mechanical blocked it. Find the trace that separates them.
17. A probe tests the property you thought of. Only the finished thing tests the defect. Match the probe to the smallest thing that it must see. For identity, compare whole files by hash, never a count or a sample. Say which medium the check read: text, picture or sound.
18. Claims about how git, a hook, a codec or a browser behaves feel like reasoning and escape checking. If one command would settle the claim, run it first.
19. Two independent errors that agree are not proof. Be more suspicious of a number that lands exactly on a value from the conversation.
20. An error metric certifies agreement on what you measured, never identity. When the target exists and the request is "exactly this", extract it instead of approximating it. A measurement that touches the edge of its window reports the window.
21. A surprising red is a measurement, and it outranks a mechanism that you reasoned out. Compute the quantity in two ways before you change the check.
22. An alarm on a networked job measures the network until a retry sits under it. Put the retry where every call passes, not in the alarm.
23. When a field goes live partway, keep "before it existed" and "capture failed" apart. Never turn a missing value into a real label.
24. A floor without a ceiling drives every result to the extreme. Write both in the same edit.
25. A control must be able to go red on the change under test. Measure the window that holds the change.
26. Test a shared instrument on its users' cases, not only on its builder's.
27. Before you call a set of constraints impossible, name the one that binds, and look for another permitted way to satisfy it. When targets interact, check them together.
28. A judge prompt's default verdict is a threshold. Put one item that you know is good through the judge before its verdicts count. Where a deterministic gate exists, the judge ranks and the gate decides.
29. The red run that proves a gate uses copies of every file that the real run writes.
30. Build at least one control from real parts, in the real look and at the real scale.
31. Merge overlapping items before you apply a cap per item.
32. A pass over zero items is not a pass. Give each checker a minimum count from an independent source.
33. A test set made by the system under test certifies the system that made it. A quality number for the user comes from real input.
34. A gate that borrows a threshold from another question needs cases where the two questions disagree.
35. When the reference contradicts itself, score by the dataset's own rules before you call a drop a regression.
36. Test a tool that keeps a copy of its input with a changed input. A repeat run passes while the stale copy wins.

## What a measurement method must match

1. **Resolution.** Sample finer than the feature, and set the threshold larger than one step of the instrument.
2. **The thing judged,** not something that only correlates with it.
3. **The two states it separates.** A condition that both states satisfy always passes.
4. **Regions and thresholds from the data,** never constants carried over from an earlier version.
5. **An outside baseline,** never the run's own middle value.
6. **Its limits.** State what it does not cover, and check that the defect cannot be there.

Also check the layer. The request or page that you measure must exercise the layer that holds the property.

## When the two errors do not cost the same

Most filters have one error that hurts more. Ask which, and let the answer set the default. If a missed item is worse than an extra one, every rule that hides something must prove its case, and anything it does not recognize stays visible. Test the keep list harder than the hide list. Judge the item, not its container.

## Probing a live interface

1. Start the recorder before the event, so that both sides of the change are sampled.
2. Measure the largest single step as a share of the total change, so that a cut and a smooth ramp look different.
3. Run the probe on something you know is bad before its green counts.
4. Select by state (`[data-active]`), never by an ID whose role can move.
5. Remove incidental state, such as a parked cursor, and say what you removed.
6. Assert that the probe found its inputs. Treat an all-zero or all-identical sweep as a broken instrument.
7. When the structure of the page changes, update the probe in the same edit.
