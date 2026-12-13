# Asana Process

## Summary

- This document describes how we use Asana to track projects
- This document points to the existing docs instead of repeating them
  - See [Resources](#resources)
- Asana complements GitHub:
  - GitHub tracks the technical work
  - Asana tracks the non-technical work and the high-level view of a project
- People update Asana by hand, in real time
  - The Claude skills catch up with the emails every few days, and lint the board
  - See [`all.asana_ai_workflows.how_to_guide.md`](/docs/work_organization/all.asana_ai_workflows.how_to_guide.md)
- The conventions in [Task Conventions](#task-conventions) are the same for people
  and for the skills
  - If this guide and `.claude/skills/asana.rules.md` disagree, the rules win

## What Goes in Asana

- Asana is for non-technical and high-level work:
  - Work organization tasks
  - Marketing and funding
  - Onboarding
  - Hiring and contributor feedback
  - Work that does not map easily to coding
  - Work that is not ready to be filed as a GitHub issue
- GitHub is for technical work:
  - Specs and questions about an issue or PR
  - Debugging help
  - PR reviews
- The boundary is not strict
  - A GitHub Project includes many GitHub issues
  - Work can live in a GitHub Project, in Asana tasks, or in a Google Doc
  - Each person can pick the tool that is more comfortable
- Do not discuss in Slack what can be discussed in GitHub or Asana
  - A Slack message cannot be referenced from other places
- See
  [`all.team_collaboration.how_to_guide.md`](/docs/work_organization/all.team_collaboration.how_to_guide.md)
  for the full communication rules

## Set Up a Project in Asana

- Create one Asana project for each GitHub project
- Name the Asana project `Proj - <project name>`
- Use the Asana project to:
  - Track non-technical work
  - Track the project at a higher level than GitHub
- The project lead uses the Asana board to communicate status to other teams and
  team leaders
- Link the Asana project from:
  - The GitHub project details
  - The `Channel Overview` canvas of the `proj-<project-name>` Slack channel
- Each team (e.g., Infra/Devops, DataPull) has a catch-all project for its issues
- See "How to set up a new project" in
  [`all.github_projects_process.reference.md`](/docs/work_organization/all.github_projects_process.reference.md)
  for all the steps

## Track Milestones

- Create each milestone in both GitHub and Asana
  - Use the same name and the same date
  - In GitHub, use the `Milestones` page of the repository
  - In Asana, use a milestone task in the project
- Each milestone is a deliverable that a person can run or demo
- Link the milestone to the section of the master plan
  - Do not copy the plan
- The project lead owns the milestones
  - See [`all.project_lead.how_to_guide.md`](/docs/work_organization/all.project_lead.how_to_guide.md)

## Report Status

- Sprints run from Sunday to Saturday
- The project owner posts a status update every Friday
  - First, the GitHub project status update
  - Then, the Asana status update
- The GitHub status update is often the source for the Asana update
- See "Sprint process" in
  [`all.github_projects_process.reference.md`](/docs/work_organization/all.github_projects_process.reference.md)
  for the deadlines and the sections of the update

## Track Requests

- Acknowledge a request with a link to where the work is done or tracked
  - E.g., a PR, a GitHub issue, an Asana task
- If the work cannot be done now, track the request before replying
  - Create a scratch Asana task (or a GitHub issue) to collect the requests
  - In Asana, paste the text of each request in one sub-task
    - Do not write a checklist in the notes
  - In a GitHub issue, use one checkbox per request
  - Reply with the link to the scratch task
  - Complete each sub-task (or check off each request) when done
- See "Acknowledge a request with a link" in
  [`all.team_collaboration.how_to_guide.md`](/docs/work_organization/all.team_collaboration.how_to_guide.md)

## Keep Tasks Up to Date

- Update each task in real time
  - Asana then does the work for you (e.g., sorting by due date, showing what is
    late)
- Do not add dates to the task title
  - E.g., use `Contact Acme`, not `Contact Acme - 2026-11-16`
- Do not put the status in the title or in a tag
  - Use the `Status` field, or `LeadStatus` for a lead: see
    [Task Conventions](#task-conventions)
- Set the due date to the next time something needs to be done
  - E.g., after you email a lead, wait 1 week and set the due date to 1 week from
    now to contact them again
  - Move the due date forward each time the next action changes
- Add all the emails related to the task to the task
  - Paste the text of the email, instead of a screenshot, so that Asana search
    finds it
  - Use the layout of [Post an Email](#post-an-email)
  - Add a screenshot only when the text is not enough (e.g., an image, a table, or
    a layout that matters), and also paste the text
  - Always link to the email thread with its Superhuman link, never a Gmail link
    - The link opens only in your mailbox, so still paste the text
  - Copy an email only to the Asana project that matches it

## Task Conventions

- Name: an imperative phrase under 80 characters, with no date or time
  - For a task about a person: `<VERB> <FULL_NAME> (<COMPANY>)`
    - E.g., `Connect with Jane Doe (Acme)`
  - Put the date in the due date, and the time in the notes
- A lead task tracks contact with a person or organization, and has only a
  `LeadStatus`. Every other task has only a `Status`
- Status: `InProgress`, `Blocked`, `Done`, or empty if the work did not start
- Lead status: set the `LeadStatus` field of each lead task
  - `01.Not_contacted`: we sent nothing yet. Due date: today
  - `02.Wait_1st_contact`: we wrote, and they never replied. Due date: 7 days after
    our last email, 3 days after an intro
  - `03.In_conversation`: they replied, and it is our turn. Due date: today
  - `04.Awaiting_reply`: they replied, and it is their turn. Due date: 7 days after
    our last email
  - `05.Meeting_being_arranged`: a meeting is proposed, with no time fixed. Due date:
    7 days after our last email
  - `06.Meeting_confirmed`: the date and time are set. Due date: the meeting
  - `07.Keeping_in_touch`: nothing is pending. Due date: 6 months after the last
    contact
  - `08.Not_pursuing`: we dropped the lead. No due date, and the task stays open
- When we must do something next, the due date is today
- `TODO` comment: when we must do something next, the task has a comment
  `TODO: <ACTION>`
  - Start with a verb and name the person
  - Add a new comment when the action changes, instead of editing the old one
- Due date: the day to do the work, not the last possible day
  - A deadline to submit a document: 7 days before
  - Any other deadline: 2 days before
  - Write the hard deadline in the notes as `Deadline: <YYYY-MM-DD>`
- Sub-tasks: create one per thing to do, when there are two or more
  - Never use a sub-task to track a contact: every lead is a task
  - Do not write a checklist in the notes
  - Every open sub-task has a due date
  - By default, it has the assignee of the parent
  - The parent takes the latest due date of its sub-tasks
- Review: when the work is done, create one `Review <DELIVERABLE>` sub-task per
  reviewer, assigned to the reviewer
  - Do not complete a task until its review sub-tasks are complete
- Do not complete a task that has an open sub-task

## Track Leads

- A lead is an external person or organization that we want to contact, e.g.,
  the external contact of an intro email
- Use one Asana task to track each lead, whatever the number of threads or topics
  - A lead is never a sub-task
  - An organization and each of its people are separate tasks, grouped by section
- Post all the emails of the lead thread in the task
  - Post one email per comment
  - Post the emails in chronological order, oldest first, when possible
  - Paste the text, not a screenshot, so that search works
  - Use the layout of [Post an Email](#post-an-email)
- The goal is to track what was said, what was answered, and what is still open
  - Anyone can read the task and understand the status of the lead without
    opening the mailbox
- Keep the task up to date
  - Post each new email when it arrives
  - Post your own replies too
  - Do not summarize or merge several emails in one comment

## Post an Email

- Post one email per comment, with this layout:
  ```text
  [gmail:<MESSAGE_ID>] Email copied from Gmail
  From: <FROM>
  To: <TO>
  Cc: <CC>
  Date: <DATE>
  Subject: <SUBJECT>
  Link: <EMAIL_LINK>

  <BODY>

  Attachments (not copied): <NAMES>
  ```
- `<EMAIL_LINK>` is the Superhuman link of the thread:
  `https://mail.superhuman.com/<ACCOUNT>/thread/<THREAD_ID>`
- Keep the first line, so that a run of the skills skips the email instead of
  copying it again
  - If you do not have the message ID, start the comment with `From:`: the skills
    then skip the email when the sender, date, and body match
- Remove the quoted history of earlier messages (lines starting with `>` and the
  `On <DATE>, <NAME> wrote:` block), since each earlier message has its own
  comment
- Omit the `Cc` and `Attachments` lines when empty
- Do not upload the attachments: list their names

## Receive Asana Notifications

- Asana sends emails from `no-reply@asana.com` about:
  - The tasks assigned to you for today
  - New activity in your tasks
  - New task assignments
- See "Asana" in
  [`all.organize_email.how_to_guide.md`](/docs/onboarding/all.organize_email.how_to_guide.md)
  for how to filter these emails

## Other Uses of Asana

- **Hiring**: the HiringMeister manages the Hiring project and creates one task
  per intern
  - See [`all.hiring_process.how_to_guide.md`](/docs/onboarding/all.hiring_process.how_to_guide.md)
- **Contributor feedback**: the scoring forms are distributed to the scorers in
  Asana
  - See [`all.contributor_feedback.how_to_guide.md`](/docs/work_organization/all.contributor_feedback.how_to_guide.md)
- **Onboarding**: Asana tasks are the channel for business and high-level
  questions of a new teammate
  - See [`all.onboarding_checklist.reference.md`](/docs/onboarding/all.onboarding_checklist.reference.md)

## Analyze Asana Data

- Use `helpers/asana_utils.py` to compute task completion rates and team activity
  reports from Asana
  - See [`all.asana_utils.how_to_guide.md`](/docs/work_organization/all.asana_utils.how_to_guide.md) for
    how to get an access token and run the reports
- The tutorial `tutorials/Asana` shows the Asana REST API in notebooks

## Resources

- Project setup, milestones, and sprint status updates:
  [`all.github_projects_process.reference.md`](/docs/work_organization/all.github_projects_process.reference.md)
- Where to communicate and how to acknowledge requests:
  [`all.team_collaboration.how_to_guide.md`](/docs/work_organization/all.team_collaboration.how_to_guide.md)
- Project lead responsibilities:
  [`all.project_lead.how_to_guide.md`](/docs/work_organization/all.project_lead.how_to_guide.md)
- Issues, PRs, and labels in GitHub:
  [`all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md)
- Claude skills that sync Asana with email:
  [`all.asana_ai_workflows.how_to_guide.md`](/docs/work_organization/all.asana_ai_workflows.how_to_guide.md)
- Rules that the skills follow, which win over this guide: `.claude/skills/asana.rules.md`
- Asana analytics code and API access:
  [`all.asana_utils.how_to_guide.md`](/docs/work_organization/all.asana_utils.how_to_guide.md)
- Asana notification emails:
  [`all.organize_email.how_to_guide.md`](/docs/onboarding/all.organize_email.how_to_guide.md)
- Hiring project:
  [`all.hiring_process.how_to_guide.md`](/docs/onboarding/all.hiring_process.how_to_guide.md)
