- This document contains the rules to:
  - Write email files
  - Create drafts
  - Reply to emails

# Repository Settings

- The settings of a repo are in `prompts/config.md`, relative to the repo root
  - Read the file at every run
  - If the file or a needed section is missing, stop and ask the user
- The email skills use these sections of `prompts/config.md`
  - `## Calendars`: calendars to check for free times
  - `## Email Style`: path of the style file
- The style file holds the text of the user:
  - Openings
  - Bios
  - Topics
  - Subjects
  - Signature
  - Booking link
  - Send times
  - Time zones
  - Writing preferences
- Never write a private value of a repo in a skill or in this file

# Email File Format

## Blocks

- An email file has three blocks, in this order:
  - `# TO SEND`
  - `# DRAFTED`
  - `# SENT`
- Keep every email in the block of its state:
  - `# TO SEND`: there is no draft in the mail app yet
  - `# DRAFTED`: the draft exists in the mail app, but the send is not scheduled
  - `# SENT`: the send is scheduled in the mail app, or the email is delivered
- Move an email to the next block when its state changes
  - Keep its number
  - Add the line `Draft ID` when it moves to `# DRAFTED`

## Email Section

- Each email has:
  - `From`
  - `To`
  - `Subject`
  - `Status`
  - The body text
- Follow the template `.claude/templates/email.template.md`

## Status

- `Status` is one of:
  - `Done`: a delivered email
  - `Scheduled for <YYYY-MM-DD> <HH:MM> <TZ>`: an email not delivered yet
- In `# TO SEND` and `# DRAFTED` it is the desired send time
- In `# SENT` it is the time of the send scheduled in the mail app
- The style file gives the allowed send times and the meaning of `<TZ>`

## Body Text

- Do not use bold in the body text
  - Bold is only for the metadata labels
- Wrap every line of the file, including the body text, at 85 columns
  - Continue a wrapped bullet with a 2-space indent
  - Do not wrap headings
- A link text can wrap across two lines
- Never break the URL

## Re-create a Draft

- Call `create_or_update_draft` with:
  - `type: "new"`
  - `acting_email`: the `From` address
  - `to`: the `To` of the section
  - `subject`: the `Subject` of the section
  - `body`: the body of the section
