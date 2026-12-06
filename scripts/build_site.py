#!/usr/bin/env python3
"""Build the AWS re/Start lab library and its project documentation."""

from __future__ import annotations

import json
import html
import os
import re
import shutil
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = ROOT / "site"
DIST = ROOT / "dist"
BUILD_MARKER = ROOT / ".cloud-showcase-build.json"
MANIFEST_PATH = DOCS / "labs-manifest.json"
SITE_MANIFEST_PATH = SITE / "data" / "labs-manifest.js"

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
INSTRUCTION_SUFFIXES = {".txt"}
IGNORED_ROOT_DIRS = {".git", "docs", "site", "scripts", "dist", "node_modules", "__pycache__"}
IGNORED_WALK_DIRS = {".git", ".gitignore", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache"}
SCRIPT_SUFFIXES = {".py"}
PUBLIC_DOCS = {
    "architecture.md",
    "deployment.md",
    "portfolio-card.md",
    "screenshot-redactions.md",
    "troubleshooting-kb.md",
}
CATEGORY_ORDER = (
    "Linux",
    "Networking",
    "Security",
    "Python Programming",
    "Databases",
    "System Operations",
    "Tooling and Automation",
    "Servers",
    "Scaling and Name Resolution",
    "Serverless and Containers",
    "AWS Database Services",
    "AWS Networking Services",
    "Storage and Archiving",
)
CATEGORY_RANK = {name: index for index, name in enumerate(CATEGORY_ORDER)}
PYTHON_EXPECTED_OUTPUTS = {
    "hello-world.py": ("Expected output", "Hello, World"),
    "numeric-data.py": (
        "Expected output",
        "Python has three numeric types: int, float, and complex\n"
        "<class 'int'>\n1 is of the data type <class 'int'>\n3.14\n"
        "<class 'float'>\n3.14 is of the data type <class 'float'>\n5j\n"
        "<class 'complex'>\n5j is of the data type <class 'complex'>\nTrue\n"
        "<class 'bool'>\nTrue is of the data type <class 'bool'>\nFalse\n"
        "<class 'bool'>\nFalse is of the data type <class 'bool'>",
    ),
    "string-data-type.py": (
        "Example run · inputs: Alex, blue, otter",
        "This is a string.\n<class 'str'>\n"
        "This is a string. is of the data type <class 'str'>\nwaterfall\n"
        "what is your name? Alex\nAlex\n"
        "What is your favorite color? blue\n"
        "What is your favorite animal? otter\n"
        "Alex, you like a blue otter!",
    ),
    "collections.py": (
        "Expected output",
        "['apple', 'banana', 'cherry']\n<class 'list'>\napple\nbanana\norange\n"
        "('apple', 'banana', 'pineapple')\n<class 'tuple'>\napple\nbanana\n"
        "pineapple\n{'Akua': 'apple', 'Saanvi': 'banana', 'Paulo': 'pineapple'}\n"
        "<class 'dict'>\napple\nbanana\npineapple",
    ),
    "categorize-values.py": (
        "Expected output",
        "45 is of the data type <class 'int'>\n"
        "290578 is of the data type <class 'int'>\n"
        "1.02 is of the data type <class 'float'>\n"
        "True is of the data type <class 'bool'>\n"
        "My dog is on the bed. is of the data type <class 'str'>\n"
        "45 is of the data type <class 'str'>",
    ),
    "composite-data.py": (
        "Expected output · sample CSV from the lab",
        "vin : <empty>\nmake : <empty>\nmodel : <empty>\nyear : 0\n"
        "range : 0\ntopSpeed : 0\nzeroSixty : 0.0\nmileage : 0\n"
        "Column names are: vin, make, model, year, range, topSpeed, zeroSixty, mileage\n"
        "vin: TMX20122 make: AnyCompany Motors, model:  Coupe, year:  2012, range:  335, topSpeed:  155, zeroSixty:  4.1, mileage:  50000\n"
        "vin: TM320163 make: AnyCompany Motors, model:  Sedan, year:  2016, range:  240, topSpeed:  140, zeroSixty:  5.2, mileage:  20000\n"
        "vin: TMX20121 make: AnyCompany Motors, model:  SUV, year:  2012, range:  295, topSpeed:  155, zeroSixty:  4.7, mileage:  100000\n"
        "vin: TMX20204 make: AnyCompany Motors, model:  Truck, year:  2020, range:  300, topSpeed:  155, zeroSixty:  3.5, mileage:  0\n"
        "Processed 5 lines.\n"
        "vin : TMX20122\n-----\nmake : AnyCompany Motors\n-----\nmodel :  Coupe\n-----\n"
        "year :  2012\n-----\nrange :  335\n-----\ntopSpeed :  155\n-----\n"
        "zeroSixty :  4.1\n-----\nmileage :  50000\n-----\n"
        "vin : TM320163\n-----\nmake : AnyCompany Motors\n-----\nmodel :  Sedan\n-----\n"
        "year :  2016\n-----\nrange :  240\n-----\ntopSpeed :  140\n-----\n"
        "zeroSixty :  5.2\n-----\nmileage :  20000\n-----\n"
        "vin : TMX20121\n-----\nmake : AnyCompany Motors\n-----\nmodel :  SUV\n-----\n"
        "year :  2012\n-----\nrange :  295\n-----\ntopSpeed :  155\n-----\n"
        "zeroSixty :  4.7\n-----\nmileage :  100000\n-----\n"
        "vin : TMX20204\n-----\nmake : AnyCompany Motors\n-----\nmodel :  Truck\n-----\n"
        "year :  2020\n-----\nrange :  300\n-----\ntopSpeed :  155\n-----\n"
        "zeroSixty :  3.5\n-----\nmileage :  0\n-----",
    ),
    "conditionals.py": (
        "Example run · inputs: yes, copy, 2",
        "Do you need to ship a package? (Enter yes or no) yes\n"
        "We can help you ship that package!\n"
        "Would you like to buy stamps, buy an envelope, or make a copy? (Enter stamps, envelope, or copy) copy\n"
        "How many copies would you like? (Enter a number) 2\n"
        "Here are 2 copies.",
    ),
    "for-loop.py": (
        "Expected output",
        "Count to 10!\n0\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10",
    ),
    "while-loop.py": (
        "Example run · the random target changes each time",
        "Welcome to Guess the Number!\n"
        "The rules are simple. I will think of a number, and you will try to guess it.\n"
        "Guess a number between 1 and 10: 4\n"
        "You guessed 4. Sorry, that isn’t it. Try again.\n"
        "Guess a number between 1 and 10: 7\n"
        "You guessed 7. That is correct! You win!",
    ),
    "caesar-cipher.py": (
        "Example run · message: HELLO, key: 3",
        "Alphabet: ABCDEFGHIJKLMNOPQRSTUVWXYZ\n"
        "Alphabet2: ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMNOPQRSTUVWXYZ\n"
        "Please enter a message to encrypt: HELLO\nHELLO\n"
        "Please enter a key (whole number from 1-25): 3\n3\n"
        "Encrypted Message: KHOOR\nDecypted Message: HELLO",
    ),
}
REDACTED_SCREENSHOTS = {
    "System Operations/168-[JAWS]-Activity - Install and Configure the AWS CLI/image (1).png":
        "docs/redacted-screenshots/system-operations-168-user-overview.png",
    "System Operations/168-[JAWS]-Activity - Install and Configure the AWS CLI/image (2).png":
        "docs/redacted-screenshots/system-operations-168-access-keys.png",
    "System Operations/168-[JAWS]-Activity - Install and Configure the AWS CLI/image (3).png":
        "docs/redacted-screenshots/system-operations-168-cli-credentials.png",
    "Servers/170-[JAWS]-Activity - Create a Website on S3/image.png":
        "docs/redacted-screenshots/servers-170-cli-setup.png",
    "Servers/170-[JAWS]-Activity - Create a Website on S3/image (2).png":
        "docs/redacted-screenshots/servers-170-s3-permissions.png",
    "Servers/170-[JAWS]-Activity - Create a Website on S3/image (3).png":
        "docs/redacted-screenshots/servers-170-object-ownership.png",
}
REDACTED_INSTRUCTIONS = {
    "Servers/170-[JAWS]-Activity - Create a Website on S3/170-[JAWS]-Activity - Create a Website on S3.txt":
        "Servers/170-[JAWS]-Activity - Create a Website on S3/170-[JAWS]-Activity - Create a Website on S3 (redacted).txt",
}
REDACTED_SOURCE_BY_DISPLAY = {
    display_path: source_path for source_path, display_path in REDACTED_SCREENSHOTS.items()
}


def iter_assets(category: Path):
    """Yield relevant files without entering Git metadata or generated caches."""
    for current, directories, filenames in os.walk(category, topdown=True, followlinks=False):
        directories[:] = sorted(
            name
            for name in directories
            if name not in IGNORED_WALK_DIRS
        )
        current_path = Path(current)
        for filename in sorted(filenames):
            path = current_path / filename
            suffix = path.suffix.lower()
            if suffix in INSTRUCTION_SUFFIXES or suffix in IMAGE_SUFFIXES or (
                category.name == "Python Programming" and suffix in SCRIPT_SUFFIXES
            ):
                source_path = relative_posix(path)
                if source_path in REDACTED_INSTRUCTIONS:
                    continue
                yield path


def relative_posix(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def natural_key(value: str):
    return tuple(
        (0, int(part)) if part.isdigit() else (1, part.casefold())
        for part in re.split(r"(\d+)", value)
    )


def asset_sort_key(path: Path):
    image_match = re.match(r"^image(?: \((\d+)\))?\.[^.]+$", path.name, re.IGNORECASE)
    if image_match:
        return (0, int(image_match.group(1) or 0), natural_key(path.name))
    return (1, natural_key(path.name))


TASK_HEADING = re.compile(r"^(?:task|exercise|step|part)\s+\d+(?:\.\d+)*(?:\s*[:.-].*)?$", re.IGNORECASE)
TASK_SERIES = re.compile(r"^(?:optional\s+challenge|challenge)(?:\b|\s*[:.-])", re.IGNORECASE)
META_HEADING = re.compile(
    r"^(?:lab\s+overview|overview|objectives?|duration|estimated\s+completion\s+time|"
    r"accessing\b.*|aws\s+service\s+restrictions|launch\s+your\s+lab\s+environment|"
    r"prerequisites?|before\s+you\s+begin|introduction|conclusion|"
    r"end\s+lab|lab\s+complete|lab\s+completed)$",
    re.IGNORECASE,
)
DROP_SECTION_TITLE = re.compile(
    r"^(?:duration|estimated\s+completion\s+time|accessing\b.*|"
    r"aws\s+service\s+restrictions|launch\s+your\s+lab\s+environment|"
    r"end\s+lab|lab\s+complete(?:d)?)$",
    re.IGNORECASE,
)
BOILERPLATE_PATTERNS = [
    re.compile(r"^(?:note\s*:\s*)?all labs rely on previous courseware\b", re.IGNORECASE),
    re.compile(r"^(?:this (?:lab|activity|challenge)\b|estimated completion time\b|approximately\s+\d+\s*(?:minutes?|hours?)\b|about\s+\d+\s*(?:minutes?|hours?)\b|around\s+\d+\s*(?:minutes?|hours?)\b).*\b\d+\s*(?:minutes?|hours?)\b", re.IGNORECASE),
    re.compile(r"^in this lab environment, access to aws services and service actions might be restricted\b", re.IGNORECASE),
    re.compile(r"\b(?:vocareum|labideurl|labidepassword)\b", re.IGNORECASE),
    re.compile(r"\bstart lab panel\b|\blab status:\s*ready\b|\brestart the timer\b", re.IGNORECASE),
    re.compile(r"^(?:tip\s*:\s*)?if you need more time to complete the lab\b", re.IGNORECASE),
    re.compile(r"^at the top of (?:these )?instructions\b.*\bstart lab\b", re.IGNORECASE),
    re.compile(r"^the aws management console opens\b|^the system automatically logs you in\b", re.IGNORECASE),
    re.compile(r"^(?:(?:note|tip)\s*:\s*)?if a new browser tab does not open\b", re.IGNORECASE),
    re.compile(r"^arrange the (?:aws )?management console tab\b", re.IGNORECASE),
    re.compile(r"^to open the (?:aws )?management console\b", re.IGNORECASE),
    re.compile(r"^to open the vscode ide\b|^the vscode ide opens\b", re.IGNORECASE),
    re.compile(r"^in the vscode ide, open a terminal\b|^a terminal session opens\b", re.IGNORECASE),
    re.compile(r"^to display the present working directory\b", re.IGNORECASE),
    re.compile(r"^choose file\s*>\s*(?:new file|save as)\b|^this action creates an untitled file\b", re.IGNORECASE),
    re.compile(r"^from the explorer panel.*(?:\.py file|python file).*(?:created|previous)\b", re.IGNORECASE),
    re.compile(r"^windows users\s*:\s*(?:using ssh to connect|select here to skip ahead)\b", re.IGNORECASE),
    re.compile(r"^these instructions are specifically for (?:windows|macos|mac|linux) users\b", re.IGNORECASE),
    re.compile(r"^(?:windows|macos|mac|linux)(?:\s+and\s+linux)?\s+users\s*:?$", re.IGNORECASE),
    re.compile(r"^select the details drop-down\b.*credentials window\b", re.IGNORECASE),
    re.compile(r"^(?:select|click)\s+(?:the\s+)?download\s+(?:ppk|pem)\b|^make a note of the publicip\b", re.IGNORECASE),
    re.compile(r"^then exit the details panel\b", re.IGNORECASE),
    re.compile(r"^(?:download|open|configure)\s+putty\b", re.IGNORECASE),
    re.compile(r"^type yes when prompted to allow the first connection\b", re.IGNORECASE),
    re.compile(r"^because you are using a key pair for authentication\b", re.IGNORECASE),
    re.compile(r"^open a terminal window, and change directory\b|^change the permissions on the key\b", re.IGNORECASE),
    re.compile(r"^run the (?:below )?command\b.*replace\s+<public-ip>", re.IGNORECASE),
    re.compile(r"^ssh -i\s+labsuser\.(?:pem|ppk)\b", re.IGNORECASE),
]


def strip_inline_markup(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"(\*\*|__)(.*?)\1", r"\2", text, flags=re.DOTALL)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text.replace("\u00a0", " ").replace("\u200b", "").strip()


def is_boilerplate_paragraph(text: str) -> bool:
    plain = strip_inline_markup(text)
    lower = plain.casefold()
    mentions_lab_duration = any(term in lower for term in ("this lab", "this activity", "this challenge", "estimated completion time"))
    mentions_time = re.search(r"\b\d+\s*(?:minutes?|hours?)\b", lower)
    if mentions_lab_duration and mentions_time:
        return True
    if re.match(r"^(?:windows|macos(?:\s+and\s+linux)?|mac|linux)\s+users\b", lower):
        return True
    if any(marker in lower for marker in ("start lab", "lab status", "vocareum", "labideurl", "labidepassword", "aws details", "aws service restrictions", "access to aws services and service actions might be restricted", "putty", "download pem", "download ppk", "labsuser.ppk", "labsuser.pem", "cd ~/downloads", "chmod 400 labsuser.pem")):
        return True
    return any(pattern.search(plain) for pattern in BOILERPLATE_PATTERNS)


INLINE_BOILERPLATE_PATTERNS = [
    re.compile(
        r"\bat (?:the )?(?:top|upper[- ]right)(?: corner)? of (?:your screen )?(?:above )?(?:these )?instructions\b[^.!?]*\bchoose aws\b[^.!?]*[.!?]?",
        re.IGNORECASE,
    ),
    re.compile(r"\bthe aws management console opens in a new (?:browser )?tab[.!?]?", re.IGNORECASE),
    re.compile(r"\bthis opens the aws management console in a new (?:browser )?tab[.!?]?", re.IGNORECASE),
    re.compile(r"\bthe system (?:will )?automatically (?:sign|log)s? you in[.!?]?", re.IGNORECASE),
]


def clean_instruction_paragraph(text: str) -> str:
    cleaned = text
    for pattern in INLINE_BOILERPLATE_PATTERNS:
        cleaned = pattern.sub(" ", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return "" if is_boilerplate_paragraph(cleaned) else cleaned.strip()
CODE_LINE = re.compile(
    r"^(?:\$\s|#\s|>>>|#!/|(?:sudo\s+)?(?:aws|ssh|chmod|chown|cd|cp|mv|mkdir|rmdir|"
    r"touch|vi|vim|nano|python(?:\d(?:\.\d)*)?|pip\d*|git|ping|curl|wget|ls|pwd|whoami|"
    r"hostname|uptime|who|date|cal|id|history|echo|cat|grep|find|systemctl|service|"
    r"SELECT\b|INSERT\b|UPDATE\b|DELETE\b|CREATE\b|ALTER\b|DROP\b)\b)",
    re.IGNORECASE,
)
RESULT_HINT = re.compile(
    r"\b(?:you should now see|you should see|you will see|you now see|verify|confirm|"
    r"successful(?:ly)?|success|output|result|displays?|shows?|indicates?)\b",
    re.IGNORECASE,
)


def classify_block(text: str) -> str:
    stripped = strip_inline_markup(text)
    if re.match(r"^figure\s*:", stripped, re.IGNORECASE):
        return "figure"
    if re.match(r"^(?:note|tip|important|warning|caution)\s*:", stripped, re.IGNORECASE):
        return "note"
    lines = [line.strip() for line in stripped.splitlines() if line.strip()]
    if lines and (all(CODE_LINE.match(line) for line in lines) or lines[0].startswith("#!/")):
        return "code"
    if RESULT_HINT.search(stripped):
        return "result"
    return "text"


def parse_instruction(path: Path) -> list[dict]:
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    text = html.unescape(text)
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\f", "\n")
    text = re.sub(
        r"(?im)^\s*(?:(?:\*\*|__)?(?:duration|estimated\s+completion\s+time|aws\s+service\s+restrictions)(?:\*\*|__)?)\s*:?\s*$\n?",
        "",
        text,
    )
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]

    sections = []
    current = {"title": "Overview", "kind": "overview", "blocks": []}

    def flush():
        if current["blocks"]:
            sections.append(current.copy())

    for paragraph in paragraphs:
        paragraph = clean_instruction_paragraph(paragraph)
        if not paragraph:
            continue
        lines = paragraph.splitlines()
        first_line = strip_inline_markup(lines[0])
        heading = None
        kind = None
        if TASK_HEADING.match(first_line):
            heading, kind = first_line, "task"
        elif TASK_SERIES.match(first_line):
            heading, kind = first_line, "task"
        elif META_HEADING.match(first_line):
            heading = first_line
            kind = "closing" if first_line.casefold() in {"conclusion", "end lab", "lab complete", "lab completed"} else "metadata"

        remainder = clean_instruction_paragraph("\n".join(lines[1:])) if heading and len(lines) > 1 else ""
        if heading:
            flush()
            current = {"title": heading, "kind": kind, "blocks": []}
            if remainder:
                current["blocks"].append({"kind": classify_block(remainder), "text": remainder})
            continue

        current["blocks"].append({"kind": classify_block(paragraph), "text": paragraph})

    flush()
    return [
        section for section in sections
        if not DROP_SECTION_TITLE.match(strip_inline_markup(section["title"]))
    ]


def attach_screenshots(sections: list[dict], screenshots: list[dict]) -> list[dict]:
    for section in sections:
        for block in section["blocks"]:
            block["screenshots"] = []

    if not screenshots:
        return sections

    eligible = [
        index for index, section in enumerate(sections)
        if section["kind"] == "task" and section["blocks"]
    ]
    if not eligible:
        eligible = [index for index, section in enumerate(sections) if section["blocks"] and section["kind"] != "closing"]
    if not eligible:
        sections.append({"title": "Screenshot evidence", "kind": "task", "blocks": [{"kind": "text", "text": "Captured lab results." , "screenshots": []}]})
        eligible = [len(sections) - 1]

    figure_counts = {
        index: sum(block["kind"] == "figure" for block in sections[index]["blocks"])
        for index in eligible
    }
    if any(figure_counts.values()):
        eligible = [index for index in eligible if figure_counts[index] > 0]
        weights = {index: figure_counts[index] for index in eligible}
    else:
        weights = {
            index: max(1, sum(len(block["text"]) for block in sections[index]["blocks"]))
            for index in eligible
        }
    total_weight = sum(weights.values())
    assignments: dict[int, list[dict]] = {index: [] for index in eligible}
    for shot_index, screenshot in enumerate(screenshots):
        target = ((shot_index + 0.5) / len(screenshots)) * total_weight
        cumulative = 0
        selected = eligible[-1]
        for index in eligible:
            cumulative += weights[index]
            if target <= cumulative:
                selected = index
                break
        assignments[selected].append(screenshot)

    for section_index, assigned in assignments.items():
        blocks = sections[section_index]["blocks"]
        anchors = [index for index, block in enumerate(blocks) if block["kind"] in {"figure", "result"}]
        if not anchors:
            anchors = [index for index, block in enumerate(blocks) if block["kind"] != "code"] or [len(blocks) - 1]
        for local_index, screenshot in enumerate(assigned):
            anchor_slot = min(len(anchors) - 1, ((local_index + 1) * len(anchors) // len(assigned)) - 1)
            anchor = blocks[anchors[anchor_slot]]
            if anchor["kind"] == "figure":
                caption = re.sub(r"^figure\s*:\s*", "", anchor["text"], flags=re.IGNORECASE).strip()
            else:
                caption = f"Result screenshot from {sections[section_index]['title']}"
            if not caption:
                caption = f"Result from {sections[section_index]['title']}"
            anchor["screenshots"].append({**screenshot, "caption": caption})

    return sections


def make_manifest() -> dict:
    category_dirs = sorted(
        (
            path
            for path in ROOT.iterdir()
            if path.is_dir() and path.name not in IGNORED_ROOT_DIRS and not path.name.startswith(".")
        ),
        key=lambda path: (CATEGORY_RANK.get(path.name, len(CATEGORY_ORDER)), path.name.casefold()),
    )

    all_labs = []
    category_summaries = []
    total_instructions = 0
    total_screenshots = 0

    for category in category_dirs:
        grouped: dict[Path, dict[str, list[Path]]] = defaultdict(
            lambda: {"instructions": [], "screenshots": [], "scripts": []}
        )
        for asset in iter_assets(category):
            suffix = asset.suffix.lower()
            if suffix in INSTRUCTION_SUFFIXES:
                kind = "instructions"
            elif suffix in IMAGE_SUFFIXES:
                kind = "screenshots"
            else:
                kind = "scripts"
            grouped[asset.parent][kind].append(asset)

        for source_relative, display_relative in REDACTED_SCREENSHOTS.items():
            source_path = ROOT.joinpath(*Path(source_relative).parts)
            if source_path.is_relative_to(category) and not source_path.is_file():
                display_path = ROOT.joinpath(*Path(display_relative).parts)
                if not display_path.is_file():
                    raise FileNotFoundError(f"Missing redacted screenshot copy: {display_relative}")
                grouped[source_path.parent]["screenshots"].append(display_path)

        for source_relative, display_relative in REDACTED_INSTRUCTIONS.items():
            source_path = ROOT.joinpath(*Path(source_relative).parts)
            if source_path.is_relative_to(category):
                display_path = ROOT.joinpath(*Path(display_relative).parts)
                if not display_path.is_file():
                    raise FileNotFoundError(f"Missing redacted instruction copy: {display_relative}")
                grouped[source_path.parent]["instructions"].append(display_path)

        category_labs = []
        for lab_dir in sorted(grouped, key=lambda path: natural_key(path.as_posix())):
            assets = grouped[lab_dir]
            instructions = sorted(assets["instructions"], key=lambda path: natural_key(path.name))
            screenshots = sorted(
                assets["screenshots"],
                key=lambda path: asset_sort_key(
                    Path(REDACTED_SOURCE_BY_DISPLAY.get(relative_posix(path), relative_posix(path)))
                ),
            )
            lab_name = category.name if lab_dir == category else lab_dir.name
            screenshot_records = []
            for path in screenshots:
                displayed_path = relative_posix(path)
                source_path = REDACTED_SOURCE_BY_DISPLAY.get(displayed_path, displayed_path)
                screenshot_records.append(
                    {
                        "name": Path(source_path).name,
                        "path": REDACTED_SCREENSHOTS.get(source_path, displayed_path),
                    }
                )
            script_records = []
            for path in sorted(assets["scripts"], key=lambda item: natural_key(item.name)):
                raw = path.read_bytes()
                try:
                    code = raw.decode("utf-8-sig")
                except UnicodeDecodeError:
                    code = raw.decode("cp1252", errors="replace")
                label, expected_output = PYTHON_EXPECTED_OUTPUTS.get(
                    path.name,
                    ("Expected output", "See the lab screenshots and instructions for the recorded result."),
                )
                script_records.append(
                    {
                        "name": path.name,
                        "path": relative_posix(path),
                        "code": code.replace("\r\n", "\n").replace("\r", "\n"),
                        "output_label": label,
                        "expected_output": expected_output,
                    }
                )
            instruction_records = [
                {"name": path.name}
                for path in instructions
            ]
            sections = []
            for instruction in instructions:
                display_path = REDACTED_INSTRUCTIONS.get(relative_posix(instruction))
                if display_path:
                    raise AssertionError(f"Sensitive source instruction was indexed: {relative_posix(instruction)}")
                sections.extend(parse_instruction(instruction))
            sections = attach_screenshots(sections, screenshot_records)
            lab = {
                "category": category.name,
                "name": lab_name,
                "path": relative_posix(lab_dir),
                "instructions": instruction_records,
                "screenshots": screenshot_records,
                "scripts": script_records,
                "sections": sections,
            }
            category_labs.append(lab)
            all_labs.append(lab)
            total_instructions += len(instructions)
            total_screenshots += len(screenshots)

        if category_labs:
            category_summaries.append(
                {
                    "name": category.name,
                    "lab_count": len(category_labs),
                    "instruction_count": sum(len(lab["instructions"]) for lab in category_labs),
                    "screenshot_count": sum(len(lab["screenshots"]) for lab in category_labs),
                }
            )

    all_labs.sort(
        key=lambda lab: (
            CATEGORY_RANK.get(lab["category"], len(CATEGORY_ORDER)),
            natural_key(lab["path"]),
        )
    )
    return {
        "total_categories": len(category_summaries),
        "total_labs": len(all_labs),
        "total_instructions": total_instructions,
        "total_screenshots": total_screenshots,
        "categories": category_summaries,
        "labs": all_labs,
    }


def prepare_dist() -> None:
    resolved_dist = DIST.resolve()
    if resolved_dist.parent != ROOT.resolve() or resolved_dist.name != "dist":
        raise SystemExit(f"Refusing to build outside the repository dist folder: {resolved_dist}")

    if DIST.exists():
        expected = str(resolved_dist)
        if not BUILD_MARKER.is_file() or BUILD_MARKER.read_text(encoding="utf-8").strip() != expected:
            raise SystemExit(
                "dist already exists and is not marked as generated by this build. "
                "Move it aside or inspect it before building."
            )
        shutil.rmtree(DIST)

    DIST.mkdir(parents=True)
    BUILD_MARKER.write_text(str(resolved_dist), encoding="utf-8")


def assemble_site(manifest: dict) -> None:
    prepare_dist()
    shutil.copytree(
        SITE,
        DIST,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("aws-restart-batch-31.jpg"),
    )
    shutil.copy2(ROOT / "README.md", DIST / "README.md")

    data_dir = DIST / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "labs-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    docs_output = DIST / "docs"
    docs_output.mkdir(parents=True, exist_ok=True)
    shutil.copy2(MANIFEST_PATH, docs_output / MANIFEST_PATH.name)
    for name in sorted(PUBLIC_DOCS):
        source = DOCS / name
        if source.is_file():
            shutil.copy2(source, docs_output / name)

    for lab in manifest["labs"]:
        for asset in lab["screenshots"] + lab["scripts"]:
            source = ROOT.joinpath(*Path(asset["path"]).parts)
            destination = DIST.joinpath(*Path(asset["path"]).parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)


def main() -> None:
    DOCS.mkdir(exist_ok=True)
    manifest = make_manifest()
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    SITE_MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    SITE_MANIFEST_PATH.write_text(
        "window.LABS_MANIFEST = " + json.dumps(manifest, ensure_ascii=True, indent=2) + ";\n",
        encoding="utf-8",
    )
    assemble_site(manifest)
    print(
        "Built dist/ with the guided lab pages, screenshots, and project documentation."
    )


if __name__ == "__main__":
    main()
