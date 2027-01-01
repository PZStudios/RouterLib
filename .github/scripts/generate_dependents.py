from collections import Counter
from pathlib import Path
from urllib.parse import quote
import json
import os
import re
import sys


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DEPENDENTS_DIR = ROOT / "dependents"
PROJECTS_DIR = DEPENDENTS_DIR / "projects"

INDEX_FILE = ROOT / "DEPENDENTS.md"
COUNT_FILE = DEPENDENTS_DIR / "count.json"

BEGIN_MARKER = "<!-- BEGIN GENERATED IMPLEMENTATIONS -->"
END_MARKER = "<!-- END GENERATED IMPLEMENTATIONS -->"

TEMPLATE_FILES = {
    "_template.md",
    "_mastertemplate.md",
}

MASTER_FIELDS = (
    "Name",
    "Creator",
)

IMPLEMENTATION_FIELDS = (
    "Project",
    "Name",
    "Creator",
    "Category",
    "Target",
)


# ============================================================
# METADATA EXTRACTION
# ============================================================

def read_field(content: str, field: str, source: Path) -> str:
    """Extract a required metadata field from Markdown."""

    pattern = re.compile(
        rf"^{re.escape(field)}:\s*(.*?)\s*$",
        re.IGNORECASE
    )

    for line in content.splitlines():
        match = pattern.match(line.strip())

        if match:
            value = match.group(1).strip()

            if value.startswith("`") and value.endswith("`"):
                value = value[1:-1].strip()

            if value:
                return value

            break

    raise ValueError(
        f"{source.relative_to(ROOT)}: "
        f"Missing or empty '{field}' field."
    )


# ============================================================
# MASTER PROJECT DISCOVERY
# ============================================================

def collect_masters() -> dict:
    """
    Discover unique projects.

    Only Markdown files directly inside dependents/projects/
    are treated as registered projects.
    """

    if not PROJECTS_DIR.is_dir():
        raise FileNotFoundError(
            f"Projects directory not found: {PROJECTS_DIR}"
        )

    masters = {}

    paths = sorted(
        PROJECTS_DIR.glob("*.md"),
        key=lambda path: path.name.casefold()
    )

    for path in paths:

        if path.name.casefold() in TEMPLATE_FILES:
            continue

        content = path.read_text(encoding="utf-8")

        record = {
            field.lower(): read_field(content, field, path)
            for field in MASTER_FIELDS
        }

        record["id"] = path.stem
        record["path"] = path
        record["content"] = content

        project_id = path.stem.casefold()

        if project_id in masters:
            raise ValueError(
                f"Duplicate master project: {path.name}"
            )

        masters[project_id] = record

    return masters


# ============================================================
# IMPLEMENTATION DISCOVERY
# ============================================================

def collect_implementations(masters: dict) -> dict:
    """Discover implementations and associate them with masters."""

    implementations = {
        project_id: []
        for project_id in masters
    }

    paths = sorted(
        DEPENDENTS_DIR.rglob("*.md"),
        key=lambda path: path.as_posix().casefold()
    )

    for path in paths:

        relative = path.relative_to(DEPENDENTS_DIR)

        # Master files are not implementation files.
        if relative.parts[0].casefold() == "projects":
            continue

        # Exclude reusable templates.
        if path.name.casefold() in TEMPLATE_FILES:
            continue

        content = path.read_text(encoding="utf-8")

        record = {
            field.lower(): read_field(content, field, path)
            for field in IMPLEMENTATION_FIELDS
        }

        project_id = record["project"].casefold()

        if project_id not in masters:
            raise ValueError(
                f"{path.relative_to(ROOT)} references "
                f"an unknown project: {record['project']}"
            )

        record["path"] = path

        implementations[project_id].append(record)

    return implementations


# ============================================================
# MARKDOWN FORMATTING
# ============================================================

def escape_cell(value: str) -> str:
    """Escape values used in Markdown table cells."""

    return (
        value.replace("\\", "\\\\")
        .replace("|", r"\|")
        .replace("\r", " ")
        .replace("\n", " ")
    )


def escape_link_text(value: str) -> str:
    """Escape Markdown link labels."""

    return (
        value.replace("\\", "\\\\")
        .replace("[", r"\[")
        .replace("]", r"\]")
    )


def create_link(path: Path, label: str, base: Path) -> str:
    """Create a relative Markdown link with an encoded path."""

    relative = os.path.relpath(path, start=base)

    encoded = quote(
        Path(relative).as_posix(),
        safe="/-_.~"
    )

    return f"[{escape_link_text(label)}]({encoded})"


def unique_sorted(values: list[str]) -> list[str]:
    """Remove case-insensitive duplicates and sort alphabetically."""

    unique = {}

    for value in values:
        unique.setdefault(value.casefold(), value)

    return sorted(unique.values(), key=str.casefold)


# ============================================================
# MASTER README GENERATION
# ============================================================

def build_implementation_table(
    records: list[dict],
    master_path: Path
) -> str:
    """Generate a project's implementation table."""

    if not records:
        return "_No implementations registered yet._"

    records = sorted(
        records,
        key=lambda item: (
            item["category"].casefold(),
            item["target"].casefold(),
            item["name"].casefold(),
            item["path"].as_posix().casefold()
        )
    )

    lines = [
        "| Category | Target | Implementation |",
        "|---|---|---|",
    ]

    for record in records:

        category = escape_cell(record["category"])
        target = escape_cell(record["target"])

        link = create_link(
            record["path"],
            record["target"],
            master_path.parent
        )

        lines.append(
            f"| {category} | {target} | {link} |"
        )

    return "\n".join(lines)


def update_master_readme(
    master: dict,
    records: list[dict]
) -> None:
    """
    Update only the generated implementation section.

    All other master README content is preserved.
    """

    path = master["path"]
    content = path.read_text(encoding="utf-8")

    if content.count(BEGIN_MARKER) != 1:
        raise ValueError(
            f"{path.relative_to(ROOT)} must contain "
            f"exactly one BEGIN marker."
        )

    if content.count(END_MARKER) != 1:
        raise ValueError(
            f"{path.relative_to(ROOT)} must contain "
            f"exactly one END marker."
        )

    start = content.index(BEGIN_MARKER) + len(BEGIN_MARKER)
    end = content.index(END_MARKER)

    if start > end:
        raise ValueError(
            f"Invalid generated section in {path.relative_to(ROOT)}"
        )

    table = build_implementation_table(records, path)

    updated = (
        content[:start]
        + "\n"
        + table
        + "\n"
        + content[end:]
    )

    write_if_changed(path, updated)


# ============================================================
# PROJECT SUMMARY
# ============================================================

def collect_project_summary(
    masters: dict,
    implementations: dict
) -> list[dict]:
    """Combine implementation metadata into unique project records."""

    projects = []

    for project_id, master in masters.items():

        records = implementations[project_id]

        categories = unique_sorted([
            item["category"]
            for item in records
        ])

        targets = unique_sorted([
            item["target"]
            for item in records
        ])

        # Use actual category-target pairs for sorting.
        pairs = sorted({
            (
                item["category"].casefold(),
                item["target"].casefold()
            )
            for item in records
        })

        projects.append({
            "name": master["name"],
            "creator": master["creator"],
            "path": master["path"],
            "categories": categories,
            "targets": targets,
            "sort_pair": pairs[0] if pairs else None,
        })

    # Sort by Category, Target, then Name.
    def sort_key(project):

        pair = project["sort_pair"]

        if pair is None:
            return (
                1,
                "",
                "",
                project["name"].casefold()
            )

        return (
            0,
            pair[0],
            pair[1],
            project["name"].casefold()
        )

    projects.sort(key=sort_key)

    return projects


# ============================================================
# CATEGORY STATISTICS
# ============================================================

def get_category_counts(projects: list[dict]) -> dict:
    """Count each unique project once per category."""

    counts = Counter()
    labels = {}

    for project in projects:

        for category in project["categories"]:

            key = category.casefold()

            labels.setdefault(key, category)
            counts[key] += 1

    return {
        labels[key]: counts[key]
        for key in sorted(counts)
    }


# ============================================================
# DEPENDENTS.MD GENERATION
# ============================================================

def build_directory(projects: list[dict]) -> str:
    """Generate the central DEPENDENTS.md directory."""

    category_counts = get_category_counts(projects)

    lines = [
        "# RouterLib Dependents",
        "",
        "A directory of projects that require RouterLib.",
        "",
        "## Statistics",
        "",
        f"- **Total Dependents:** {len(projects)}",
        "",
        "### Category Breakdown",
        "",
        "| Category | Count |",
        "|---|---:|",
    ]

    for category, count in category_counts.items():

        lines.append(
            f"| {escape_cell(category)} | {count} |"
        )

    lines.extend([
        "",
        "## Directory",
        "",
        "| Name | Creator | Categories | Targets |",
        "|---|---|---|---|",
    ])

    for project in projects:

        link = create_link(
            project["path"],
            project["name"],
            ROOT
        )

        creator = escape_cell(project["creator"])

        categories = ", ".join(project["categories"]) or "—"
        targets = ", ".join(project["targets"]) or "—"

        lines.append(
            f"| {link} | {creator} | "
            f"{escape_cell(categories)} | "
            f"{escape_cell(targets)} |"
        )

    return "\n".join(lines) + "\n"


# ============================================================
# COUNT.JSON GENERATION
# ============================================================

def build_count_data(projects: list[dict]) -> str:
    """Generate Shields.io endpoint data and statistics."""

    data = {
        "schemaVersion": 1,
        "label": "Dependents",
        "message": str(len(projects)),
        "color": "blue",
        "namedLogo": "minecraft",
        "logoColor": "white",
        "total": len(projects),
        "categories": get_category_counts(projects),
    }

    return json.dumps(
        data,
        indent=2,
        ensure_ascii=False
    ) + "\n"


# ============================================================
# FILE OUTPUT
# ============================================================

def write_if_changed(path: Path, content: str) -> None:
    """Write only when the generated content has changed."""

    if path.exists():

        existing = path.read_text(encoding="utf-8")

        if existing == content:
            print(f"Unchanged: {path.relative_to(ROOT)}")
            return

    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(content, encoding="utf-8")

    print(f"Updated: {path.relative_to(ROOT)}")


# ============================================================
# MAIN
# ============================================================

def main() -> int:

    try:
        print("Discovering master projects...")

        masters = collect_masters()

        print(f"Found {len(masters)} unique project(s).")

        print("Discovering implementations...")

        implementations = collect_implementations(masters)

        print("Updating master project files...")

        for project_id, master in masters.items():

            update_master_readme(
                master,
                implementations[project_id]
            )

        print("Generating project directory...")

        projects = collect_project_summary(
            masters,
            implementations
        )

        write_if_changed(
            INDEX_FILE,
            build_directory(projects)
        )

        print("Generating count data...")

        write_if_changed(
            COUNT_FILE,
            build_count_data(projects)
        )

        print(
            f"Successfully processed {len(projects)} "
            "unique dependent(s)."
        )

        return 0

    except (OSError, ValueError) as error:

        print(f"ERROR: {error}", file=sys.stderr)

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
