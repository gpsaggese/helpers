---
description: Create or schedule mail drafts for the emails of an email file
model: sonnet
argument-hint: "<FILE> [draft|schedule] [<EMAILS>...]"
---

# Goal

- Read a file of emails that follows `.claude/skills/email.rules.md`
- Create one draft in Superhuman Mail for each email
- Do what the user wants with the drafts, in one of two modes:
  - `draft`: create or update the drafts only
  - `schedule`:
    - Create the drafts
    - Schedule each draft for the time in its `Status` line
- Keep every email in the right block of the file:
  - `# TO SEND`: there is no draft yet
  - `# DRAFTED`: the draft exists, but the send is not scheduled
  - `# SENT`: the send is scheduled, or the email is delivered
- Never send an email now

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Input

- The user gives:
  - The path of the source file
    - E.g., `emails/<CAMPAIGN>_followup.md`
  - The mode:
    - `draft`
    - `schedule`
  - Optionally, which emails to process
    - E.g., "email 20"
    - E.g., "the emails to `<ORGANIZATION>`"
- Read `.claude/skills/email.rules.md` first
  - It defines the format of the source file
- Read the style file of `my_info.md` `## Email Style`
  - It defines:
    - The send times
    - The time zones

## Choose the mode

- Use `draft` when the user asks to do one of these with drafts:
  - Create
  - Prepare
  - Save
- Use `schedule` when the user asks to do one of these:
  - Schedule
  - Send at the desired time
  - Create and schedule
- If the request does not say which mode, ask the user
  - Do not guess
  - **Question**: "Do you want only the drafts, or the drafts and the scheduled
    send?"
  - Wait for the answer before any call to Superhuman
- If the user asks to schedule emails that already have a draft, use `schedule`
  - Step 5 finds the draft and updates it

## Choose the emails

- Process only the emails in these blocks:
  - `draft` mode:
    - `# TO SEND`
  - `schedule` mode:
    - `# TO SEND`
    - `# DRAFTED`
- Never process an email in `# SENT`
  - If the user names one, say that it is already scheduled or sent
- If the user names some emails, process only those
- Otherwise process all the emails in the blocks above
- If the request about which emails is not clear, ask the user

# Tools

- Use only the Superhuman Mail MCP tools:
  - `list_accounts`
  - `list_drafts`
  - `create_or_update_draft`
  - `get_draft`
  - `send_draft` (only in `schedule` mode)
- Call `list_accounts` once at the start
- Set `acting_email` to the `From` address of the email in every call
- Do not use Gmail tools

# Safety rules

- In `draft` mode never call `send_draft`
- In `schedule` mode never call `send_draft` without `send_at`
  - Without `send_at` the email is sent after one minute
- Never use:
  - `smart_send`
  - `undo_timeout`
- Never call `send_draft` with a `send_at` in the past
- Never use `instructions` in `create_or_update_draft`
  - The AI writer would change the text
  - Use `body` only
- Do not change the text of an email
- In `draft` mode change the source file only to move the emails:
  - From `# TO SEND`
  - To `# DRAFTED`
- Do not commit anything to Git

# Workflow

## Step 1: Parse the source file

- Find the blocks:
  - `# TO SEND`
  - `# DRAFTED`
  - `# SENT`
- If the file has no blocks:
  - Create the three blocks in this order
  - Put all the emails under `# TO SEND`
  - Tell the user
- If a block is missing, create it in the right order
- Split each block at the headings `## <N>. <NAME> (<ROLE>, <AFFILIATION>)`
- For each section read:
  - The block that contains it
  - The fields:
    - `From`
    - `To`
    - `Cc`
    - `Subject`
    - `Status`
    - `Draft ID`
    - `Note`
  - **Body**: the text between `### Body` and the line `======...`
  - **Signature**: the text between the line `======...` and the next `---` or the
    next `#` heading

## Step 2: Check each email

- Mark the email as ready only if all the checks pass for the mode
- Otherwise:
  - Skip it
  - Leave it in its block
  - Give the reason in the report
- Checks for both modes:
  - `Status` is not `Done`
    - Skip an email that is already delivered
  - The section has no `TODO` marker
  - The `From` address is one of the accounts in `list_accounts`
- Extra checks for `schedule` mode:
  - `To` has at least one email address
    - Skip if it is empty or says `(empty: no email address found)`
  - `Status` is `Scheduled for <YYYY-MM-DD> <HH:MM> <TZ>`
  - The style file allows `<HH:MM>` and `<TZ>`
    - Skip any other value
  - The send time is in the future
  - The `Note` line has no "Verify it before sending"
    - Otherwise skip it and ask the user to check the address
- Notes for `draft` mode:
  - If `To` is empty:
    - Create the draft without `to`
    - Tell the user to add the address in Superhuman
  - If the `Note` line says "Verify it before sending":
    - Create the draft
    - Tell the user to check the address

## Step 3: Compute the send time

- Do this step only in `schedule` mode
- Build `send_at` in RFC3339 format from the `Status` line
- Take the time zone of `<TZ>` from the style file
- E.g., if `ET` is `America/New_York`
  - `Scheduled for 2026-11-23 13:00 ET` gives `2026-11-23T13:00:00-05:00`
- Use Python to compute the offset:

  ```bash
  > python3 -I -c "from datetime import datetime; from zoneinfo import ZoneInfo; \
  print(datetime(2026, 11, 23, 13, tzinfo=ZoneInfo('America/New_York')).isoformat())"
  ```

## Step 4: Convert the email to HTML

- Join the lines of a paragraph into one line
  - The source wraps the text at 85 columns
  - Join the lines before you convert the links
  - The text of a link can wrap across two lines
    - E.g., `[causal and Bayesian machine\nlearning](url)`
- Escape these characters:
  - `&`
  - `<`
  - `>`
- Convert:
  - A paragraph to `<p>...</p>`
  - A numbered list (`1. ...`, with indented continuation lines) to `<ol><li>`
  - A bullet list (`- ...`) to `<ul><li>`
  - A Markdown link `[text](url)` to `<a href="url">text</a>`
  - The sign-off to one `<p>` with a `<br>` between the lines
    - E.g., `Best regards,` and `<SENDER_NAME>`
- Put the signature after the body, in its own `<p>`
  - Keep the line `======...` as the first line of the signature
    - Copy it exactly, with the same number of `=`
  - Keep the `- ` prefix of each signature line
  - Put each signature line on its own line with `<br>`
  - Convert the indent of a continuation line (the 2 spaces at its start) to
    `&nbsp;&nbsp;`
    - Keep that continuation as its own line, after a `<br>`
  - Example of the result:

    ```html
    <p>======================================================<br>- <NAME><br>- <TITLE><br>&nbsp;&nbsp;<a href="<URL>"><LINK_TEXT></a>: <DESCRIPTION></p>
    ```
- Do not add:
  - Bold
  - Colors
  - Fonts

## Step 5: Create the draft

- If the section has a `Draft ID`, reuse that draft
  - Call `get_draft` with the `Draft ID`
  - Compare these with the file:
    - The recipients
    - The subject
    - The body
  - If one differs:
    - Update the draft from the file with `draft_id` and `thread_id`
    - Tell the user
- Otherwise list the drafts with `list_drafts` for the `From` account
  - If a draft with the same `To` and `Subject` exists:
    - Update it
    - Pass its `draft_id` and `thread_id`
    - Do not create a duplicate
- If there is no draft, call `create_or_update_draft` with:
  - `type`: `"new"`
  - `acting_email` and `from`: the `From` address
  - `to`: the list of addresses in `To` (omit it if `To` is empty)
  - `cc`: the list of addresses in `Cc`, if any
  - `subject`: the `Subject`
  - `body`: the HTML from step 4
- Save these from the result:
  - `draft_id`
  - `thread_id`
- Call `get_draft`
  - Check that these are correct:
    - The recipients
    - The subject
    - The body
  - If not, fix the draft and check it again
- In `draft` mode, go to step 7 for this email

## Step 6: Schedule the draft

- Do this step only in `schedule` mode
- Call `send_draft` with:
  - `draft_id`
  - `acting_email`
  - `send_at`
- Check the result:
  - `status` must show that the email is scheduled, not sent
  - `scheduled_for` must match `send_at`
- If the result shows that the email was sent:
  - Stop
  - Tell the user at once
- If the call fails:
  - Keep the draft
  - Leave the email in its block
  - Report the error

## Step 7: Move the email to the right block

- Do this right after one of these:
  - The draft is created (`draft` mode)
  - The draft is scheduled (`schedule` mode)
- Do not wait for the other emails
- Target block:
  - `draft` mode: `# DRAFTED`
  - `schedule` mode: `# SENT`
- Move the section in the same file:
  - Cut the section and the `---` line that separates it from its neighbor
  - Paste it at the end of the target block, before the next `#` heading
  - Put a `---` line between two sections in a block
  - Do not put a `---` line before the first section of a block
- Keep the text of the section and its number
  - Do not renumber the other sections
- Make sure the section has the line `- **Draft ID:** <draft_id>` after the
  `Status` line
  - Add it if it is missing
- Keep the three block headings in the file, in this order, even if a block is
  empty
- Keep `Status` as it is
  - After the email is delivered, the user changes it to `Done`

## Step 8: Report

- Print a table with one row per email:
  - Name
  - Recipient
  - Subject
  - Mode
  - `send_at` (only in `schedule` mode)
  - **Result**: one of these, with the reason for a skip
    - `drafted`
    - `scheduled`
    - `skipped`
  - Block where the email is now
- Tell the user about each skipped email and what to fix
- Do not ask for confirmation before the steps above, unless one of these is not
  clear (see the Input section):
  - The mode
  - The emails

# Verification

- [ ] No email was sent at once
- [ ] Each processed email has a `Draft ID` and is in the block of its mode
- [ ] Each draft matches the recipients, the subject, and the body of the file
