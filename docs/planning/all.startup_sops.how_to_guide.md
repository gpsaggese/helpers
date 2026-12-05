# How to Send TODO Email

## Checklist (daily)

- [ ] Set the subject: TODO \[Date: xx/xx/xx\]
- [ ] Give the estimated hours that you will work
- [ ] List each item for today with its issue number, title, and Asana task link
- [ ] Give the ETA for each item, plus one line of detail if it adds value
- [ ] List the blockers for your daily work, with time frames
- [ ] Sign with your name

## Template

Subject: TODO \[Date: xx/xx/xx\]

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

Subject: TODO 11/15/26

```
Hi all,
Est. Hours to be worked: 4
Issues:
Prove that Noesis improves over a single-sided market
[\#675](https://github.com/gpsaggese/gpsaggese.github.io/issues/675)
(2 hrs) Reason for ETA change: received comments and ran more experiments than
expected
Blockers: None
Best,
Giles
```

# Gdoc Policies

Status: incomplete. The Asana subtask has no content. The rules below come from other
tasks

## Rules

- Create each Google Doc in the correct directory
- Use Google Docs for research
- For a procedures document, use one tab per procedure, with bullet points and
  checklists

## Open Items

- [ ] Define the correct directory for Google Docs
- [ ] Add the other Google Doc policies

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
- Any impact on security, permissions, money movement, market logic, data,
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
Sources:
[source doc](https://docs.google.com/document/d/1hl9EOKbpbeaUhwLetdDyvmjMsJBKd9-JrmipREukLqI/edit?tab=t.cn0opgchmgf0)

# Lifecycle of Asana Task

## Principles

- Track all work in Asana
- Every task has a result, for example a document or an update to a Google Sheet
- Do not close a task before its output exists. If you close a task that waits
  for a meeting, and the meeting does not happen, the task is lost

## Create a Task

- [ ] Name the task "Subject / Event Name"
- [ ] Assign an owner, if relevant
- [ ] Set the due date. Do not set one for a perpetual work in progress (WIP) task
      For dates, tag GP or another team member
- [ ] Add a description of 1-2 sentences: instance, person, objective
- [ ] Add comments in chronological order, one instance per comment
- [ ] Update the parent repos and documents:
      [Excel tracker](https://docs.google.com/spreadsheets/d/1z_SJgCLpw81SROGCrK9W_vJMfKlPSpBjhnpVL44jok4/edit?gid=1480225604)
      (people and emails, applications, milestones),
      [Asana](https://app.asana.com/1/1208279338421005/project/1219347388864440/list/1219347504500588),
      [GitHub board](https://github.com/users/gpsaggese/projects/2/views/1)

## Email Tasks (inbound and Outbound)

- Outbound email: always CC the team before you send, unless permitted otherwise
- [ ] Add an Asana task (for outbound email, after you send it)
- [ ] Name the task. One person: "First, Last \- Company Name". Group: "GroupCo,
      Division"
- [ ] Several entities: name the task for the sender, and add one subtask "First,
      Last" for each other entity
- [ ] Add a description of 1-2 sentences about the last instance: next steps, how,
      who, where, when, and for what
- [ ] Set the due date to 1 week from delivery, unless instructed otherwise
- [ ] Copy the whole email chain into the task, oldest first, one comment per email
- [ ] If the entity is not in the
      [Noesis GSheet Tracker](https://docs.google.com/spreadsheets/d/1z_SJgCLpw81SROGCrK9W_vJMfKlPSpBjhnpVL44jok4/edit?gid=1480225604),
      add it and update the knowledge base

## Subtasks

- Use subtasks as add-ons to the parent task
- If a subtask has information that belongs in the trackers, create it like the
  parent task (description, date, etc.) and link the information to the documents

## Meeting Tasks

- Move the due date to the date of the meeting
- Close the task only when the meeting happened, the result is in Asana, and the
  follow-up tasks are filed

## Complete a Task

- [ ] Add a comment with the current status
- [ ] Embed the necessary links (Drive, Slack, etc.)
- [ ] Check off the task
- [ ] Notify the team on Slack, with the Asana task link
- Perpetual WIP task: leave it open, add a status comment, and notify the team on
  Slack

## To Resolve

- A newer comment from GP (11/29/26) says that all task names are "Action \+
  name" (e.g., "Connect with XYZ"). It also says that every lead gets its own task,
  with no subtasks. This conflicts with the naming and subtask rules above

# How to Track Leads

Status: incomplete. The Asana subtask has no content. The rules below come from other
tasks

## Checklist

- [ ] Create one Asana task for each lead. Keep all leads at the same level, with no
      subtasks
- [ ] Name the task "Action \+ name" (e.g., "Connect with XYZ")
- [ ] Add a description of 1-2 sentences about the last instance: next steps, how,
      who, where, when, and for what
- [ ] Copy the email chain into the task, oldest first, one comment per email
- [ ] If the entity is not in the
      [Noesis GSheet Tracker](https://docs.google.com/spreadsheets/d/1z_SJgCLpw81SROGCrK9W_vJMfKlPSpBjhnpVL44jok4/edit?gid=1480225604),
      add it and update the knowledge base
- See also the tab [How to process leads](?tab=t.vtf425208vme)

# How to Send Draft of Email

Status: incomplete. The Asana subtask has no content. The rules below come from other
tasks

## Write

- Make the email as simple as possible: 3 lines
Great to meet you
I want to talk to you about \<this\>. It's important for you because of \<...\>
Here is my link
Thank you\!

## Send

- [ ] CC the team before you send, unless permitted otherwise
- [ ] After you send, add the Asana task (see the tab
      [Lifecycle of Asana task](?tab=t.ly8fvj9bz5fb))

## Open Items

- [ ] Document the steps to prepare and send a draft

# How to Review Documents

Status: not documented. The Asana task and subtask have no content for this
procedure

## Open Items

- [ ] Document this procedure

# How to Set Up Meetings

## Schedule

- [ ] Use Calendly (recommended) or Google Calendar, to avoid back and forth
- [ ] Keep a separate booking link for each group of attendees (e.g., S, S \+ V, S \+
      V \+ GP)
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

## Make These Clear in the Asana Task Before the Meeting

- [ ] Who will attend
- [ ] The goal
- [ ] Who does what
- [ ] How we define success
- [ ] Who takes notes

## Who Attends

- Consider how risky or important the meeting is
- You can take an easy meeting alone (friendly contact, no money, no sales)
- The team takes the first low-stakes meetings. GP joins the really important
  ones and can back-channel with the targets

## After the Meeting

- [ ] Capture the result in the Asana task
- [ ] File the follow-up tasks
- [ ] Close the task

## Open Items

- [ ] [Create the team Calendly](https://app.asana.com/1/1208279338421005/task/1221048451790747)
      Open question: does Noesis need to pay for a license?

# How to Use the Communication Channels

## Principles

- GitHub: only for code (no big files in the repo)
- Markdown in the repo: the "state" of the code (and progress)
- Google Docs: research
- Asana: non-coding tasks
- Slack: only for pings (with links and important info, but no state)
- Papers: LaTeX in the repo

# How to Apply for Accelerators

Status: not documented. The Asana task and subtask have no content for this
procedure

## Open Items

- [ ] Document this procedure

# How to Apply for Grants

Status: incomplete. The team has to discuss this procedure in a sync, including a
low-code way to automate it
Goal: rank → select → apply → win

## Checklist

- [ ] Copy the
      [grant list](https://docs.google.com/spreadsheets/d/1Qa9g-j0NSdStV46W_dc85TMrwywIEPvJAhzV4Ymokb0/edit?gid=937633104),
      filter for Noesis, and rank the entries (Claude can do most of this)
- [ ] Create a Google Sheet with the subset of target applications
- [ ] Create an Asana task for each application
- [ ] Prepare the draft of the application
- [ ] Get GP's review of the application
- [ ] Apply

## Targets and Tracking

- Goal set for after the 11/24/26 sync: about 3-4 applications a week, faster
  when all IR materials are ready
- Send applications where the fit is best and success is most probable
- A Google Sheet for high-level tracking can complement the Asana tasks
- Incorporation: on 11/24/26, GP said that the team can assume that the company
  is incorporated. GP had prepared the documents and still had to complete it

## Color Key of the [grant tracker](https://docs.google.com/spreadsheets/d/1z_SJgCLpw81SROGCrK9W_vJMfKlPSpBjhnpVL44jok4/edit?gid=1988606350)

- Green: verified opportunity or contact, actionable now
- Blue: vetted, but depends on a condition (incorporation, MVP launch, location,
  funding, or other eligibility)
- Yellow: promising, but not sufficiently verified
- Gray: closed, duplicate, research-only, or university-restricted

## Open Items

- [ ] Add this topic to the team sync agenda
- [ ] Finish this procedure

# How to Connect Claude to Services

Status: incomplete

## Services to Connect

- Email (read only)
- Google Drive
- Asana

## Automation

- Put together prompts for the tasks that you do by hand

## Open Items

- [ ] Document the setup steps for each service

# How to Process Leads

Status: work in progress

## After an Intro

- [ ] Wait 1 day to see if people respond. Do not jump in right away: we want to see
      if people move by themselves or need a ping
- [ ] Create a calendar with Google or Calendly, with open spots on your calendar
- Never ask "When are you available? What about XYZ?". It is a waste of time

## Meeting

- Initially, 2 of the 3 of you attend, to get a sense of what happens
- [ ] Have the VC slides and other material ready (we will work on them)
- [ ] Chat for 10 minutes to show that you know what you are talking about
- [ ] Then spend 10 minutes on "How can you help us?"

## Task Tracking

- Every lead gets its own task, named "Action \+ name"
- Move the due date to the date of the meeting
- Close the task only when the meeting happened, the result is in Asana, and the
  follow-up tasks are filed
- See also the tabs [How to set up meetings](?tab=t.7kypwc8yocnz) and
  [How to track leads](?tab=t.28js1p5loayz)
