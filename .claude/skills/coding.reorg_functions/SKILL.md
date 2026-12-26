---
description: Reorganize the Python functions in a file
model: haiku
argument-hint: "<FILE>"
---

# Reorganize Python Functions Within a File

- Reorganize the Python functions in the user-provided file per the general
  rules in `coding.rules.md`

  - Follow `## Organize Functions Into Logical Layers` in
    `.claude/skills/coding.rules.md`
  - Follow `## Order Layers by Abstraction Level` in
    `.claude/skills/coding.rules.md`
  - Follow `## Order Functions Within Each Layer` in
    `.claude/skills/coding.rules.md`
  - Follow `## Keep Related Functions Together` in
    `.claude/skills/coding.rules.md`
  - Follow `## Mark Private Functions` in `.claude/skills/coding.rules.md`


## Additional Guidance

- Avoid circular ordering where possible
- Preserve existing comments and docstrings
- Keep public entry points easy to locate near the end of the file
- Prefer cohesion and readability over strict categorization

# Constraints

- Follow `.claude/skills/coding.rules.md` `## Reorganize Code Without Changing
  Behavior`

# Verification
- [ ] Confirm every function from the original file is still present
- [ ] Run the file's unit tests to confirm behavior is unchanged
