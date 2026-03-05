from pathlib import Path

# =====================
# Config
# =====================

PROJECT_ROOT = Path(__file__).parent
OUTPUT_FILE = PROJECT_ROOT / "py_dump.txt"

IGNORED_DIRS = {
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    ".idea",
    ".pytest_cache",
}

IGNORED_FILES = {
    "__init__.py",  # optional: remove if you want these included
}


# =====================
# Dump logic
# =====================

def should_ignore(path: Path) -> bool:
    for part in path.parts:
        if part in IGNORED_DIRS:
            return True
    if path.name in IGNORED_FILES:
        return True
    return False


def dump_python_files():
    with OUTPUT_FILE.open("w", encoding="utf-8") as out:
        for py_file in sorted(PROJECT_ROOT.rglob("*.py")):
            if should_ignore(py_file):
                continue

            rel_path = py_file.relative_to(PROJECT_ROOT)

            out.write(f"----- {rel_path} -----\n")

            try:
                content = py_file.read_text(encoding="utf-8")
            except Exception as e:
                content = f"<<ERROR READING FILE: {e}>>"

            out.write(content.rstrip() + "\n")
            out.write("-" * 23 + "\n\n")

    print(f"Dump written to: {OUTPUT_FILE}")


# =====================
# Entry point
# =====================

if __name__ == "__main__":
    dump_python_files()
