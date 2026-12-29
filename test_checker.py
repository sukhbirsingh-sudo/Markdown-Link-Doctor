from pathlib import Path

from markdown_link_doctor.checker import (
    extract_links,
    check_file,
)


def test_extract_links():
    text = """
    [Good](README.md)
    [Missing](missing.md)
    ![Image](image.png)
    """

    assert extract_links(text) == [
        "README.md",
        "missing.md",
        "image.png",
    ]


def test_detect_missing_local_link(tmp_path: Path):
    readme = tmp_path / "README.md"

    readme.write_text(
        "[Missing](missing.md)",
        encoding="utf-8",
    )

    issues = check_file(readme)

    assert len(issues) == 1
    assert issues[0].link == "missing.md"


def test_existing_local_link(tmp_path: Path):
    target = tmp_path / "guide.md"
    target.write_text("# Guide", encoding="utf-8")

    readme = tmp_path / "README.md"
    readme.write_text(
        "[Guide](guide.md)",
        encoding="utf-8",
    )

    assert check_file(readme) == []


def test_ignore_anchor():
    text = "[Section](#installation)"

    assert extract_links(text) == ["#installation"]
</CodeBlock>

### File 6: `.github/workflows/tests.yml`

This automatically runs tests whenever you push changes or open a pull request.

<CodeBlock language="yaml" editable>
name: Python Tests

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install project
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Run tests
        run: pytest -v
</CodeBlock>

### File 7: `README.md`

This is the public-facing project description. It matters because other developers need to understand why the project exists and how to use it.

<CodeBlock language="markdown" editable>
# Markdown Link Doctor 🩺

A lightweight Python tool for finding broken links in Markdown documentation.

## Features

- Scan Markdown files recursively.
- Detect missing local files.
- Optionally check public HTTP and HTTPS links.
- Generate readable terminal reports.
- Integrate with automated testing.

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/markdown-link-doctor.git
cd markdown-link-doctor
