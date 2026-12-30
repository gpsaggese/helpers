# Review a PR

## Summary

- **Goal**: review a PR in a fixed order, so that the human reviewer reads facts and
  checked output, and not noise
- Use this guide as the reviewer of a PR
  - For the etiquette and the point of view of the author, see
    [`docs/coding/all.code_review.how_to_guide.md`](/docs/coding/all.code_review.how_to_guide.md)
- A human reviews each PR and a human merges it: no skill or AI merges a PR

## Review Flow

- Follow the steps in order:
  1. [Describe the PR](#describe-the-pr)
  2. [Review the diff with AI](#review-the-diff-with-ai)
  3. [Check the docs of the PR](#check-the-docs-of-a-pr)
  4. [Check the notebooks of the PR](#check-the-notebooks-of-a-pr)
  5. Write the review comments, approve, and merge
- Skip the steps that do not apply
  - E.g., a PR with no notebook skips step 4

## Describe the PR

- **Goal**: get the facts that a reviewer needs before reading the diff
- **Commands**:
  ```text
  claude> /github_pr.describe <PR_NUM>
  claude> /github_pr.describe <PR_NUM_1> <PR_NUM_2> <PR_NUM_3>
  ```
- `/github_pr.describe`:
  - Describes each PR in a fixed format
  - Scores the complexity and the quality of each PR
  - Suggests the order in which to review a list of PRs
  - Reads the PR from GitHub, so you do not need a local checkout
  - Writes the description to `github_pr.describe.<PR_NAME>.md` in the current dir
  - Groups the changes into cohesive chunks, each with a description and its files
- To review the chunks one by one, check out the PR branch and run from inside its
  repo
  ```bash
  > ./github_pr.describe.<PR_NAME>.review_chunks.sh
  ```
  - For each chunk, the script opens the diff with `i git_branch_diff --files`

## Review the Diff with AI

- **Goal**: find bugs and simplifications before the human review
- **Commands**:
  ```text
  claude> /code-review [low|medium|high|xhigh|max|ultra] [<target>]
  claude> /security-review
  claude> /simplify
  claude> /coding_qa.review <file>
  claude> /coding.improve_code_for_humans <file>
  ```
- Built-in skills:
  - `/code-review`: reviews the current diff, a PR number, a branch, or a path for
    correctness bugs
    - `--comment` posts the findings as inline PR comments
    - `--fix` applies the fixes
    - `ultra` runs a billed multi-agent review in the cloud
  - `/security-review`: reviews the pending branch changes for security issues
  - `/simplify`: reviews the changed code for reuse, simplification, and efficiency,
    then applies the fixes
    - It does not hunt for bugs: use `/code-review` for that
- Skills of this repo:
  - `/coding_qa.review`: reviews Python files for bugs, suggests fixes, and proposes
    test cases
  - `/coding.improve_code_for_humans`: improves the readability and the
    debuggability of the code
- For the flows with LLMs that run outside Claude Code, see
  [`docs/tools/ai/all.ai_review.how_to_guide.md`](/docs/tools/ai/all.ai_review.how_to_guide.md)

## Check the Docs of a PR

- **Goal**: see how the docs look and check that their links work
- Open the Markdown files that need to be visualized and whose links need to be
  clicked with `open_md.py`
  ```bash
  > open_md.py --branch
  ```
- E.g., open one file
  ```bash
  > open_md.py \
      --input research/Noesis/docs/04-plan.md
  ```
- What the script does:
  - It renders each file to HTML with the diagrams drawn, and opens it in the
    browser
  - `--branch` selects the `.md` files modified with respect to the branch point
    - Check out the PR branch first
    - Use `--input <file>` or `--files "<file1> <file2>"` to choose the files
- Click the links to check that they reach the right file and section
  - By default, a link with a repo-root path (e.g., `[prd](/docs/prd.md)`) opens the
    local file
  - Use `--link_type branch` to open the file on GitHub, on the current branch
- Use `--daemon` to re-render and reload the browser tabs on every save
- The script writes `tmp.*` files in the current dir
  - Delete them when done, since they are untracked
- See `helpers_root/dev_scripts_helpers/documentation/open_md.README.md` for all the
  options

## Check the Notebooks of a PR

### View a Notebook as HTML

- **Goal**: see how a notebook looks, without checking out the branch of the PR
- Render the notebook from the PR branch as HTML
  ```bash
  > git fetch origin <pr_branch>
  > publish_notebook.py \
      -i <path/to/notebook.ipynb> \
      --branch origin/<pr_branch> \
      --action convert
  ```
- E.g.,
  ```bash
  > publish_notebook.py \
      -i research/Optimal_strategy_for_racket_sports/notebooks/racket_shot_probability.ipynb \
      --branch origin/UmdTask788_Racket_sports_Change_color_of_heatmaps \
      --action convert
  ```
- Run it from the repo root, since the notebook path is relative to the repo root
- What the script does:
  - It reads the file with `git show`, converts it to HTML in the current dir, and
    opens it in the browser
  - `uv` installs the dependencies (`nbconvert`, etc.) on the fly, so nothing is
    needed in the host environment
- The HTML is a static view of the saved outputs and does not run the cells
- Delete the generated `*.html` file when done, since it is untracked

### Run a Notebook in Jupyter Lab

- **Goal**: run the cells of a notebook of a PR
- Open the notebook in a live Jupyter Lab with `open_notebook_from_branch.py`
  ```bash
  > open_notebook_from_branch.py \
      -i <path/to/notebook.ipynb> \
      --branch <pr_branch>
  ```
- E.g.,
  ```bash
  > open_notebook_from_branch.py \
      -i research/Optimal_strategy_for_racket_sports/notebooks/racket_shot_probability.ipynb \
      --branch UmdTask788_Racket_sports_Change_color_of_heatmaps
  ```
- What the script does:
  - It creates (or reuses and fast-forwards) a git worktree of the branch next to the
    repo
  - It builds the project Docker image, starts Jupyter Lab with `docker_jupyter.sh`,
    and opens the notebook in the browser
  - Your current client is not touched
- Add `--dry_run` to see the commands first and `--no_build` to skip the Docker build
- Stop Jupyter Lab with Ctrl+C and remove the worktree with
  `git worktree remove <worktree_dir>`

## Write the Review Comments

- Quote the tag of the rule in a comment about the architecture
  - E.g., "Split this function: `ARCH1.1`"
  - The tags are in `.claude/skills/architecture.rules.md`
