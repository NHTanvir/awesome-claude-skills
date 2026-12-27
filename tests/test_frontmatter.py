from __future__ import annotations

import pytest
from conftest import skill_md
from skillcheck import InvalidError, UnparsedError, check_frontmatter, parse_frontmatter


def parse(body: str) -> dict[str, str | None]:
    return parse_frontmatter(f"---\n{body}\n---\n\nText")


@pytest.mark.parametrize(
    ("yaml", "expected"),
    [
        ("description: Plain text here", "Plain text here"),
        ("description: Plain text # a comment", "Plain text"),
        ("description: C# and #1 stay", "C# and"),
        ('description: "Quoted: with a colon"', "Quoted: with a colon"),
        (r'description: "A \"word\" and a \u00e9"', 'A "word" and a é'),
        ("description: 'It''s fine: yes'", "It's fine: yes"),
        ("description: >-\n  Two lines\n  become one", "Two lines become one"),
        ("description: >\n  One\n\n  two", "One\n\ntwo"),
        ("description: |\n  Kept\n  apart", "Kept\napart"),
        ("description: Starts here\n  and goes on", "Starts here and goes on"),
        ("description:\n  Starts on the next line", "Starts on the next line"),
        ('description: "Spans\n  two lines"', "Spans two lines"),
    ],
)
def test_ways_to_write_a_description(yaml: str, expected: str) -> None:
    assert parse(yaml)["description"] == expected


def test_nested_values_lists_and_comments_are_skipped() -> None:
    values = parse(
        "# top comment\nname: x\nmetadata:\n  author: me\n  version: '1'\n\n"
        "allowed-tools:\n- Read\n- Bash(git:*)\nhooks: {a: b}\ndescription: Last"
    )
    assert values["name"] == "x" and values["description"] == "Last"
    assert values["metadata"] is None and values["allowed-tools"] is None


def test_windows_line_ends() -> None:
    assert parse_frontmatter("---\r\nname: x\r\ndescription: y\r\n---\r\n")["name"] == "x"


@pytest.mark.parametrize(
    "yaml",
    [
        "description: Use when: the user asks",
        "description: [a, b]",
        "description: &anchor text",
        'description: "never closed',
        "name: a\nname: b",
        "metadata:\n\tauthor: me",
        "just words",
    ],
)
def test_yaml_we_cannot_read_is_unparsed_not_invalid(yaml: str) -> None:
    with pytest.raises(UnparsedError):
        parse(yaml)


@pytest.mark.parametrize(
    "text", ["# No frontmatter", "\n---\nname: x\n---", "---\nname: x\n", "", " ---\nname: x\n---"]
)
def test_frontmatter_must_open_on_line_one_and_close(text: str) -> None:
    with pytest.raises(InvalidError):
        parse_frontmatter(text)


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("PDF-Forms", "must be 1-64 characters"),
        ("-pdf", "must be 1-64 characters"),
        ("pdf-", "must be 1-64 characters"),
        ("pdf--forms", "must be 1-64 characters"),
        ("pdf_forms", "must be 1-64 characters"),
        ("a" * 65, "must be 1-64 characters"),
        ("claude-helper", "a word that Claude reserves"),
        ("my-anthropic-kit", "a word that Claude reserves"),
        ("other", "must equal the folder name 'pdf-forms'"),
    ],
)
def test_name_rules(name: str, message: str) -> None:
    with pytest.raises(InvalidError, match=message):
        check_frontmatter(skill_md(name), "pdf-forms")


def test_longest_name_passes_and_root_skill_has_no_folder_rule() -> None:
    assert check_frontmatter(skill_md("a" * 64), "a" * 64)["name"] == "a" * 64
    assert check_frontmatter(skill_md("anything"), "")["name"] == "anything"


def test_missing_name_fails() -> None:
    with pytest.raises(InvalidError, match="no 'name'"):
        check_frontmatter("---\ndescription: x\n---\n", "x")


def test_description_empty_or_over_1024_fails() -> None:
    for empty in ("", '""', "' '"):
        with pytest.raises(InvalidError, match="no 'description'"):
            check_frontmatter(skill_md("x", empty), "x")
    assert check_frontmatter(skill_md("x", "d" * 1024), "x")
    with pytest.raises(InvalidError, match="1025 characters; the limit is 1024"):
        check_frontmatter(skill_md("x", "d" * 1025), "x")
