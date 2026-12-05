- This file contains the rules to execute a plan, shared by the skills of all topics
  - A plan is a file or a GitHub issue that lists the tasks to execute, e.g., a task
    list, a spec, or an outline
- To add these behaviors to a skill, see `.claude/skills/skill.rules.md`

# Plan Execution

## Keep the Plan Updated

- Apply to every skill that accepts a plan, and to a plan that a skill writes and
  then executes
- Do not apply with `--only_plan`, which leaves the input plan unchanged
- Keep the existing checkboxes and notes when you edit or extend a plan
- A new run reads the status and the notes, and does only what is not done
- For a plan in a GitHub issue, read the current body, then update it with
  `gh issue edit <NUM> --body-file <FILE>`

### Mark the Status

- Mark each item of the plan with a checkbox
  - `[ ]`: not started
  - `[.]`: in progress, or done only in part
  - `[x]`: done and verified
- Add the missing checkboxes: `- [ ]` for a list item, `## [ ] <Title>` for a header
- Set `[.]` before you start an item, and `[x]` right after you verify it
  - Update the plan at each change, not at the end of the run
- Leave a skipped item `[ ]`
- A skill can add other markers, e.g., `[F]` for a failed item

### Add Notes Under the Task

- Add the notes as nested bullets under the item that they refer to, not in a summary
  at the end of the plan
- Write short bullets, with one fact each, about
  - What was done
  - The non-obvious decisions, and why
  - The deviations from the plan
  - What was not done, and why
- Omit what the plan already says
- Do not rewrite the text of the plan
- **Bad** (summary far from the tasks, with no decision)
  ```markdown
  - [x] Add the retry to the upload
  - [x] Test the upload

  Result: all the tasks were done
  ```
- **Good** (notes under each task)
  ```markdown
  - [x] Add the retry to the upload
    - Added `_upload_with_retry()` in `hs3.py`
    - Retry only on timeouts, since an auth error does not heal
  - [.] Test the upload
    - Unit tests pass
    - Not done: end-to-end test, since it needs AWS access
  ```

## Skip Confirmations with `--no_confirm`

- Use this mode only if the user passes the flag
- Do not wait for the user to confirm each action: the flag is the approval of the
  input as written
- With also `--only_plan`, follow only `--only_plan`
- Run all the other steps, e.g., checks, previews, tests, and the report
- When an action needs a decision of the user (e.g., it is unclear, or it conflicts
  with the current state), do not guess
  - Skip the action and the actions that depend on it
  - Record the reason in the plan, if there is one, and in the final report
  - Continue with the other actions
- A failed step still stops the run
- The flag removes the questions, not the constraints of the skill
  - E.g., it does not allow a merge, force-push, or delete that the skill forbids
