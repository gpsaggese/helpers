- This document contains the rules to summarize a set of changes as a commit
  message, following Conventional Commits 1.0.0
  (https://www.conventionalcommits.org/en/v1.0.0/#summary)

# Conventional Commits

## Use the Message Format

- Write the summary as one commit message
  ```
  <type>[(<scope>)][!]: <description>

  [body]

  [footer(s)]
  ```
- Separate the header, the body, and the footers with one blank line
- Write the header as `<type>`, an optional `(<scope>)`, an optional `!`, a colon,
  and a space, then `<description>`
- Do not make the message a PR title: PR titles follow
  `.claude/skills/github_pr.rules.md` `## Name PRs After the Issue`
  - Use the message for `git commit -F`, or as the squash-merge message of the PR

## Choose the Type

- Use one type, a lowercase noun
  - `feat`: add a new feature to the code (SemVer MINOR)
  - `fix`: fix a bug (SemVer PATCH)
  - `docs`: change only documentation
  - `style`: change formatting only, with no change of behavior (whitespace,
    lint fixes)
  - `refactor`: restructure code without adding a feature or fixing a bug
  - `perf`: improve performance
  - `test`: add or fix tests only
  - `build`: change the build, the dependencies, or the Docker files
  - `ci`: change the CI config or the GitHub workflows
  - `chore`: other changes that do not touch the source or the tests
- Pick the type from what the change does, not from the file extension
  - **Bad**: `docs` for a new `SKILL.md` file, since it adds a command
  - **Good**: `feat` for the same change
- Add `!` or a `BREAKING CHANGE` footer for a breaking change of any type, see
  `## Mark a Breaking Change`

## Choose the Scope

- Write a scope only when all the changes are in one section of the codebase
  - Use a noun: a module, a package, or a top-level dir
  - **Good**: `fix(hdbg): ...`, `docs(skills): ...`
  - **Bad**: `fix(file1.py, file2.py): ...`, `feat(stuff): ...`
- Omit the scope when the changes cross sections

## Write the Description

- Write a short summary of the code changes right after the colon and the space
- Use the imperative mood, in lowercase, without a trailing period
  - **Bad**: `fix: Fixed the crash when the file is empty.`
  - **Good**: `fix: handle an empty input file in hio.from_file`
- Keep the header under 72 chars
- Say what the change does, not how it was made
  - **Bad**: `chore: update files`
  - **Good**: `docs: rename ai_task_queue.md to todo_queue.md in the TODO skills`

## Write the Body

- Add a body only when the description does not say enough
  - Start it one blank line after the header
  - Say why the change was needed, and what it affects
- Write free-form paragraphs or bullets, without markdown headers
- Wrap lines under 85 chars
- Do not list every touched file: the diff already has them

## Mark a Breaking Change

- A change is breaking when code that uses the old interface stops working
  - E.g., a removed or renamed public function, a changed signature, a removed CLI
    flag, a moved file that other repos read, a changed file format
- Mark it in one or both of these ways
  - A `!` right before the colon: `feat(hparser)!: drop the --verbose flag`
  - A footer `BREAKING CHANGE: <what breaks and how to migrate>`
- Write `BREAKING CHANGE` in uppercase: it is the only case-sensitive part
- With `!`, the description must say the breaking change
- Do not guess: when the diff does not show whether the change is breaking, say it
  to the user and leave the mark out

## Add Footers

- Write each footer as `<Token>: <value>` or `<Token> #<value>`
  - Use `-` instead of spaces in the token, e.g., `Reviewed-by`
  - `BREAKING CHANGE` is the exception
- Find the issue number in the `Task<NUM>` token of the branch name, as in
  `.claude/skills/github_pr.rules.md` `## Name Branches After the Issue`
  - Add `Refs: #<NUM>`, or `Closes #<NUM>` when the change finishes the issue
- Do not add a footer that is not in the diff, the branch name, or the PR

## Summarize Mixed Changes

- Conventional Commits describes one change: pick one type for the header
  - Take the type with the highest SemVer impact: `feat`, then `fix`, then the
    others
  - List the other changes as bullets in the body
- If the changes are unrelated (e.g., a feature and an unrelated refactor), still
  write one message, and tell the user to split the branch with
  `/github_pr.split_branch`
- Example
  ```
  feat(skills): add git.summarize_changes

  - Add the skill and the rules for Conventional Commits messages
  - Rename ai_task_queue.md to todo_queue.md in the TODO skills
  - Add the TODO queue how-to guide

  Refs: #1451
  ```
