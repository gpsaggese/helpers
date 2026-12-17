- Conventions for the content and the layout of a venture capital (VC) pitch deck
- These rules override `.claude/skills/slides.rules.md` for sections, `Roadmap`,
  `Summary`, and `References`
- Follow the template `.claude/templates/vc_pitch_slides.template.md`
- Create a deck with `.claude/skills/vc_pitch.write_slides/SKILL.md`

# Deck Conventions

## Metadata Block
- Start the file with this block, in this order
  ```
  // type=UMD_slides
  // course_title=<ROUND> Investment
  // lesson_title=<COMPANY>: <TAGLINE>
  // Authors=<FOUNDERS>
  // logo=<LOGO_PATH>
  // slides_engine=typst
  ```
  - E.g., `// course_title=Seed Investment` and
    `// lesson_title=NewCo: Month-end close in 2 days`
  - Escape a placeholder in `course_title` and `lesson_title`, e.g.,
    `// course_title=\<ROUND\> Investment`
    - Typst reads a bare `<ROUND>` as a label and drops it
  - Always set `Authors`. The `UMD_slides` default prints
    `Instructor: Dr. GP Saggese` on the title slide
    - List founders in the order the user gives, e.g.,
      `// Authors=Alice, Bob, Carol`
    - If the user gives no order, list operating founders first, then the
      chairman and part-time founders
    - If founders are unknown, write `// Authors=<FOUNDERS>`, unescaped, with no
      TODO comment
  - Always set `logo` (see `## Add Logo` of the skill)
- Follow `.claude/skills/slides.rules.md` `## First Slide`

## Deck Structure
- Use no `#` and no `##` header. Each header adds a "Table of Content" page, which
  makes the deck read as a lecture
- Place the slides in this order, skipping those not selected
  - `* Elevator Pitch`: the one-slide summary of the company
  - Problem slide
  - Solution slide: includes the product and how it works
  - Traction slide
  - Market slide
  - Competition slide
  - Why now and moat slide
  - Objection slide
  - Business model slide: includes the financials
  - Go-to-market slide
  - Team slide
  - Ask slide: ends with the reasons to invest
  - `* Sources`: last slide, only if the deck cites a source
- Do not add `* Roadmap`, `* Summary`, or `* References`. Use the fixed slides
  `* Elevator Pitch` and `* Sources` instead
- Follow the slide order and the content of each slide in the template
  `.claude/templates/vc_pitch_slides.template.md`
- Keep the Traction slide right after the Solution slide, even when the input has
  only a prototype or pilots
- Group the slides in 5 acts, so that each act answers one investor doubt
  - Hook: `* Elevator Pitch`, Problem, Solution
  - Proof: Traction
  - Opportunity: Market, Competition, Why now and moat
  - Engine: Objection, Business model, Go-to-market
  - People and plan: Team, Ask

## Slide Titles
- Use the heading of each template slide as the slide title
  - Copy the heading text from `.claude/templates/vc_pitch_slides.template.md`,
    without the `#` and without the number
  - Do not reword the title and do not write a headline that states a claim
  - The objection slide is the only exception (see `## Objection Slide`)
- Use these titles, in this order, skipping the slides not selected
  ```markdown
  * Elevator Pitch
  * Problem
  * Solution and Product
  * Traction
  * Market Size
  * Competition
  * Why Now, Moat, and IP
  * <Claim>, Not <Objection>
  * Business Model and Financials
  * Go-to-Market (GTM) Strategy
  * Team
  * The Ask
  * Sources
  ```
  - `Sources` is the only title that is not in the template
- Put the key number of the slide in its first lead-in, since the title carries
  none
- **Bad** (a headline, a different title than the template)
  ```markdown
  * Outbound Burns Time, Money, and Domains
  * A \<TAM\> Market, Sized Bottom-Up
  ```
- **Good** (the template title)
  ```markdown
  * Problem
  * Market Size
  ```

## Pitch Style
- Start every top-level bullet with an `@...@` lead-in of 1-5 words and a colon,
  per `.claude/skills/slides.rules.md` `## Use Tags for Slide Sections`
  - Do not use `**...**` for the lead-in
  - Put the number in the lead-in when the bullet has one, e.g.,
    `@TAM \$\<TAM\> a year@:`
  - Write a pitch phrase, not a lecture tag (e.g., not `@Definition@`,
    `@Fact@`, `@Naive Solution@`)
  - Separate top-level bullets with a blank line
- Start a sub-bullet that carries a number or a named item with a bold lead-in
  and a colon, e.g., `**0.45% reply rate**:`
- Use an inline `@phrase@` at most twice per slide, to stress the key idea of a
  bullet
- Do not use lecture tags: `@Definition@`, `@Fact@`, `@Naive Solution@`,
  `@Example@`
- Use plain English: no formal definitions, no `\triangleq`, no symbols bound to
  quoted meanings
  - Use `$\times$` for a product in a sizing or cost line
- Write about customers in the third person, and name the company
- **Bad** (lecture tag vocabulary)
  ```markdown
  - @Fact@: the hit rate of cold outreach is often below 1%
  ```
- **Bad** (bold lead-in instead of `@...@`)
  ```markdown
  - **Under 1% hit rate**: hundreds of cold emails yield a handful of replies
  ```
- **Good** (pitch style: a label lead-in, then bold numbers in sub-bullets)
  ```markdown
  - Getting meetings is a @numbers game@ with a very @low success rate@
    - **Under 1% reply rate**: hundreds of cold emails yield a handful of
      replies
  ```
- **Good** (pitch style: `@...@` lead-in that carries the number)
  ```markdown
  - @Under 1% hit rate@: hundreds of cold emails yield a handful of replies
  ```
- Use these lead-ins per slide
  - `* Elevator Pitch`: `@Problem@` with 2-3 example personas as sub-bullets,
    `@Solution@` with 3 verbs as sub-bullets, `@Model@`, `@Edge@`, plus
    `@Traction@` when the deck has no Traction slide
  - Problem slide: `@Problem@` with one `E.g.,` persona, then one group bullet
    with one bold sub-bullet per quantified pain (rate, time, skill, risk, cost)
  - Solution slide: `@Today@` (how customers cope) at full width, then
    `@With <COMPANY>@` as 3 numbered steps `1) 2) 3)` beside the diagram, then
    `@Advantages@` with at most 4 bold benefits (e.g., **Pay on outcome**)
  - Traction slide: `@Commercial@` first when the input has it, else the
    strongest usage signal (e.g., `@Prototype@`), then `@Observed funnel@`,
    `@Paid pilots@`, and `@Product@` with the launch date
  - Market slide: `@TAM ...@`, `@SAM ...@`, `@SOM ...@`, plus `@Cross-check@`
    when the input has a top-down figure
  - Competition slide: the table, then `@<COMPANY>'s position@` with a price
    comparison and the competitor price sources as sub-bullets
  - Why now and moat slide: `@Why now@` with one dated trend per sub-bullet, then
    `@<COMPANY>'s edge@` with 3 numbered advantages
  - Objection slide: `@<Claim>@`, `@Not <Objection>@`, the table, then `@Result@`
  - Business model slide: `@Pricing@`, the cost sensitivity table, the unit
    economics table, `@Cost driver@`, then `@Assumptions@` and `@Revenue path@`
  - Go-to-market slide: `@Beachhead@`, then one lead-in per phase (e.g.,
    `@Months 0-12@`)
  - Team slide: the founder name in bold, then the role and one credential, then
    `@First hires and advisors@`
  - Ask slide: `@The round@`, `@Milestones@`, `@Use of funds@` (table), then
    `@Why invest@` with 3 sub-bullets, one reason each, each backed by a slide

## Placeholders and Special Characters
- Escape a placeholder in slide text as `\<PLACEHOLDER\>`. Pandoc drops a bare
  `<PLACEHOLDER>` as raw HTML, and Typst reads it as a label, so it vanishes from
  the PDF
- Keep a bare `<PLACEHOLDER>` in these places
  - `//` comments, including `// Authors=`
  - Typst string cells, e.g., `("NewCo", "<MODEL>")`
  - Graphviz plain labels, e.g., `label="SOM: $<SOM>"`
  - Graphviz HTML-like labels need `&lt;PLACEHOLDER&gt;`
- Write a dollar sign in slide text as `\$`, so pandoc never reads it as math
- **Bad** (the placeholder vanishes and `$` can open math)
  ```markdown
  - @Pricing@: $<PRICE> per meeting
  ```
- **Good**
  ```markdown
  - @Pricing@: \$\<PRICE\> per meeting
  ```

## Elevator Pitch
- Summarize the company in 4-5 bullets: problem, solution, model, edge
- Give 2-3 example personas who feel the problem, in italics, one per sub-bullet
- Write the solution as 3 verbs, one per sub-bullet (e.g., find, run, book)
- **Good**
  ```markdown
  * Elevator Pitch

  - @Problem@: \<CUSTOMER_TYPE\> need \<OUTCOME\> and cannot get it:
    - Customers: _\<PERSONA_1\>_
    - Investors: _\<PERSONA_2\>_

  - @Model@: \$\<PRICE\> per \<UNIT\>, sold in packs of \<N\>
  ```

## Problem and Solution
- Show one problem
  - Name the customer persona that feels the pain, as an `E.g.,` sub-bullet
  - Quantify the pain in rate, hours, dollars, or risk, with one bold sub-bullet
    each and a source
  - Do not mention the product on the problem slide
- Show the solution as a customer outcome, not a feature list
  - Contrast `@Today@` with `@With <COMPANY>@` to show why current tools fail
  - Write `@With <COMPANY>@` as 3 numbered steps, each with an `E.g.,` sub-bullet,
    in the 60% column beside the product diagram
  - Add at most 4 advantages under `@Advantages@`, below the columns
- **Bad** (product on the problem slide, no number, no persona)
  ```markdown
  * Problem

  - @Problem@: finance is hard and our AI platform makes it easy
  ```
- **Good** (one pain, one persona, numbers in the lead-ins)
  ```markdown
  * Problem

  - @Problem@: mid-size finance teams lose days to the month-end close
    - E.g., a \<SIZE\> company closes the books in \<DAYS\> days each month

  - Closing the books is @manual work@
    - **\<HOURS\> analyst hours**: go to manual reconciliation in each close
  ```

## Addressable Market
- Size TAM, SAM, and SOM, each in one bullet with the figure in the label
  - **TAM**: yearly revenue if every potential customer buys
  - **SAM**: the part of TAM reachable with the current product, region, and channel
  - **SOM**: the revenue captured within a stated number of years
- Use a bottom-up calculation as the main estimate. Top-down figures (analyst
  reports) are allowed only as a cross-check
  - Investors reject "we only need 1% of a huge market"
- Write the calculation as plain arithmetic: customers $\times$ units $\times$ price
- State the currency, the time unit (per year), and the year of each figure
- Attach a source to every number in the slide text, and list it on `* Sources`
- Put the bullets in the 65% column and the nested diagram in the 35% column
- **Bad** (top-down, no source, no SAM or SOM)
  ```markdown
  - @Huge market@: the global logistics software market is worth \$50B

  - @1% share@: is enough to reach \$500M
  ```
- **Good** (bottom-up, plain arithmetic, missing facts shown as placeholders)
  ```markdown
  * Market Size

  - @TAM \$\<TAM\> a year@: \<N\> \<CUSTOMER_TYPE\> in \<REGION\> $\times$
    \$\<ACV\> a year each

  - @SAM \$\<SAM\> a year@: \<N_REACH\> customers reachable with today's
    product and channel

  - @SOM \$\<SOM\> in \<YEARS\> years@: \<SHARE\>% of SAM, starting from the
    beachhead
  ```

## Competition
- Show 3-5 real alternatives, including the status quo (spreadsheets, in-house
  tools, manual work), with their prices when known
- Never claim "no competitors"
- Use a `styled-table` with `bold-first-col: true`
  - Put the table at the top level of the slide, with no bullet above it
  - Either compare options on 2-4 columns that matter to the customer, with the
    company in the last row
  - Or place the options in a 2x2 grid on the business model (e.g., who does the
    work, who bears the outcome risk), with the company in one cell
- Follow the table with one `@<COMPANY>'s position@` bullet, with a price
  comparison and the competitor price sources as sub-bullets
- **Bad** (no competitors)
  ```markdown
  - @Competition@: \<COMPANY\> has no direct competitors
  ```
- **Good**
  ````markdown
  ```{=typst}
  #styled-table(
    headers: ("Who does the work", "Customer bears risk", "Vendor bears risk"),
    rows: (
      ("Customer", "Spreadsheets, <TOOL_1>, <TOOL_2>", "None"),
      ("Vendor", "<AGENCY>, $<PRICE_1> a month", "<COMPANY>, $<PRICE> per <UNIT>"),
    ),
    col-widths: (1fr, 2fr, 2fr),
    bold-first-col: true,
    width: 100%,
  )
  ```

  - @\<COMPANY\>'s position@: \<COMPANY\> underwrites outcomes
    - A customer pays \$\<PRICE\> per \<UNIT\> vs. \$\<ALT_PRICE\> in-house
  ````

## Why Now and Moat
- `@Why now@`: 2-3 trends that opened the market, one per sub-bullet, each dated
  and sourced
- `@<COMPANY>'s edge@`: 3 numbered advantages that reinforce each other, each
  with a bold lead-in
  - Each advantage is durable: data, technology, process, distribution, or IP
  - Tie at least one advantage to a number from the business model slide

## Objection Slide
- Add it only when `<NUM_SLIDES>` is 12
- Answer the main investor objection to the product (e.g., "AI spam", "a
  feature, not a company")
- Title the slide `<Claim>, Not <Objection>`, e.g.,
  `* Multi-Channel Outreach, Not AI Spam`
  - This is the only title that states a claim
- `@<Claim>@`: how the product works, in 1-2 sub-bullets
- `@Not <Objection>@`: why the incentives of the company differ from the
  objection
- A `styled-table` with columns `Side`, `Win`, `What enforces it`, one row per
  side (e.g., prospect, customer, company)
- `@Result@`: the effect on the business, in one bullet

## Business Model, Traction, Team, Ask
- **Business model**: state who pays, for what, how much, and how often
  - Use 55/45 columns
  - Left column: `@Pricing@` with the definition of the billable unit and the
    cost of the in-house alternative as sub-bullets, then a cost sensitivity
    `styled-table` with the cases `Plan`, `Downside`, `Break-even`, and an
    industry benchmark
  - Right column: a one-row unit economics `styled-table` (price, cost, gross
    margin, LTV to CAC), then `@Cost driver@` with the cost formula in plain
    English and the observed value
    - E.g., `cost per meeting = cost per prospect $\times$ prospects per meeting`
  - Below the columns: `@Assumptions@` (price per customer a year, CAC, price
    trend), then `@Revenue path@` with the ARR at each year end for 3 years, on
    one line
  - Flag each missing value
- **Traction**: lead with commercial metrics (revenue, paying customers, letters of
  intent), each with a value and date, e.g., `\<N\> customers as of \<MONTH_YEAR\>`
  - If there is no commercial traction, lead with the strongest usage signal
    (prototype usage, pilots, letters of intent, waitlist size) and flag it
  - Show the observed funnel when the product has one
  - End with the launch date of the production product
- **Team**: one bullet per founder, with the name in bold, a role, and one
  verifiable credential related to the problem
  - End with `@First hires and advisors@`
- **Ask**: use 60/40 columns
  - Left column: `@The round@` with the amount `<ASK>`, the round, the runway in
    months, and the net burn a month, then `@Milestones@` as a numbered list of
    2-3 milestones, ending with the one that justifies the next round
  - Right column: `@Use of funds@` as a `styled-table` with columns `Area`,
    `Share`, `Amount`, with shares summing to 100%
- **Why invest**: close the Ask slide, below the columns, with 3 reasons, each
  backed by a slide of the deck

## Sources Slide
- Shrink the text and use 50/50 columns, so all sources fit on one page
  ````markdown
  * Sources

  ```{=typst}
  #set text(size: 0.7em)
  ```

  ::: columns
  :::: {.column width=50%}
  - **\<PUBLISHER\>**: _"\<TITLE\>"_ (\<YEAR\>), \<URL\>
  ::::
  :::: {.column width=50%}
  - ...
  ::::
  :::
  ````

## Claims and Style
- Use measurable statements
  - **Bad**: `a revolutionary, best-in-class platform`
  - **Good**: `cuts reconciliation time from <X> hours to <Y> hours`
- Do not use hype words (revolutionary, disruptive, game-changing, world-class,
  best-in-class, cutting-edge)
- Name the company, not "it" or "we", in the problem and solution bullets
- Cite a source in the slide text for every external number, and list it in
  `* Sources`
  - Format each entry as in `.claude/skills/slides.rules.md` `## References Slide`
    and `.claude/skills/references.rules.md`
  - Verify each source exists before listing it
  - If a source cannot be verified, add ` ???` after its link and a TODO comment

## Slide Pitfalls
- Avoid these defects, on top of the ones in the sections above
  - `* Elevator Pitch`: a vague mission statement instead of customer, pain, and
    outcome
  - Solution slide: a feature list, roadmap items shown as shipped, or a dense
    architecture diagram
  - Traction slide: vanity metrics (downloads, page views) with no link to
    revenue, and future milestones, which belong on the Ask slide
  - Market slide: generic statements (e.g., "AI is growing fast")
  - Why now and moat slide: undated trends, or an edge that any competitor can
    copy
  - Business model slide: several unproven revenue streams, or a hockey-stick
    revenue path with no assumptions
  - Competition slide: a 2x2 positioning chart where only the company sits in the
    top-right corner
  - Team slide: full CVs and credentials unrelated to the problem
  - Ask slide: an ask with no milestones, or no call to action
