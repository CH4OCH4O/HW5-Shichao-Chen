---
name: task-intake-organizer
description: Extracts project names, deadlines, days remaining, action items, deliverables, numeric constraints, and unclear requirements from pasted text, emails, or assignment instructions. Use when the user wants to turn unstructured task information into a structured to-do brief.
---

# Task Intake Organizer Skill

## Purpose

Use this skill to turn unstructured task-related text into a structured task brief. The input may be a pasted email, assignment description, project message, Canvas announcement, or meeting follow-up.

The skill uses a Python script for deterministic extraction. The model should use the script output as the factual basis for the final task brief.

## When to use this skill

Use this skill when the user asks to:

- extract action items from pasted text
- organize an email into a to-do list
- identify a project name, deadline, deliverables, or missing requirements
- calculate how many days remain before a deadline
- turn assignment instructions into a structured task plan

## When not to use this skill

Do not use this skill to:

- complete the assignment itself
- submit work automatically
- guess missing deadlines or project names
- provide legal, medical, or financial advice
- process very long documents that require full document review
- claim that the extracted information is complete without user verification

## Expected input

A path to a `.txt` file containing task-related text.

Example:

sample_inputs/assignment_text.txt

## Deterministic script

Run the Python script:

python .agents/skills/task-intake-organizer/scripts/extract_tasks.py sample_inputs/assignment_text.txt

The script performs the deterministic part of the workflow:

- reads the current system date
- extracts possible project names
- detects dates and deadline phrases
- calculates days remaining when a concrete deadline can be parsed
- extracts action items based on action verbs
- extracts deliverables based on deliverable keywords
- extracts numeric constraints such as "3 prompts" or "45-90 second video"
- marks unclear fields instead of guessing
- warns the user when multiple date candidates are detected

## Agent instructions

After running the script:

1. Read the JSON output from the script.
2. Create a clear task brief for the user.
3. Include the project name if detected.
4. Include the current date, deadline, and days remaining.
5. List required action items.
6. List required deliverables.
7. List numeric constraints.
8. Clearly mark unclear or missing information.
9. If multiple date candidates are detected, warn the user to manually confirm the final deadline.
10. Do not invent missing deadlines or requirements.
11. Add a short suggested next step.


## Expected output format

Return the final answer in this format:

# Task Brief

## Project
...

## Deadline
- Current date:
- Detected deadline:
- Days remaining:
- Confidence:

## Required Action Items
1. ...
2. ...

## Deliverables
- ...

## Numeric Constraints
- ...

## Unclear or Missing Information
- ...

## Suggested Next Step
...

## Limitations

This skill extracts likely task information using rule-based parsing. It may miss implicit requirements or context that is not written in the input text. If the input contains multiple projects or multiple dates, the script surfaces the detected candidates and warns the user to manually confirm the final deadline. The user should verify all deadlines and requirements before relying on the result.