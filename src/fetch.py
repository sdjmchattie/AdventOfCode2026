import argparse
import html
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

USER_AGENT = "AdventOfCode2026-local-fetch (personal use)"


class _ArticleExtractor(HTMLParser):
    """Extracts `<article class="day-desc">` HTML blocks from an AoC day page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.articles: list[str] = []
        self._in_article = False
        self._depth = 0
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = dict(attrs)
        if (
            not self._in_article
            and tag == "article"
            and "day-desc" in (attr_dict.get("class") or "").split()
        ):
            self._in_article = True
            self._depth = 1
            self._buf = []
            return

        if self._in_article:
            if tag == "article":
                self._depth += 1
            self._buf.append(self.get_starttag_text() or f"<{tag}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._in_article:
            self._buf.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_startendtag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        if self._in_article:
            self._buf.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_endtag(self, tag: str) -> None:
        if not self._in_article:
            return
        if tag == "article":
            self._depth -= 1
            if self._depth == 0:
                self.articles.append("".join(self._buf))
                self._in_article = False
                self._buf = []
                return
        self._buf.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self._in_article:
            self._buf.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._in_article:
            self._buf.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self._in_article:
            self._buf.append(f"&#{name};")


class _ArticleToMarkdown(HTMLParser):
    """Converts an AoC `<article class="day-desc">` fragment to clean text/Markdown."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._out: list[str] = []
        self._in_pre = False
        self._in_code = False
        self._pre_buf: list[str] = []
        self.code_blocks: list[str] = []
        self._link_href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = dict(attrs)
        if tag == "h2":
            self._out.append("## ")
        elif tag == "p":
            pass
        elif tag == "pre":
            self._in_pre = True
            self._pre_buf = []
            self._out.append("```\n")
        elif tag == "code":
            self._in_code = True
            if not self._in_pre:
                self._out.append("`")
        elif tag == "em":
            if not self._in_pre:
                self._out.append("**")
        elif tag == "li":
            if self._out and not self._out[-1].endswith("\n"):
                self._out.append("\n")
            self._out.append("- ")
        elif tag == "a":
            self._link_href = attr_dict.get("href")
            self._out.append("[")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("h2", "p"):
            self._out.append("\n\n")
        elif tag == "pre":
            block = "".join(self._pre_buf).rstrip("\n")
            self.code_blocks.append(block)
            if self._out and not self._out[-1].endswith("\n"):
                self._out.append("\n")
            self._out.append("```\n\n")
            self._in_pre = False
            self._pre_buf = []
        elif tag == "code":
            if not self._in_pre:
                self._out.append("`")
            self._in_code = False
        elif tag == "em":
            if not self._in_pre:
                self._out.append("**")
        elif tag in ("li", "ul"):
            self._out.append("\n")
        elif tag == "a":
            href = self._link_href or ""
            self._out.append(f"]({href})")
            self._link_href = None

    def handle_data(self, data: str) -> None:
        if self._in_pre:
            self._pre_buf.append(data)
        self._out.append(data)

    def get_markdown(self) -> str:
        text = "".join(self._out)
        text = html.unescape(text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip() + "\n"


def _load_session_cookie() -> str | None:
    """Loads the AoC session cookie from AOC_SESSION, .session, or .env."""
    if env_val := os.environ.get("AOC_SESSION", "").strip():
        return env_val

    session_file = Path(".session")
    if session_file.is_file():
        content = session_file.read_text(encoding="utf-8").strip()
        if content:
            return content

    env_file = Path(".env")
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("AOC_SESSION="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val

    return None


def _http_get(url: str, session: str | None) -> str:
    """Performs an HTTP GET to adventofcode.com with User-Agent and optional session."""
    headers = {"User-Agent": USER_AGENT}
    if session:
        headers["Cookie"] = f"session={session}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8")


def _write_if_needed(path: Path, content: str, force: bool) -> str:
    """Writes content to path unless non-empty and force is False."""
    if not force and path.exists() and path.read_text(encoding="utf-8").strip():
        return "skipped (already populated)"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return "written"


def parse_day_html(page_html: str) -> list[tuple[str, list[str]]]:
    """Parses AoC day HTML into a list of (markdown_text, code_blocks) per part."""
    extractor = _ArticleExtractor()
    extractor.feed(page_html)
    parts: list[tuple[str, list[str]]] = []
    for article_html in extractor.articles:
        converter = _ArticleToMarkdown()
        converter.feed(article_html)
        parts.append((converter.get_markdown(), converter.code_blocks))
    return parts


def fetch_day(
    day: int,
    year: int = 2026,
    force: bool = False,
    example_index: int = 0,
) -> None:
    """Fetches puzzle descriptions, example input, and puzzle input for a given day."""
    session = _load_session_cookie()
    if not session:
        print(
            "Warning: No AoC session cookie found (checked AOC_SESSION, .session, .env).\n"
            "  Part 1 can still be fetched, but personal input and Part 2 require a session cookie.\n"
            "  Copy the 'session' cookie from adventofcode.com DevTools into a .session file.",
            file=sys.stderr,
        )

    day_str = f"day{day:02d}"
    inputs_dir = Path("inputs")
    base_url = f"https://adventofcode.com/{year}/day/{day}"

    try:
        page_html = _http_get(base_url, session)
    except urllib.error.HTTPError as e:
        print(f"Failed to fetch {base_url}: HTTP {e.code} {e.reason}", file=sys.stderr)
        sys.exit(1)

    parts = parse_day_html(page_html)
    if not parts:
        print(f"No puzzle descriptions found at {base_url}.", file=sys.stderr)
        sys.exit(1)

    p1_md, p1_blocks = parts[0]
    p1_status = _write_if_needed(inputs_dir / f"{day_str}puzzle1.txt", p1_md, force)
    print(f"inputs/{day_str}puzzle1.txt: {p1_status}")

    if p1_blocks:
        idx = min(example_index, len(p1_blocks) - 1)
        example_text = p1_blocks[idx] + "\n"
        ex_status = _write_if_needed(
            inputs_dir / f"{day_str}example.txt", example_text, force
        )
        print(
            f"inputs/{day_str}example.txt: {ex_status} "
            f"(code block {idx + 1} of {len(p1_blocks)})"
        )
    else:
        print(f"inputs/{day_str}example.txt: no <pre><code> block found in Part 1")

    if len(parts) > 1:
        p2_md, _ = parts[1]
        p2_status = _write_if_needed(inputs_dir / f"{day_str}puzzle2.txt", p2_md, force)
        print(f"inputs/{day_str}puzzle2.txt: {p2_status}")
    else:
        print(
            f"inputs/{day_str}puzzle2.txt: not unlocked yet "
            "(solve Part 1 on adventofcode.com, then re-run fetch)"
        )

    if session:
        input_url = f"{base_url}/input"
        try:
            puzzle_input = _http_get(input_url, session)
            in_status = _write_if_needed(
                inputs_dir / f"{day_str}.txt", puzzle_input, force
            )
            print(f"inputs/{day_str}.txt: {in_status}")
        except urllib.error.HTTPError as e:
            print(
                f"Failed to fetch {input_url}: HTTP {e.code} {e.reason} "
                "(check that your session cookie is valid)",
                file=sys.stderr,
            )
            sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch Advent of Code puzzle descriptions, example, and input."
    )
    parser.add_argument("day", type=int, help="Day number to fetch (e.g. 1)")
    parser.add_argument(
        "--year", type=int, default=2026, help="Advent of Code year (default: 2026)"
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Overwrite existing non-empty files",
    )
    parser.add_argument(
        "--example-index",
        type=int,
        default=0,
        help="0-based index of the <pre><code> block to use for example.txt (default: 0)",
    )
    args = parser.parse_args()
    fetch_day(
        args.day, year=args.year, force=args.force, example_index=args.example_index
    )


if __name__ == "__main__":
    main()
