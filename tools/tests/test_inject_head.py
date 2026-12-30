from pathlib import Path

import pytest

from tools.inject_head import END_MARKER, START_MARKER, inject_head, main

HEAD_INCLUDE_PATH = (
    Path(__file__).resolve().parent.parent / "build" / "head_include.html"
)
SAMPLE_GODOT_HTML = (
    "<!DOCTYPE html>\n"
    '<html lang="en">\n'
    "\t<head>\n"
    '\t\t<meta charset="utf-8">\n'
    "\t\t<title>Trivia Dash</title>\n"
    "\t</head>\n"
    '\t<body><canvas id="canvas"></canvas></body>\n'
    "</html>\n"
)


def test_head_include_file_contains_seo_and_ga4_tags():
    content = HEAD_INCLUDE_PATH.read_text(encoding="utf-8")
    for expected in (
        '<meta name="description"',
        '<link rel="canonical" href="https://bramp.net/trivia-dash/">',
        'property="og:type" content="website"',
        'property="og:title" content="Trivia Dash"',
        'property="og:description"',
        'property="og:url" content="https://bramp.net/trivia-dash/">',
        'name="twitter:card" content="summary"',
        'name="twitter:title" content="Trivia Dash"',
        'name="twitter:description"',
        "G-8L223FGX0D",
        "content_group: 'trivia-dash'",
    ):
        assert expected in content


def test_inject_head_inserts_and_is_idempotent(tmp_path: Path):
    html_path = tmp_path / "index.html"
    html_path.write_text(SAMPLE_GODOT_HTML, encoding="utf-8")

    assert inject_head(html_path, HEAD_INCLUDE_PATH) is True
    first = html_path.read_text(encoding="utf-8")
    assert first.count(START_MARKER) == 1
    assert first.count(END_MARKER) == 1
    assert first.count('rel="canonical"') == 1
    assert first.count("G-8L223FGX0D") == 2
    assert first.index(END_MARKER) < first.index("</head>")

    assert inject_head(html_path, HEAD_INCLUDE_PATH) is False
    assert html_path.read_text(encoding="utf-8") == first


def test_inject_head_replaces_existing_marker_block(tmp_path: Path):
    html_path = tmp_path / "index.html"
    html_path.write_text(SAMPLE_GODOT_HTML, encoding="utf-8")
    old_snippet = tmp_path / "old.html"
    old_snippet.write_text(
        '<meta name="description" content="old">\n', encoding="utf-8"
    )

    assert inject_head(html_path, old_snippet) is True
    assert inject_head(html_path, HEAD_INCLUDE_PATH) is True
    updated = html_path.read_text(encoding="utf-8")
    assert updated.count(START_MARKER) == 1
    assert updated.count(END_MARKER) == 1
    assert 'content="old"' not in updated
    assert '<link rel="canonical" href="https://bramp.net/trivia-dash/">' in updated


def test_inject_head_raises_when_head_close_missing(tmp_path: Path):
    html_path = tmp_path / "broken.html"
    html_path.write_text("<html><body>no head close</body></html>\n", encoding="utf-8")

    with pytest.raises(ValueError, match="</head>"):
        inject_head(html_path, HEAD_INCLUDE_PATH)

    assert main([str(html_path), str(HEAD_INCLUDE_PATH)]) == 1
