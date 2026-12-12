import json
import os
import re
import sys
from pathlib import Path

POS_TAGS = {
    "noun": "n",
    "verb": "v",
    "adjective": "adj",
    "adverb": "adv",
    "pronoun": "prn",
    "preposition": "pr",
}

GENDER_TAGS = {
    "masculine": "m",
    "feminine": "f",
}

NO_VALUES = {"", "non renseigné", "not provided", "ulac"}


def extract_field(body: str, labels: list[str]) -> str:
    for label in labels:
        pattern = rf"^- \*\*{re.escape(label)}\*\*\s*(.+)$"
        match = re.search(pattern, body, flags=re.MULTILINE)
        if match:
            value = match.group(1).strip()
            return "" if value.lower() in NO_VALUES else value
    return ""


def has_lemma(lexd_text: str, lemma: str) -> bool:
    target = lemma.casefold()
    for raw in lexd_text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line or "<" not in line:
            continue
        existing = line.split("<", 1)[0].strip().casefold()
        if existing == target:
            return True
    return False


def build_entries(lemma: str, meaning: str, pos: str, gender: str, plural: str) -> list[str]:
    comment = f" # {meaning}" if meaning else ""
    pos_tag = POS_TAGS.get(pos.lower())
    if not pos_tag:
        return [f"# TODO(portal): {lemma} ({pos}) — {meaning}"]

    tags = f"<{pos_tag}>"
    if pos_tag == "n" and gender.lower() in GENDER_TAGS:
        tags += f"<{GENDER_TAGS[gender.lower()]}>"

    if pos_tag == "n":
        lines = [f"{lemma}{tags}<sg>:{lemma}{comment}"]
        if plural:
            lines.append(f"{lemma}{tags}<pl>:{plural}{comment}")
        return lines

    return [f"{lemma}{tags}:{lemma}{comment}"]


def main() -> int:
    event_path = Path(os.environ["GITHUB_EVENT_PATH"])
    event = json.loads(event_path.read_text(encoding="utf-8"))
    issue = event["issue"]
    issue_num = issue["number"]
    body = issue.get("body") or ""

    lemma = extract_field(body, ["Lemme :", "Lemma:", "Alem:"])
    meaning = extract_field(body, ["Meaning / translation (en):", "Meaning / translation:"])
    pos = extract_field(body, ["Part of speech:"])
    gender = extract_field(body, ["Gender:"])
    plural = extract_field(body, ["Plural:"])

    if not lemma or not pos:
        print("Issue does not match portal format; skipping.", file=sys.stderr)
        return 2

    lexd_path = Path("apertium-kab.kab.lexd")
    content = lexd_path.read_text(encoding="utf-8")

    if has_lemma(content, lemma):
        print(f"Lemma '{lemma}' already exists in {lexd_path}.", file=sys.stderr)
        return 3

    entries = build_entries(lemma, meaning, pos, gender, plural)
    addition = f"\n# Portal suggestion (#{issue_num})\n" + "\n".join(entries) + "\n"
    lexd_path.write_text(content.rstrip() + "\n" + addition, encoding="utf-8")

    summary_file = os.environ.get("GITHUB_OUTPUT")
    if summary_file:
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(f"lemma={lemma}\n")
            f.write(f"issue_number={issue_num}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
