# Workflow: Loop-Based Prompting (writer and critic, across models)

**Owner:** Cantos
**Accessible by:** All assistants
**References:** critic = `.assistants/cantos/sub-agents/rubric-critic.md`. Second model = `tools/cantos/council_model.sh`
**Objective:** Bring an artifact to a high standard with a fresh critic, then confirm it with a critic on a different model. The user is not needed until the end.

## When to use it

Use it when the user asks for a critic loop, or when a workflow names it. For other work, write the artifact and check it once against the criteria.

## Inputs

- **Task:** what to produce, in one paragraph.
- **Criteria:** the rubric, as text or a file path. The sharper the criteria, the better the loop.
- **Target:** where to write the artifact.
- **Maximum rounds:** default 2.
- **Second-model rounds:** default 1. Set it to 0 to skip that stage.

## Roles

- **Writer:** this session. It writes and revises. Fix a real issue. If a critique is wrong, say why with evidence and leave the text.
- **Critic:** a fresh `rubric-critic`, because a fresh reader finds what the writer cannot. It only evaluates. If your harness has no sub-agents, start a second session for it with the harness's one-prompt command (`references/harnesses.md`).

## Steps

### 0. Setup

Choose a short run ID. Create `.tmp/loop-prompting/<run-id>/` and write the task and the criteria to `brief.md` in it.

### 1. Writer and critic

For round N, up to the maximum:

1. Write the artifact, or revise it from `critic-claude-<N-1>.md`. Keep a copy as `artifact-<N>`.
2. Start `rubric-critic` with the artifact path, the criteria, the task, N, an evaluator label (the name of the model family, for example `claude`), the output folder and the previous critique.
3. Read the first line of its file:
   - `STATUS: PASS`: go to stage 2.
   - `STATUS: FAIL`: revise and continue.
   - `STATUS: ERROR`: stop and tell the user.
4. If the last round does not pass, give the user the best version with its open issues. Do not claim success.

### 2. A critic on another model

1. Write `second-prompt.md` in the run folder: the grading steps and the exact output format from `rubric-critic.md`, the criteria, the task, and the full artifact. Use the same rubric.
2. Run `bash tools/cantos/council_model.sh codex .tmp/loop-prompting/<run-id>/second-prompt.md 180`. If this session already runs in Codex, use another model, such as `claude -p` or the script's `deepseek` option.
3. Read the result:
   - The command fails, or prints `__COUNCIL_MODEL_UNAVAILABLE__`: finish on the first critic's verdict, and say "second model skipped, unavailable". Never report that both passed.
   - `STATUS: PASS`: done.
   - `STATUS: FAIL`: revise and run it again, up to the limit. Then give the user the objections that remain.

### 3. Output

Write `summary.md` with the number of rounds, what each critic found, the final verdicts and the path of the artifact. Give the user the artifact and the summary.

## When it goes wrong

- **The critic fails on interpretation, not substance.** The criteria are vague. Stop and ask the user to sharpen them, because a loop cannot reach an undefined standard.
- **One model passes, the other fails, and the fix breaks the first.** The criteria probably hold a real conflict. Show the user both critiques.

## Fit it to a domain

You adapt the loop by what you pass in. If part of the rubric can be checked by code (length, format, a test suite), run those checks before each critic, so that the critic spends its judgment on the rest.
