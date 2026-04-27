# HW5 - Task Intake Organizer Skill

## Skill Name

`task-intake-organizer`

## What this skill does

This skill turns unstructured task-related text into a structured task brief. It can process pasted assignment instructions, professor emails, project messages, Canvas announcements, or meeting follow-up notes.

The skill extracts:

- possible project name
- detected deadline
- current system date
- days remaining until the deadline
- action items
- deliverables
- numeric constraints
- unclear or missing information
- warnings when multiple date candidates are detected

## Why I chose this skill

I chose this skill because students and professionals often receive messy task instructions through emails, announcements, and project messages. A language model can summarize text, but it may miss exact deadlines, required deliverables, numeric constraints, or unclear requirements.

This skill uses a Python script for the deterministic part of the workflow. The script reads the current system date, detects deadline phrases, calculates days remaining, extracts action items and deliverables, and warns the user when multiple date candidates appear.

This makes the skill more reliable than a plain prompt because the script handles date parsing, days-left calculation, and rule-based extraction.

## Folder structure


```text
.agents/
└─ skills/
   └─ task-intake-organizer/
      ├─ SKILL.md
      └─ scripts/
         └─ extract_tasks.py

sample_inputs/
├─ assignment_text.txt
├─ professor_email.txt
├─ multiple_dates.txt
└─ vague_message.txt

README.md
```

## How to use

Run the script directly:

python .agents/skills/task-intake-organizer/scripts/extract_tasks.py sample_inputs/assignment_text.txt

Or use it in Codex:

Use the $task-intake-organizer skill to process sample_inputs/assignment_text.txt. Run the Python script and create a structured task brief.

## Test prompts

### Normal case

Use the $task-intake-organizer skill to process sample_inputs/assignment_text.txt. Run the script and create a structured task brief.

### Edge case: multiple dates

Use the $task-intake-organizer skill to process sample_inputs/multiple_dates.txt. If multiple dates are detected, warn me to manually confirm the final deadline.

### Cautious case

Use the $task-intake-organizer skill to process sample_inputs/vague_message.txt. If the project name or deadline is unclear, do not guess. Mark unclear fields explicitly.

## What the script does

The Python script:

- reads a `.txt` input file
- reads the current system date
- extracts possible project names
- detects explicit dates such as `April 30`
- detects relative deadline phrases such as `due Sunday`
- calculates days remaining when a deadline can be parsed
- extracts action items using action verbs
- extracts deliverables using keyword matching
- extracts numeric constraints using regular expressions
- detects multiple date candidates
- marks unclear fields instead of guessing

## Test results

### Normal case

The script processed `assignment_text.txt` and detected:

- Project: Week 5: Build a Reusable AI Skill
- Current date: 2026-04-27
- Detected deadline: 2026-05-03
- Days remaining: 6
- Confidence: medium
- Deliverables: GitHub repository, README, video link, Python script, SKILL.md, skill folder

This shows the skill can turn a full assignment description into a structured task brief.

### Edge case: multiple dates

The script processed `multiple_dates.txt` and detected:

- Project: AI Workflow Demo
- Date candidates: April 30 and May 5
- Initial parsed deadline: 2026-04-30
- Days remaining: 3
- Warning: multiple date candidates were detected, so the final deadline should be manually confirmed

This shows the skill does not blindly assume that the first detected date is always the final deadline. It surfaces the ambiguity and asks for manual confirmation.

### Cautious case

The script processed `vague_message.txt` and detected:

- Deadline phrase: soon
- Exact deadline: unclear
- Days remaining: unclear
- Missing information: project name and exact deadline should be manually confirmed

This shows the skill can be cautious when the input does not contain enough information. It does not invent a deadline.

## What worked well

The skill works well for structured assignment instructions and emails that include clear action verbs and deadline phrases.

The deadline calculation is useful because the script reads the system date and calculates how many days remain before the deadline.

The multiple-date warning is also useful because many real messages contain more than one date, such as a draft deadline and a final submission deadline.

## Limitations

The script uses rule-based parsing, so it may miss implicit or unusual requirements. It does not fully understand context like a human would.

If the input contains multiple projects or multiple dates, the script surfaces the detected candidates and warns the user to manually confirm the final deadline.

This skill does not complete the task for the user, submit files, or guarantee that every hidden requirement is found. Users should verify important deadlines manually.

## Video link

Add video link here after recording.
