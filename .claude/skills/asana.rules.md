- This document contains the rules and invariants to sync project emails from Gmail
  into Asana

# Repository Settings

- The settings of a repo are in `my_info.md`, relative to the repo root
  - Read the file at every run
  - If the file or a needed section is missing, stop and ask the user
- The Asana skills use these sections of `my_info.md`
  - `## Project to Asana Board Mapping`:
    - Mapping file
    - Projects
    - People of the projects
  - `## Mail`: aliases of the mail accounts
  - `## Mailboxes`: mailboxes to read
  - `## Calendars`: calendars to read
- A rule of `my_info.md` adds to the rules of this file, e.g., a privacy
  limit for one project
- Never write a private value of a repo in a skill or in this file, e.g.,
  - An email address
  - A person name
  - A project URL

# Source of Truth

## Project to Asana Board Mapping

- `my_info.md` `## Project to Asana Board Mapping` gives:
  - The mapping file of the projects to the Asana boards
  - The format of the file
  - The projects that are not in it
- Rules for the mapping file:
  - Read the mapping file at every run, since its links change
  - Never hard-code Asana project IDs in:
    - A skill
    - A plan
    - A script
- A project that is not in the mapping file: find it with `search_objects` by name
- `<PROJECT_GID>` is the URL segment `/project/<PROJECT_GID>/`
  - E.g., `https://app.asana.com/1/<WORKSPACE_GID>/project/<PROJECT_GID>/list/<ID>`
- A successful `get_project` is the only proof of access to a project
  - The workspace in the URL can be missing from the `workspaces` list of `get_me`
  - Do not read or write the tasks of a project without this proof

## Project Signals

- A signal links an email to a project
- The signals of a project are:
  - The links of the project in the mapping file: Google doc IDs and Google Drive
    folder IDs, which appear in sharing and comment notifications
  - GitHub repo or org names
  - The project name
  - The names and emails of the people of the project
- The people of a project come from:
  - The sources in `my_info.md` `## Project to Asana Board Mapping`
  - Otherwise the Asana project members

## Task Fields

- To list the tasks of a project, request these fields
  `name,notes,assignee.name,due_on,completed,custom_fields,num_subtasks,permalink_url`

# Gmail

## Mailboxes

- The mailboxes are in `my_info.md` `## Mailboxes`
- Read only from these mailboxes, since the Gmail connector can link to another
  account
- If the connected mailbox is another one, stop and tell the user
- If one of the mailboxes is not reachable, stop and tell the user

## Read-Only Access

- Use the read tools of Superhuman Mail:
  - `list_accounts`
  - `list_threads`
  - `get_thread`
  - `get_message`
- Pass `acting_email=<MAILBOX>` in every call
- Do not rely on the Gmail connector, since it can link to another account
  - E.g., it can return no mail that Superhuman finds in the same mailbox
- Never do these actions on a message:
  - Send
  - Forward
  - Label
  - Archive
  - Trash
- Create a draft only as described in `## Draft Replies` and
  `## Ack Email to the Team`

## Draft Replies

- Create a draft only when the user asks for it, and never send it
- Use `create_or_update_draft` with `type: reply` and `body`, to control the text
- Reply to the message of the vendor
  - Never reply in a thread that holds our internal forward or discussion, since
    the quoted text can show it to the vendor
- Set `to` to the vendor address, and `cc` as the user says
- Check the drafts with `list_drafts`
- A draft is not an answer
  - The `LeadStatus` does not change, and it is still our turn
  - Write in the task notes the decision, and that the draft is not sent

## Ack Email to the Team

- The ack email gives the team the link of the Asana task of an email
- Create it only as a draft, when the user asks for it
  - Create it after `asana.apply_tasks` created the task, since it needs the link
- Never send it
- Reply to our forward of the email to the team
  - These rules replace the vendor rules of `## Draft Replies`
  - If there is no forward to the team, ask the user
- Send it only to the team members of the project
  - Never add an external person, e.g., the sender of the original email, to:
    - `to`
    - `cc`
    - `bcc`
- The body has no:
  - Salutation
  - Request
  - Sign-off
- The body is only this line:
  ```text
  Filed: <ASANA_TASK_LINK>
  ```
- `<ASANA_TASK_LINK>` is the `permalink_url` of the task
- Check the recipients with `get_draft`, since `reply_all` can add our own address

## Search for a Contact

- Search each mailbox by the name of the contact, then by the company domain
  - E.g., `from: ["<LAST_NAME>"]`, then `from: ["<COMPANY_DOMAIN>"]`
  - Search again without a start date to find the history of the topic
- Vendors send bulk mail with their own address in `To`, and ours hidden
  - Do not rely on a `to` filter with our address
- A search by contact can miss our forwards and internal discussions
  - E.g., the user forwards a proposal to a teammate, and the teammate gives the
    decision
  - Check the messages of each thread of the contact, also from other senders
- A time window (e.g., "last 2 days") selects the topics with a message in the
  window, from any sender
  - Include the older messages of the same topic, and mark them in the plan

## Email Window

- A project sweep reads the emails from `<SINCE>`
  - Default: 7 days before today
  - A skill can set another default
- A search for the contact of a task has no start date
  - The status of a task depends on the last message of the thread
- A message is new if it is not copied yet, as in `## Already Copied`
  - Whatever its date, do not copy it again if it is already copied
- A skill can limit all its actions to `<SINCE>`
  - The limit replaces the rules that read before `<SINCE>`:
    - The search for a contact with no start date
    - The older messages of a topic, in `## Search for a Contact`
    - The first day of the events, in `## Meeting Check`

## Large Results

- Superhuman `get_thread` returns raw HTML, which can be very large, e.g., because
  of signature images
  - Use the `list_threads` snippets to triage and to write the plan
  - Read the full body only for the messages that need it
- `create_or_update_draft` also returns the full HTML of the original message
- A large result is saved to a file: filter it with `jq`

## Relevance

- Keep a message if it concerns a project:
  - Sent by or to a contributor of the project
  - Mentions the project name
  - Is a notification about a project artifact from:
    - Google Docs
    - Google Drive
    - GitHub
- A notification from GitHub only links a message to a project
  - Do not create a task for a technical activity, e.g., a PR review or an issue
    discussion, since GitHub tracks it
- Skip a message if it is:
  - A newsletter or marketing mail
  - An Asana notification, since the content is already in Asana
  - Unrelated to every project
  - Replaced by the sender, e.g., a follow-up says "PLEASE DISREGARD"

# Emails in Asana

## Copy Verbatim

- Copy the email text as received, one Asana comment per message, oldest first
  - Do not:
    - Summarize
    - Translate
    - Reword
  - Remove only the quoted history of earlier messages (lines starting with `>` and
    the `On <DATE>, <NAME> wrote:` block), since each earlier message has its own
    comment
  - Remove also a `Forwarded message` block, if the original message has its own
    comment
  - Convert an HTML body to plain text, without signature images
- Do not upload attachments
  - List the attachment names at the end of the comment
  - Do not list the inline images of a signature, e.g., `image.png`

## Comment Format

- Start every email comment with the marker line `[gmail:<MESSAGE_ID>]`
  - The marker makes a re-run skip the messages that are already copied
- Use this layout:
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
- Always link to the email thread with its Superhuman link, in the `Link` line of
  a comment and in the task notes
  - `<EMAIL_LINK>` is `https://mail.superhuman.com/<ACCOUNT>/thread/<THREAD_ID>`
    - `<ACCOUNT>`: the mailbox that holds the thread, e.g., `gsaggese@umd.edu`
    - `<THREAD_ID>`: the `thread_id` that Superhuman returns
  - Never use a Gmail link, e.g., `https://mail.google.com/...`
  - The link opens only for the owner of the mailbox, so still copy the email
- A message can be in both mailboxes: copy it only once
- Omit the `Cc` and `Attachments` lines when empty
- Label the parts of a split comment `(1/2)`, `(2/2)`, with the marker on the first
  part only

## Already Copied

- A message is already copied if a comment of the task has one of:
  - Its marker `[gmail:<MESSAGE_ID>]`
  - The same sender, date, and body, since a person can copy an email by hand
- Give an already copied message the outcome `Skip`

# Matching Emails to Tasks

## Outcomes

- Give each message exactly one outcome:
  - **Comment**: the message belongs to an existing task
  - **New task**: the message holds an activity that no task tracks
  - **Skip**: the marker is already in the task comments, or the message is not
    relevant
  - **Decide**: two or more tasks fit, or two or more projects fit
- Do not guess on `Decide`: list the candidates in the plan and let the user choose

## Match to an Existing Task

- Compare the message with these fields of each task:
  - Name
  - Description
  - Assignee
  - Section
- Look for:
  - Same deliverable or topic
  - Sender or recipient is the assignee or a project member
- Completed tasks are candidates too, since a late reply can belong to a closed task
- A strong match is a task with the same deliverable and a related person
  - E.g., an email from a contributor about the draft of a report matches the task
    "Draft report"

## Create a New Task

- Create a task only for a concrete activity in the email:
  - A request
  - A commitment
  - A deadline
  - A decision to execute
  - A meeting to prepare
- Never duplicate a task that exists
  - If a similar task exists, use the outcome `Comment` on it
  - Run `search_tasks` on the topic and the company before you propose a task
- Create one task per activity, not one per email
  - A lead is always its own task: see `## Lead Task`
  - One task can hold several threads, e.g.,
    - A proposal
    - Our internal forward
    - The follow-up of the vendor
  - One contact with two topics gives two tasks
    - Exception: a lead has one task for all its topics: see `## Lead Task`
- "Tasks for the emails for `<PERSON>`" means tasks about the emails of that
  person: the assignee is who must act on our side
- Put in the notes the deadline of the email and the current decision
- Task fields:
  - **Name**: imperative phrase under 80 characters, with no date or time
    - Put the date in the due date, and the time in the notes
    - For a task about a person, follow `## Task Name of a Person`
  - **Notes**: short bullets on what and why, with the `<EMAIL_LINK>`
  - **Sub-tasks**: follow `## Sub-tasks`
  - **Due date**:
    - For a task that tracks an email contact, follow `# Lead Status`
    - Otherwise:
      - Set it only if the email states a date explicitly
      - Follow `## Time to Execute`
  - **Assignee**: only if the email names one project member without ambiguity,
    or the project has only one member, otherwise leave it empty
  - **Section**: the section that holds similar tasks, or the default one
- The email is the first comment of the new task, in the comment format above

## Sub-tasks

- Never track a contact with a sub-task, since every lead is a task: see
  `## Lead Task`
  - A sub-task is always a work task, with no `LeadStatus`
- When there are two or more things to do, create one sub-task per thing
  - Apply it to new and existing tasks
  - Do not write a checklist in the notes
- Do not put a date or a time in the name of a sub-task
  - Put the date only in the due date
  - Put the time of an event in the notes
  - E.g., `Attend Info Session`, not `Attend Info Session (Dec 2, 12-1 PM)`
- Give each sub-task a due date:
  - An event, a deadline, or a dependency: follow `## Time to Execute`
  - Otherwise: the sub-task gets the due date of its parent task, as below
- The parent task takes the latest due date of its sub-tasks, since it is done when
  the last sub-task is done
  - Count only the sub-tasks that have a date
  - Exception: keep a due date of the parent that is in the past, also if it is
    earlier than that date: never move it forward, see `## Late Tasks`
- A parent task with a due date gives the same due date to each of its sub-tasks
  that has none
  - Give the date that the parent has after the rule above
  - Do it also if the sub-task exists already
  - Give also a date in the past, since it shows that the task is late: see
    `## Late Tasks`
  - If the parent task has no date, and none of its sub-tasks has one, take the
    date of the nearest task above it
  - If no task above it has a date, use today
  - The parent task then takes the same date as its sub-tasks
- Invariant: every open sub-task has a due date, and the due date of a parent task is the latest due date of its open sub-tasks,
  except for a late parent task
- Order of the dates:
  - From the deepest level up, set each parent task from its sub-tasks that have a
    date
  - Then, from the top level down, give the date of each parent task to its
    sub-tasks that have none
- Assign each sub-task to the assignee of the parent task, unless the email names
  another person
  - A review sub-task goes to the reviewer: see `# Task Review`

## Task for Several People

- A task for several people holds all the information, and has one sub-task per
  person
  - E.g., each member of a team must review the same tool
- The parent task holds:
  - What to do
  - The links
  - The notes
- Each sub-task has:
  - **Name**: `For <FIRST_NAME>`
    - E.g., `For Jane`
    - Use the full name if two of the people have the same first name
    - `## Task Name of a Person` does not apply, since the person is not a contact
  - **Assignee**: the person
  - **Due date**: as in `## Sub-tasks`
  - **Notes**:
    - What to do, repeated from the parent task in each sub-task, so that the
      person knows it without opening the parent
    - Then a fact that applies to that person alone, if any
- When what to do changes, update the parent task and each open sub-task
- `For` sub-tasks with the same name under different parents are not duplicates
- A report that names a `For` sub-task gives also the name of its parent task

## Task Name of a Person

- Put the company or affiliation of the person in parenthesis after the name:
  `<VERB> <FULL_NAME> (<COMPANY>)`
  - E.g., `Connect with Jane Doe (Acme)`
  - Apply it to tasks and sub-tasks
- Use the short common name of the company, e.g., `MIT`, `KAUST`, `NVIDIA`
- Write a double affiliation as `<A> / <B>`, e.g., `(IMF / Georgetown)`
- Take the company from the first source that gives it:
  - The contact sheet (`Affiliation` column)
  - The email signature
  - The email domain, except a public one, e.g., `gmail.com`
  - The profile of the person, e.g., on LinkedIn
- Do not guess: if no source gives the company, leave it out and list the task
  under `Needs Decision`
- Do not add it if the name already has the company or the organization, e.g.,
  `Connect with Acme`, `Connect with MIT`

## Lead Task Name

- The name of a lead task about a person is
  `Connect with <FULL_NAME> (<COMPANY>)`
  - Take the company as in `## Task Name of a Person`
  - For an organization, the name is `Connect with <ORGANIZATION>`
- Convert the name of a lead task if it is:
  - A profile URL, e.g., a LinkedIn URL
  - An email address
  - A bare name, e.g., `Jane Doe`
  - Another phrase about one contact, e.g., `Check with Jane from Acme` or
    `Connect to Jane Doe`
- Move all the contact info to the task notes, one line per item:
  ```text
  LinkedIn: <URL>
  Email: <ADDRESS>
  Phone: <NUMBER>
  ```
  - Take it from the old name and from the comments of the task
  - Keep the existing notes, and do not repeat an item that they have
  - Keep also the other facts of the old name, e.g., who suggested the contact
- Take `<FULL_NAME>` from the notes, the comments, or the profile
  - A URL gives the name only if it clearly has the first and the last name
  - Do not guess: without a full name, keep the task name, and list the task
    under `Needs Decision`

## Lead Task

- An **intro email** introduces a person to another person
  - It is sent or received by one of the mailboxes
  - E.g., the subject has `Intro`, or the body says one of:
    - "I want to introduce you to"
    - "meet <NAME>"
    - "connecting you with"
- A **lead** is an external person or organization that we want to contact,
  e.g., the external contact of an intro email
  - Every lead is a top-level task, never a sub-task
  - One lead has one task, also with several threads or topics
    - Write the topics in the task notes
  - An organization and each of its people are separate leads
    - Group their tasks with a section, not with sub-tasks
- Match a lead to a task by email address, then by name, then by affiliation
  - If two or more tasks fit, the outcome is `Decide`
- For a new lead task:
  - **Name**: follow `## Lead Task Name`
  - **Notes**: who made the intro, on what date, and why, with the
    `<EMAIL_LINK>`
  - **Section**: the section that holds similar leads, or the default one
  - **Assignee**: propose the person on our side who must act next
    - This replaces the assignee rule of `## Create a New Task`
    - If it is not clear, list the lead under `Needs Decision`
- If an existing lead task has another assignee, keep it and put the change under
  `Suggested Field Changes`
- Set the `LeadStatus`, the due date, and the `TODO:` comment as in
  `# Lead Status`

## Changes to Existing Tasks

- Do not change the name or assignee of an existing task
  - Exception: add a missing company, as in `## Task Name of a Person`
    - Put the change under `Suggested Field Changes`
  - Exception: convert the name of a lead task, as in `## Lead Task Name`
    - Put the change under `Suggested Field Changes`
- A change that an email suggests is a suggestion, not an action
  - Apply it only if the user approves it explicitly
- Change the status and the due date only as described in `# Lead Status` and
  `## Sub-tasks`

# Task Types

- Every task has one of two types:
  - **Lead task**: it tracks contact with a person or an organization outside the
    team
    - It is never a sub-task
    - E.g., `Connect with <NAME>`, an intro email, a profile URL of a person
    - It has a `LeadStatus` and no `Status`
  - **Work task**: every other task
    - E.g., write a document, fix a tool, read a book, ask a teammate about our
      work
    - It has no `LeadStatus`, and only `Status` tracks its progress
- A campaign on many unnamed people is a work task
  - E.g., `Connect on LinkedIn with the people of <ORG>`
- A sub-task is always a work task
  - E.g., `Prepare the slides` under a lead task
- If the type is not clear, list the task under `Needs Decision`

# Work Status

- Set the `Status` field of each work task and sub-task
  - Empty: not started
  - `InProgress`: someone works on it
  - `Blocked`: it waits for something, which the notes name
  - `Done`: the task is completed
- Set `InProgress` or `Blocked` only with evidence, e.g., a comment, a note, or the
  user
  - A due date is not evidence
- A completed work task has `Done`
  - An open task with `Done` goes under `Needs Decision`
- A parent work task with no status takes the first of `InProgress` and `Blocked`
  that one of its open sub-tasks has
- The status does not set the due date: see `## Time to Execute` and `## Sub-tasks`
- Every board has a `Status` field
  - If a board has no `Status` field, propose to add it in the plan
- A board has a `LeadStatus` field only if it has lead tasks, e.g., `Startup_leads`
  - Do not propose to add `LeadStatus` to a board with no lead tasks

# Lead Status

- Set the `LeadStatus` field of each lead task, as in `# Task Types`
- Use the exact option names of the Asana field
  - Read the option GIDs with `get_project` at every run
  - If the field misses an option of `## Lead Statuses`, stop and ask the user to
    add it
- Check both mailboxes and both calendars before you set a status
  - See `## Meeting Check`

## Lead Statuses

- The options, in the order of the pipeline:
  - `01.Not_contacted`: nothing reached the contact
    - E.g., we look for an address, we wait for an intro, our draft is not sent,
      our email bounced
  - `02.Wait_1st_contact`: we wrote, and the contact never replied
    - Also after a follow-up, or if we asked for a meeting
    - An auto-reply is not a reply
  - `03.In_conversation`: the contact replied, and it is our turn
  - `04.Awaiting_reply`: the contact replied, and it is their turn
  - `05.Meeting_being_arranged`: the contact replied, and a meeting is under
    discussion with no date and time yet
  - `06.Meeting_confirmed`: a meeting has a date and time, and has not happened yet
    - E.g., a calendar event, a calendar invite, a booking
  - `07.Keeping_in_touch`: the exchange or the meeting is done, and nobody owes an
    answer or an action
  - `08.Not_pursuing`: the user decided to drop the contact
- `03.In_conversation` and `04.Awaiting_reply` alternate, and a contact can skip
  options
- The number of an option is its place in the pipeline, not its precedence
- Use the first option that matches:
  - `08.Not_pursuing`
  - `06.Meeting_confirmed`
  - `01.Not_contacted`
  - `02.Wait_1st_contact`
  - `05.Meeting_being_arranged`
  - `07.Keeping_in_touch`
  - `03.In_conversation`
  - `04.Awaiting_reply`
- A message on another channel counts, e.g., on LinkedIn, if the task records it
- If no option matches, list the task under `Needs Decision`
## Not Pursuing

- Set `08.Not_pursuing` only when the user says so
  - Never infer it, e.g., from no reply
  - Keep it until the user changes it
- The task stays open: do not complete it
  - It has no due date and gets no `TODO:` comment
- A new message from the contact goes under `Needs Decision`

## Our Turn

- It is our turn when we must do something next, e.g.,
  - Reply to a message
  - Send meeting times
  - Read a document
  - Find a new address after a bounce
  - Prepare a confirmed meeting
- It is always our turn with `01.Not_contacted` and `03.In_conversation`
- It is never our turn with `08.Not_pursuing`

## Meeting Check

- Read the calendars in `my_info.md` `## Calendars`
  - Use only the read tools
  - Never do these actions on an event:
    - Create
    - Change
    - Delete
    - Answer
- Read the events from 7 days before today to at least 60 days after today
- Match an event to a contact by attendee email, then by name or organization in
  the title
- A future event with the contact means `06.Meeting_confirmed`, also when it is our
  turn
- A past event does not give `06.Meeting_confirmed`: apply the other options, e.g.,
  `07.Keeping_in_touch`, and report the event
- Report each calendar that you cannot read

## Due Date

- `08.Not_pursuing`: no due date, so remove it
- If it is our turn: today
  - Write a later hard deadline in the task notes, as in `## Time to Execute`
- Otherwise set it from the status:
  - `02.Wait_1st_contact`, `04.Awaiting_reply`, `05.Meeting_being_arranged`: 7
    calendar days after we sent the last email
    - 3 calendar days if that email is an intro
    - If the user gives another interval, use it
    - If that date is in the past, use it, since the task is late: see
      `## Late Tasks`
  - `06.Meeting_confirmed`: the date of the meeting
  - `07.Keeping_in_touch`: 6 months after the last contact, i.e., the later of the
    last message and the last meeting
- A parent task takes the latest due date of its sub-tasks, as in `## Sub-tasks`
- Put each status and due date change in the plan under `Suggested Field Changes`
  - Show:
    - The old value
    - The new value
    - The reason

## Late Tasks

- A due date in the past shows that the task is late, and we want to track it
- Never move a due date in the past forward, e.g., to today
  - Keep it, also if a status or another rule gives a later date
  - Change it only to an earlier date, e.g., the latest due date of the sub-tasks,
    if it is earlier
  - Exception: a change to `07.Keeping_in_touch` or `08.Not_pursuing` applies
    `## Due Date`, since the task is no longer late
- Never replace a date from the rules of this file that is in the past with today:
  use the date
- Do not report a due date in the past as a violation

## Time to Execute

- The due date is the day to do the work, not the last possible day
- Set the due date so that there is time to execute the task
  - A deadline to submit a document, e.g., an application or a proposal: 7 days
    before the deadline
  - Any other deadline, e.g., a registration or an RSVP: 2 days before the
    deadline
  - An event that we attend: the date of the event
  - Preparation for an event: before the date of the event
  - A thing that needs an event or another task first: after it, with time to do
    the work
- If the date from these rules is in the past, use it, since the task is late: see
  `## Late Tasks`
- Write the hard deadline in the task notes as `Deadline: <YYYY-MM-DD>`
- Apply these rules to tasks and sub-tasks, also without an email contact

## TODO Comment

- Add a comment to each task with a `LeadStatus` where it is our
  turn, as in `## Our Turn`, that says what we must do: `TODO: <ACTION>`
  - E.g., `TODO: Send Jane Doe days and times for a Zoom next week`
  - Start with a verb, and name the person
  - Add the deadline, if there is one
  - Write one `TODO:` line per action, all in the same comment
- Put it on the lead task, also if the task has sub-tasks
- Read the task comments first: do not add the same `TODO:` twice
- If the action changes, add a new `TODO:` comment, do not edit the old one
- Put the `TODO:` text in the plan, next to the status change
- Add it after the email comments, so that it is the latest comment

# Task Review

- When the work of a task is done, create sub-tasks to review it
- The person who does the work must make sure that others review it
- Do not complete a task until all its review sub-tasks are complete
- Create one review sub-task per reviewer, also if there is only one reviewer
  - **Name**: `Review <DELIVERABLE>`
  - **Assignee**: the reviewer, not the person who did the work
  - **Notes**: the link to the output
- Do not guess the reviewer: if no source names one, list the task under
  `Needs Decision`

# Completed Tasks

- Invariant: all the sub-tasks of a completed task are completed, at every level
- Do not complete a task that has an open sub-task
- To check a completed task or sub-task with `num_subtasks` above 0, read its
  sub-tasks with `get_task`, and check their `completed` field
- Do not fix a violation without a decision of the user, since the work of the
  sub-task can be not done
- List each open sub-task of a completed task under `Needs Decision`, with the
  links of both, and these options:
  - Complete the sub-task
  - Reopen the completed task

# Questions to the User

- Apply this section to a skill that points to it
- Do not use `AskUserQuestion`
- In a question with options, print one numbered option per line
  - Accept the number or the name of an option as the reply
- End the turn to wait for the reply

# Plan Before Change

## Plan Content

- Write every change to Asana in a plan before it happens
- Follow `## Plan Format` and the template `.claude/templates/asana_plan.template.md`
- Name the file `asana.<ACTION>.<INPUT_REF>.md`, in the current dir
  - `<INPUT_REF>` comes from the input of the action, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`
  - Without an input, the name is `asana.<ACTION>.md`
  - If the file has `Status: pending approval`, ask the user before you replace it
- If the user asks for a proposal, write the plan and stop
- Write the Asana URL of every task to update as the first nested bullet of its
  item, as in `### Field Change Format`
  - Use the `permalink_url` field of the task when available
  - Otherwise use `https://app.asana.com/0/<PROJECT_GID>/<TASK_GID>`
- Keep the plan short
  - One bullet per action
  - Never paste an email body in the plan
- Put a suggested change to an existing task under `Suggested Field Changes`
- Put a message with outcome `Decide` under `Needs Decision`

## Plan Format

- Use this format to add or modify tasks, also in a plan that does not come from
  emails
- Use these sections in this order, and omit the empty ones:
  - `## Comments on Existing Tasks`
  - `## New Tasks`
  - `## Suggested Field Changes`
  - `## Skipped`
  - `## Needs Decision`
- Each item to apply starts with a checkbox `- [ ]`

### New Task Format

- The first line is the task name
- Write the fields in this order:
  - **Section**: section of the board
  - **LeadStatus** or **Status**: the field of the task type, as in `# Task Types`,
    with one of its options or `none`
  - **Due**: `<YYYY-MM-DD>` or `none`
  - **Assignee**: full name or `none`
    - If it is a suggestion, add ``(see `Needs Decision`)``
  - **Source**: the email or the thread of the task, if there is one
  - **Notes**: one bullet per fact, with the links to the documents
  - **Sub-tasks**: only for two or more things to do or for several people (see
    `## Task for Several People`), never for contacts
  - **Comment**: the `TODO:` text, only for a task where it is our turn
- A sub-task is a bullet `<NAME> (due <YYYY-MM-DD>)`
  - The nested bullets are its notes
  - A nested bullet ``Comment: `TODO: <ACTION>` `` is posted as a comment, and is
    not part of the notes
  - Write the assignee only if it differs from the one of the parent task

### Field Change Format

- Write one item per task, with the name of the task, then the URL of the task and
  the change as nested bullets
  ```markdown
  - [ ] <TASK_NAME>
    - <TASK_URL>
    - <FIELD> <OLD> -> <NEW>, since <REASON>
  ```
- Write the URL as plain text, not as a markdown link
- For two or more changes to one task, write one nested bullet per change
- To add sub-tasks, write `add <N> sub-tasks`, then the sub-tasks in the format
  of `### New Task Format`
- Write a new `TODO:` as a nested bullet ``Comment: `TODO: <ACTION>` ``
- To add lines to the notes, write one nested bullet ``notes add `<LINE>` `` per
  line

### Example

```markdown
## New Tasks

- [ ] Fill the meeting notes before and after each external meeting
  - **Section**: Company
  - **Status**: `none`
  - **Due**: 2026-12-05
  - **Assignee**: Jane Doe (see `Needs Decision`)
  - **Notes**:
    - The goal of a meeting is to learn something
    - Write the goal and the questions before, and what we learned after, in the
      tab [External Meetings](<DOC_URL>)
  - **Sub-tasks**:
    - Fill the meeting notes for John Smith (Acme) (due 2026-12-05)
      - Fill the goal, the outcome, and the next steps with owner and Asana task
      - Comment: `TODO: Fill the meeting notes for the meeting with John Smith
        (Acme)`
    - Document the meeting notes steps in the SOP (due 2026-12-08)

## Suggested Field Changes

- [ ] Sign up for the conference
  - <TASK_URL>
  - due 2026-12-20 -> 2026-12-05, since the new tasks depend on it
```

## Approval Gate

- Until the user approves the plan, do not call an Asana write tool, e.g.,
  - `add_comment`
  - `create_tasks`
  - `update_tasks`
- The user can edit the plan before approving
  - The plan at the time of approval is the only source of actions
  - Skip an item that the user deleted or left out
- Before you apply the plan:
  - Read the plan file again
  - Search for new emails, and list the tasks again to avoid duplicates
- A decision that the user gives with the approval goes in the task notes
- Add the comments of one task one at a time, to keep the order
- After you apply the plan, tick the items and add the task links

## Apply Order

- For each task, write in this order:
  - Create the task, if it is new
  - Create its sub-tasks, in plan order
  - Add the email comments, oldest first
  - Set the fields of the task and of its parent task
  - Add the other comments, with the `TODO:` comment last
- Create the new tasks of a plan before the comments that link to them

## Privacy

- The plan and the emails contain private data
  - Keep the plan out of commits, also if `.gitignore` does not exclude it
  - Copy emails only to the Asana project that matches them
- Follow also the privacy limits of `my_info.md`

# Checks

- Apply to every skill that reads emails or writes to Asana
- [ ] No Asana write call happened before the approval
- [ ] No email was sent, labeled, archived, or trashed, and no draft was created
      unless the user asked for it
- [ ] Every copied email starts with the marker `[gmail:<MESSAGE_ID>]`
- [ ] A second run adds no duplicate task, sub-task, or comment
- [ ] The plan file is not committed
