import argparse
import json
import re
from datetime import date, timedelta
from pathlib import Path


ACTION_VERBS = [
    "submit", "create", "write", "include", "record", "upload", "send",
    "complete", "finish", "prepare", "test", "show", "explain", "add",
    "build", "design", "turn in", "deliver", "share", "review"
]

DELIVERABLE_KEYWORDS = [
    "github repository", "repository link", "repo link", "readme", "video link",
    "screen recording", "recording", "demo", "script", "python script",
    "skill folder", "skill.md", "canvas", "report", "presentation",
    "slides", "file", "assignment", "output"
]

MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}

WEEKDAYS = {
    "monday": 0, "mon": 0,
    "tuesday": 1, "tue": 1, "tues": 1,
    "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3, "thurs": 3,
    "friday": 4, "fri": 4,
    "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
}


def split_sentences(text):
    pieces = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in pieces if p.strip()]


def extract_project_names(text):
    candidates = []

    patterns = [
        r"(?:project|assignment|homework|hw)\s*(?:name|title)?\s*[:\-]\s*([A-Za-z0-9][^\n.!?]{3,80})",
        r"(Week\s+\d+[^.!?\n]{0,80})",
        r"(HW\s*\d+[^.!?\n]{0,80})",
        r"(Homework\s*\d+[^.!?\n]{0,80})",
    ]

    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            value = match.group(1).strip(" -:;,.")
            if value and value.lower() not in [c.lower() for c in candidates]:
                candidates.append(value)

    return candidates[:5]


def next_weekday(today, target_weekday):
    days_ahead = target_weekday - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return today + timedelta(days=days_ahead)




def find_date_candidates(text):
    lower = text.lower()
    candidates = []

    # Explicit YYYY-MM-DD or YYYY/MM/DD dates
    for match in re.finditer(r"\b(20\d{2})[-/](\d{1,2})[-/](\d{1,2})\b", lower):
        candidates.append(match.group(0))

    # Month-day dates such as April 30 or May 5, 2026
    month_pattern = r"\b(" + "|".join(MONTHS.keys()) + r")\s+(\d{1,2})(?:,\s*(20\d{2}))?\b"
    for match in re.finditer(month_pattern, lower, flags=re.IGNORECASE):
        candidates.append(match.group(0))

    # Relative weekday deadlines such as due Sunday or by Friday
    weekday_pattern = r"\b(?:due|by|before|deadline(?: is)?|submit(?: by)?)\s+(?:this\s+|next\s+)?(" + "|".join(WEEKDAYS.keys()) + r")\b"
    for match in re.finditer(weekday_pattern, lower, flags=re.IGNORECASE):
        candidates.append(match.group(0))

    # Remove duplicates while keeping order
    unique = []
    for item in candidates:
        if item not in unique:
            unique.append(item)

    return unique



def parse_deadline(text, today):
    lower = text.lower()
    candidates = []

    iso_match = re.search(r"\b(20\d{2})[-/](\d{1,2})[-/](\d{1,2})\b", lower)
    if iso_match:
        year, month, day = map(int, iso_match.groups())
        try:
            d = date(year, month, day)
            candidates.append({
                "raw": iso_match.group(0),
                "date": d.isoformat(),
                "confidence": "high",
                "reason": "Detected explicit YYYY-MM-DD or YYYY/MM/DD date."
            })
        except ValueError:
            pass

    month_pattern = r"\b(" + "|".join(MONTHS.keys()) + r")\s+(\d{1,2})(?:,\s*(20\d{2}))?\b"
    month_match = re.search(month_pattern, lower, flags=re.IGNORECASE)
    if month_match:
        month_name = month_match.group(1).lower()
        day = int(month_match.group(2))
        year = int(month_match.group(3)) if month_match.group(3) else today.year
        try:
            d = date(year, MONTHS[month_name], day)
            if d < today and not month_match.group(3):
                d = date(year + 1, MONTHS[month_name], day)
            candidates.append({
                "raw": month_match.group(0),
                "date": d.isoformat(),
                "confidence": "high",
                "reason": "Detected explicit month-day deadline."
            })
        except ValueError:
            pass

    weekday_pattern = r"\b(?:due|by|before|deadline(?: is)?|submit(?: by)?)\s+(?:this\s+|next\s+)?(" + "|".join(WEEKDAYS.keys()) + r")\b"
    weekday_match = re.search(weekday_pattern, lower, flags=re.IGNORECASE)
    if weekday_match:
        wd = weekday_match.group(1).lower()
        d = next_weekday(today, WEEKDAYS[wd])
        candidates.append({
            "raw": weekday_match.group(0),
            "date": d.isoformat(),
            "confidence": "medium",
            "reason": "Detected relative weekday deadline. Interpreted as the next upcoming weekday."
        })

    vague_patterns = ["soon", "as soon as possible", "asap", "later", "tonight", "tomorrow"]
    vague_found = [v for v in vague_patterns if re.search(r"\b" + re.escape(v) + r"\b", lower)]

    if candidates:
        best = candidates[0]
        deadline_date = date.fromisoformat(best["date"])
        best["days_remaining"] = (deadline_date - today).days
        return best

    if vague_found:
        return {
            "raw": vague_found[0],
            "date": None,
            "confidence": "low",
            "reason": "Only vague deadline language was detected.",
            "days_remaining": None
        }

    return {
        "raw": None,
        "date": None,
        "confidence": "none",
        "reason": "No deadline detected.",
        "days_remaining": None
    }


def extract_action_items(sentences):
    items = []
    for sentence in sentences:
        lower = sentence.lower()
        if any(re.search(r"\b" + re.escape(verb) + r"\b", lower) for verb in ACTION_VERBS):
            cleaned = sentence.strip(" -•")
            if cleaned not in items:
                items.append(cleaned)
    return items[:12]


def extract_deliverables(text):
    lower = text.lower()
    found = []
    for keyword in DELIVERABLE_KEYWORDS:
        if keyword in lower:
            found.append(keyword)
    return sorted(set(found))


def extract_numeric_constraints(text):
    constraints = []

    patterns = [
        r"\b\d+\s*(?:prompts?|files?|pages?|slides?|minutes?|seconds?|words?|cases?|examples?)\b",
        r"\b\d+\s*-\s*\d+\s*(?:second|seconds|minute|minutes|word|words|page|pages)\b",
        r"\bat least\s+\d+\s*(?:prompts?|files?|pages?|slides?|minutes?|seconds?|words?|cases?|examples?)\b",
    ]

    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            value = match.group(0).strip()
            if value.lower() not in [c.lower() for c in constraints]:
                constraints.append(value)

    return constraints


def build_unclear_items(project_names, deadline_info, action_items):
    unclear = []

    if not project_names:
        unclear.append("Project name was not clearly detected.")

    if not deadline_info.get("date"):
        unclear.append("Exact deadline date was not clearly detected.")

    if not action_items:
        unclear.append("No clear action items were detected.")

    if deadline_info.get("confidence") in ["low", "none"]:
        unclear.append("Deadline should be manually confirmed.")

    return unclear


def main():
    parser = argparse.ArgumentParser(description="Extract task information from pasted text or email.")
    parser.add_argument("input_file", help="Path to a .txt file containing task-related text.")
    args = parser.parse_args()

    path = Path(args.input_file)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    text = path.read_text(encoding="utf-8")
    today = date.today()
    sentences = split_sentences(text)

    project_names = extract_project_names(text)
    date_candidates = find_date_candidates(text)
    deadline_info = parse_deadline(text, today)
    action_items = extract_action_items(sentences)
    deliverables = extract_deliverables(text)
    numeric_constraints = extract_numeric_constraints(text)
    unclear_items = build_unclear_items(project_names, deadline_info, action_items)

    warnings = []
    if len(date_candidates) > 1:
        warnings.append(
            "Multiple date candidates detected. Please manually confirm which date is the final deadline."
        )

    result = {
    "input_file": str(path),
    "current_date": today.isoformat(),
    "possible_project_names": project_names,
    "date_candidates": date_candidates,
    "deadline": deadline_info,
    "action_items": action_items,
    "deliverables": deliverables,
    "numeric_constraints": numeric_constraints,
    "unclear_items": unclear_items,
    "warnings": warnings
}

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()