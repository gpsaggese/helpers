# How to Send TODO Email

## Checklist (daily)

- [ ] Set the subject: `TODO - <date>`
- [ ] Give the estimated hours that you will work
- [ ] List each item for today with its issue number, title, and Asana task link
- [ ] Give the ETA for each item, plus one line of detail if it adds value
- [ ] List the blockers for your daily work, with time frames
- [ ] Sign with your name

## Rules

- If an item has no Asana task or GitHub issue, file it first
- Report what you did and what you achieved. A thumbs-up is not a report
- Move each task forward every day
- File a new idea as an issue at the front of the queue. Do not change the plan for
  today

## Template

Subject: TODO - \<date\>

```
Hi all,
Est. Hours to be Worked: \[\# of hours\]
Issues / Today's TODO:
\#123: Complete milestone tracking setup (\[Link to Asana Task\])
ETA: \[time frame\] \- \[additional details, one line\]
(Repeat for each item)
Blockers: \[obstructions to daily work, with time frames\]
Best,
\[Name\]
```

## Example

Subject: TODO - 11/15/26

```
Hi all,
Est. Hours to be worked: 4
Issues:
Set up the milestone tracking
\#123 (\[Link to Asana Task\])
(2 hrs) Reason for ETA change: received comments and ran more experiments than
expected
Blockers: None
Best,
Alex
```

## Sources

- [`all.todo_email.how_to_guide.md`](/docs/work_organization/all.todo_email.how_to_guide.md):
  when to send, ETAs, and examples

# Gdoc Policies

Status: incomplete. The Asana subtask has no content. The rules below come from other
tasks

## Rules

- Create each Google Doc in the correct directory
- Use Google Docs for research
- For a procedures document, use one tab per procedure, with bullet points and
  checklists
- Put the actual files in the team directory, not shortcuts
- Keep reusable emails and booking links in one Google Doc

## Open Items

- [ ] Define the correct directory for Google Docs
- [ ] Add the other Google Doc policies

## Sources

- [`all.gdocs.how_to_guide.md`](/docs/documentation_meta/all.gdocs.how_to_guide.md):
  conversion between Google Docs and markdown

# Access GitHub with LLMs

Access is not authorization. Agents start read-only. Humans approve every transition
from planning to implementation, publication, and production

## Required Workflow

- [ ] Prepare the task: a human defines the repository, owner and approver, goal,
      acceptance criteria, constraints, out-of-scope work, and verification
- [ ] Read-only discovery: the agent inspects permitted context and returns
      questions, expected files, commands, tests, risks, and a plan. It does not
      create a branch, edit files, run mutating commands, or change external state
- [ ] Gate 1, approve implementation: a human approves the current plan. Only then
      may the agent create the task branch and work locally
- [ ] Gates 2 and 3, review and publish: the agent stops with the full diff, git
      status, commands run, test results, assumptions, and risks. A human then
      approves the specific commit, push, draft pull request, or Asana update
- [ ] Gate 4, final action: a qualified human reviews the pull request and CI. Merge,
      migration, release, and deployment each require separate approval

## Required Task Brief

- Repository and human owner / approver
- Goal and observable acceptance criteria
- Context and files to read first
- Constraints and out-of-scope work
- Exact verification commands and manual checks
- Any impact on security, permissions, money movement, business logic, data,
  infrastructure, migrations, or deployment

## Access

- Local supervised work: use [GitHub CLI](https://cli.github.com/manual/gh_auth)
  with the human operator's identity and browser login (gh auth login, gh auth
  status, gh auth setup-git)
- Hosted or team-wide work: use a
  [GitHub App](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app)
  installed only on the required repositories, with minimum permissions
- Temporary API work: use a
  [fine-grained personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
  restricted to the required repositories and permissions, with a short expiration
- Read is enough for discovery. Write is the normal ceiling for implementation
  agents. Maintain and Admin remain human-only by default. Technical access never
  replaces an approval gate

## Hard Rules

- Never push directly to main. Use a task branch and a human-reviewed pull
  request
- Never expose tokens, production credentials, customer data, wallet or payment
  secrets, or confidential legal and fundraising material
- Never merge, deploy, change repository access or protections, edit workflows,
  rewrite history, delete data, or broaden scope without explicit approval for that
  action
- Protect main with required human approval, passing checks, resolved review
  conversations, and no force pushes or deletion
- If the scope or diff changes materially, return to human review. Never report
  an unrun check as passing

## Definition of Done

- An approved pull request links the Asana task and states the outcome, affected
  files, verification results, risks, high-impact changes, and rollback notes where
  relevant
- The approved work passed the applicable gates, a qualified human accepted the
  result, and Asana records the outcome

## Open Items

- [ ] Document how to check procedures in GitHub with Claude (or other LLMs)

## Sources

- [`all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md):
  issue and PR workflows
- [`all.create_pr_with_claude_code.how_to_guide.md`](/docs/tools/ai/all.create_pr_with_claude_code.how_to_guide.md):
  steps to create a PR with Claude Code
- [`github.rules.md`](/.claude/skills/github.rules.md): GitHub rules for agents

# Lifecycle of Asana Task

## Principles

- Track all work in Asana
- Every task has a result, for example a document or an update to a Google Sheet
- Do not close a task before its output exists. If you close a task that waits
  for a meeting, and the meeting does not happen, the task is lost

## Create a Task

- [ ] Name the task "Action \+ name" (e.g., "Connect with XYZ")
- [ ] Assign an owner, if relevant
- [ ] Set the due date. Do not set one for a perpetual work in progress (WIP) task
      For dates, tag a team member
- [ ] Start the name of a perpetual WIP task with `LEAVE OPEN WIP |`
- [ ] Add a description of 1-2 sentences: instance, person, objective
  - For a large task, use the headings Goal, Links, and Plan
- [ ] Set the Status field: InProgress, Blocked, Paused, WaitOnResponse,
      WaitForMeeting, or NeedAction
- [ ] Make sure that the task is not private
- [ ] Add comments in chronological order, one instance per comment
- [ ] Update the parent repos and documents: tracker spreadsheet (people and
      emails, applications, milestones), Asana, and GitHub board

## Email Tasks (inbound and Outbound)

- Outbound email: always CC the team before you send, unless permitted otherwise
- [ ] Add an Asana task (for outbound email, after you send it)
- [ ] Name the task with the rule in "Create a Task"
- [ ] Several entities: create one task for each lead
- [ ] Add a description of 1-2 sentences about the last instance: next steps, how,
      who, where, when, and for what
- [ ] Set the due date to 1 week from delivery, or to 3 days for an intro, unless
      instructed otherwise
- [ ] Copy the whole email chain into the task, oldest first, one comment per email
- [ ] If the entity is not in the tracker spreadsheet, add it and update the
      knowledge base

## Subtasks

- Use subtasks only for actions. Give each lead its own task
- If a subtask has information that belongs in the trackers, create it like the
  parent task (description, date, etc.) and link the information to the documents

## Meeting Tasks

- Move the due date to the date of the meeting
- Close the task only when the meeting happened, the result is in Asana, and the
  follow-up tasks are filed
- For an external meeting, fill the meeting tracker. See _"How to set up meetings"_

## Milestone Tasks

- Describe each milestone task with:
  - The goal
  - What is needed, with owners and task links
  - What the milestone unlocks

## Review a Task

- After the work is done, create subtasks to review it
- The person who does the work must make sure that others review it
- You cannot close the task until all the review subtasks are complete

- [ ] Create one review subtask for each reviewer
- [ ] Assign each review subtask to its reviewer
- [ ] Add the link to the output in each review subtask
- [ ] Follow up with the reviewers until they complete the review

## Complete a Task

- [ ] Make sure that all the review subtasks are complete (see "Review a Task")
- [ ] Add a comment with the current status
- [ ] Embed the necessary links (Drive, Slack, etc.)
- [ ] Check off the task
- [ ] Notify the team on Slack, with the Asana task link
- Perpetual WIP task: leave it open, add a status comment, and notify the team on
  Slack

## Sources

- [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md):
  task titles, due dates, status reports, and milestones
- [`asana.rules.md`](/.claude/skills/asana.rules.md): rules that agents use for task
  names, status, and due dates

# How to Track Leads

Status: incomplete. The Asana subtask has no content. The rules below come from other
tasks

## Checklist

- [ ] Create one Asana task for each lead. Keep all leads at the same level. Use
      subtasks only for actions
- [ ] Name the task with the rule in
      _"Lifecycle of Asana task"_
- [ ] Add a description of 1-2 sentences about the last instance: next steps, how,
      who, where, when, and for what
- [ ] Copy the email chain into the task, oldest first, one comment per email
- [ ] If the entity is not in the tracker spreadsheet, add it and update the
      knowledge base
  - Columns: first name, last name, affiliation, email, LinkedIn, next step, type
    (e.g., VC, fundraising, networking, product), notes
  - One person maintains the sheet
- See also the tab _"How to process leads"_

## Sources

- [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md#track-leads):
  how to post the emails of a lead
- [`asana.track_lead`](/.claude/skills/asana.track_lead/SKILL.md): skill that creates
  or updates the task of a lead from one email
- [`asana.update_lead_from_gmail`](/.claude/skills/asana.update_lead_from_gmail/SKILL.md):
  skill that copies intro emails into lead tasks

# How to Process an Email

## Checklist

- [ ] File or update the Asana task
- [ ] Create the follow-up tasks
- [ ] Send the Asana task link to the team only (e.g., "Filed: \<link\>"). Do not
      send it to external people
- [ ] For a new contact or link, write in the task what it gives (e.g., funding,
      network) and whom to contact

## Sources

- [`all.team_collaboration.how_to_guide.md`](/docs/work_organization/all.team_collaboration.how_to_guide.md#acknowledge-a-request-with-a-link):
  how to acknowledge a request with a link
- [`all.organize_email.how_to_guide.md`](/docs/onboarding/all.organize_email.how_to_guide.md):
  how to organize and filter email
- [`asana.rules.md`](/.claude/skills/asana.rules.md): how agents draft the ack email

# How to Send Draft of Email

## Write

- Make the email as simple as possible: 3 lines
Great to meet you
I want to talk to you about \<this\>. It's important for you because of \<...\>
Here is my link
Thank you\!

- Focus on the call to action
- Quantify the benefit
- Reuse the standard answers
- Write a message to a VC in this order:
  1. Follow-up to the intro
  2. Current situation
  3. Product impact and first market
  4. Long-term moat
  5. Attachments

## Send

- [ ] CC the team before you send, unless permitted otherwise
- [ ] Check the addresses, the salutation, and the Google Drive permissions
- [ ] After you send, add the Asana task (see the tab
      _"Lifecycle of Asana task"_)
- In a reply to an intro, thank the introducer and move them to Bcc
- For outreach to your own network:
  - Set a goal for each intro
  - Get a team review of the text

## Sources

- [`all.send_emails_to_external_people.how_to_guide.md`](/docs/work_organization/all.send_emails_to_external_people.how_to_guide.md):
  how to get a draft reviewed before you send it
- [`email.rules.md`](/.claude/skills/email.rules.md): email rules for agents
- [`email.prepare_draft`](/.claude/skills/email.prepare_draft/SKILL.md): skill that
  prepares a draft

# How to Review Documents

Status: incomplete. The Asana subtask has no content. The rules below come from other
tasks

## Checklist

- [ ] Write the draft, then add figures and references
- [ ] Get a review from named people
- [ ] Apply the feedback that you agree with, and strike it out. Discuss the rest
- [ ] Publish
- State if a person reviewed the text line by line, or if it is raw LLM output

## Open Items

- [ ] Finish this procedure

## Sources

- [`all.writing_docs.how_to_guide.md`](/docs/documentation_meta/all.writing_docs.how_to_guide.md):
  how to write docs

# How to Set Up Meetings

## Schedule

- [ ] Use Calendly (recommended) or Google Calendar, to avoid back and forth
- [ ] Keep a separate booking link for each group of attendees (e.g., A, A \+ B, A \+
      B \+ C)
- [ ] If a person that you want has limited hours, send a link for a calendar with
      only the needed people. Do not explain this to the invitee
- [ ] Book the meeting with mandatory and optional people
- [ ] Make sure that all mandatory people can attend. They MUST be there
- [ ] Move the due date of the Asana task to the meeting date
- Keep the link to the Google Doc, so that everything is in one place

## Invitation Email (3 Lines)

Great to meet you
I want to talk to you about \<this\>. It's important for you because of \<...\>
Here is my link
Thank you\!

## Meeting Tracker

- The goal of a meeting is to learn
- Each project keeps the tracker in a tab of its Google Doc
- The tracker holds the goal, the questions, and the learnings
- The Asana task holds the people, the roles, the success criteria, and the note
  taker
- [ ] Add two subtasks to the Asana task of the lead:
  - "Before", due one day before the meeting
  - "After", due one day after the meeting
- [ ] Before the meeting, copy the template, newest entry first. Do not edit the
      template
- [ ] Write the goal and the questions in the entry

## Make These Clear in the Asana Task Before the Meeting

- [ ] Who will attend
- [ ] Who does what
- [ ] How we define success
- [ ] Who takes notes
- [ ] The link to the meeting tracker entry

## Who Attends

- Consider how risky or important the meeting is
- You can take an easy meeting alone (friendly contact, no money, no sales)
- The team takes the first low-stakes meetings. A senior team member joins the
  really important ones and can back-channel with the targets

## After the Meeting

- [ ] Write the learnings in the meeting tracker
- [ ] Capture the result in the Asana task
- [ ] File the follow-up tasks
- [ ] Close the task

## Team Sync

- Hold 2 syncs per week, of 30-45 minutes
- Skip a sync if there is no topic

## Open Items

- [ ] Create the team Calendly. Open question: is a paid license necessary?

## Sources

- [`all.team_collaboration.how_to_guide.md`](/docs/work_organization/all.team_collaboration.how_to_guide.md#sync-ups):
  types of sync-ups

# How to Use the Communication Channels

## Principles

- GitHub: only for code (no big files in the repo)
- Markdown in the repo: the "state" of the code (and progress)
- Google Docs: research
- Asana: non-coding tasks
- Slack: only for pings (with links and important info, but no state)
- Papers: LaTeX in the repo

## Sources

- [`all.team_collaboration.how_to_guide.md`](/docs/work_organization/all.team_collaboration.how_to_guide.md#use-the-right-form-of-communication):
  full communication rules
- [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md#what-goes-in-asana):
  what goes in Asana and what goes in GitHub

# How to Apply for Accelerators

Status: incomplete

## Checklist

- [ ] Follow the checklist in _"How to apply for grants"_
- [ ] Check the dates of the cohorts
- [ ] Compare the dilutive and the non-dilutive options

# How to Apply for Grants

Status: incomplete. The team has to discuss this procedure in a sync, including a
low-code way to automate it
Goal: rank → select → apply → win

## Checklist

- [ ] Copy the grant list, filter for your project, and rank the entries (Claude
      can do most of this)
- [ ] Check the eligibility. Set each entry to P1, P2, or Skip with a reason
- [ ] Create a Google Sheet with the subset of target applications
- [ ] Keep a document with the common answers and the blockers (e.g., business
      email, company LinkedIn page, incorporation)
- [ ] Work in batches of 5. Create one Asana task for each batch, with one subtask
      for each application
  - In each subtask, say what the grant is. Give the link to that grant, the
    deadline, and what you need from the team or the company
- [ ] Prepare the draft of the application
- [ ] Get a review of the application from a senior team member
- [ ] Apply
- [ ] Set the status and the date in the tracker

## Targets and Tracking

- Set a weekly goal (e.g., 3-4 applications a week). Go faster when all investor
  relations (IR) materials are ready
- Send applications where the fit is best and success is most probable
- A Google Sheet for high-level tracking can complement the Asana tasks

## Color Key of the Grant Tracker

- Green: verified opportunity or contact, actionable now
- Blue: vetted, but depends on a condition (incorporation, MVP launch, location,
  funding, or other eligibility)
- Yellow: promising, but not sufficiently verified
- Gray: closed, duplicate, research-only, or university-restricted

## Open Items

- [ ] Add this topic to the team sync agenda
- [ ] Finish this procedure

# How to Apply for Credits

## Checklist

- [ ] Follow the checklist in _"How to apply for grants"_, with the credits list
- E.g., AWS Activate, Microsoft for Startups, NVIDIA Inception

# How to Connect Claude to Services

Status: incomplete

## Services to Connect

- Email (read only)
- Google Drive
- Asana

## Automation

- Learn the manual process before you automate it
- Put together prompts for the tasks that you do by hand
- Use the agent skills in "Sources"

## Open Items

- [ ] Document the setup steps for each service

## Sources

- [`asana.track_lead`](/.claude/skills/asana.track_lead/SKILL.md): create or update
  the task of a lead from one email
- [`asana.update_from_gmail`](/.claude/skills/asana.update_from_gmail/SKILL.md): copy
  project emails into Asana tasks
- [`asana.update_task`](/.claude/skills/asana.update_task/SKILL.md): update an Asana
  task
- [`asana.apply_tasks`](/.claude/skills/asana.apply_tasks/SKILL.md): apply an Asana
  plan one task at a time
- [`email.reply`](/.claude/skills/email.reply/SKILL.md): reply to an email
- [`email.prepare_draft`](/.claude/skills/email.prepare_draft/SKILL.md): prepare an
  email draft
- [`gws.use`](/.claude/skills/gws.use/SKILL.md): use the Google Workspace CLI

# How to Process Leads

Status: work in progress

## After an Intro

- [ ] Wait 1-2 days to see if people respond. Do not jump in right away: we want to
      see if people move by themselves or need a ping
- [ ] Create a calendar with Google or Calendly, with open spots on your calendar
- Never ask "When are you available? What about XYZ?". It is a waste of time

## Meeting

- Initially, two people attend, to get a sense of what happens
- [ ] Have the VC slides and other material ready
- [ ] Chat for 10 minutes to show that you know what you are talking about
- [ ] Then spend 10 minutes on "How can you help us?"

## After a First Call

- [ ] Send an email with:
  - Our priorities
  - The ideas to collaborate
  - The agenda of the next meeting
  - A scheduling link

## Task Tracking

- Every lead gets its own task. Name it with the rule in
  _"Lifecycle of Asana task"_
- Move the due date to the date of the meeting
- Close the task only when the meeting happened, the result is in Asana, and the
  follow-up tasks are filed
- See also the tabs _"How to set up meetings"_ and
  _"How to track leads"_

## Sources

- [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md#track-leads):
  how to track a lead in Asana
- [`all.send_emails_to_external_people.how_to_guide.md`](/docs/work_organization/all.send_emails_to_external_people.how_to_guide.md):
  how to send emails to external people
