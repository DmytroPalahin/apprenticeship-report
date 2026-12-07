"""Check that the links of the report still answer.

From the repository root:

    uv run scripts/check_links.py                  # request every link
    uv run scripts/check_links.py --offline        # only list the links and where they are
    uv run scripts/check_links.py --lang fr --strict

The links are the `url` fields of src/common/bibliography/*.bib and the \\url{...},
\\href{...}{...} and \\link{...}{...} of the content and glossary files of each edition.
Each distinct http(s) URL is requested once, the way an anonymous visitor opens it: HEAD
first, then GET when HEAD fails or is not allowed. The answer gives the status of the link:

    ok           the page answers
    dead         HTTP 4xx: the page does not exist any more
    unverified   HTTP 403 or 429: the site refuses automated requests, or too many of them
    unreachable  HTTP 5xx or no answer (unknown host, timeout), after a second try

Only the links that are not ok are printed, once for each place that uses them.

Exit status: 1 when a link is dead, or unreachable with --strict; 0 otherwise; 2 when the
sources are not found.
"""

import argparse
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from http import HTTPStatus
import http.client
from pathlib import Path
import re
import time
import urllib.error
import urllib.request

from texsource import (
    Finding,
    SourceError,
    add_source_arguments,
    bibliography_files,
    content_files,
    editions,
    find_all,
    format_finding,
    glossary_files,
    ordered,
    plural,
    read_bib,
    read_tex,
)

USER_AGENT: str = "Mozilla/5.0 (compatible; link-check)"
LINK_COMMANDS: dict[str, int] = {"url": 1, "href": 2, "link": 2}
# In a .tex file, "\%" and "\#" stand for the "%" and "#" of the address.
TEX_ESCAPE: re.Pattern[str] = re.compile(r"\\([%#_&~$])")
WEB: tuple[str, ...] = ("http://", "https://")

UNVERIFIED: tuple[HTTPStatus, ...] = (
    HTTPStatus.FORBIDDEN,
    HTTPStatus.TOO_MANY_REQUESTS,
)
STATES: tuple[str, ...] = ("ok", "unverified", "unreachable", "dead")
RETRY_DELAY: float = 2.0  # seconds before the second try of a link that did not answer

# Method, URL and timeout in; HTTP status out. Raises OSError when nothing answers.
# The tests replace it: they never use the network.
Fetch = Callable[[str, str, float], int]


@dataclass(frozen=True)
class Link:
    """A URL and one place of the sources where it is written."""

    url: str
    file: Path
    line: int


@dataclass(frozen=True)
class Result:
    url: str
    state: str  # one of STATES
    status: int | None  # last HTTP status; None when nothing answered

    @property
    def detail(self) -> str:
        return f"HTTP {self.status}" if self.status else "no answer"


# ---------- The links of the sources ----------


def bibliography_links(root: Path) -> list[Link]:
    """The `url` field of each bibliography entry that has one."""
    return [
        Link(entry.fields["url"].value.strip(), path, entry.fields["url"].line)
        for path in bibliography_files(root)
        for entry in read_bib(path)
        if "url" in entry.fields
    ]


def text_links(path: Path) -> list[Link]:
    """The address of each \\url, \\href and \\link of a .tex file."""
    return [
        Link(TEX_ESCAPE.sub(r"\1", command.arguments[0].strip()), path, command.line)
        for command in find_all(read_tex(path), LINK_COMMANDS)
    ]


def collect_links(root: Path, languages: list[str]) -> list[Link]:
    """Every link of the bibliography and of the given editions."""
    links: list[Link] = bibliography_links(root)
    for language in languages:
        for path in content_files(root, language) + glossary_files(root, language):
            links += text_links(path)
    return links


# ---------- Requests ----------


def fetch(method: str, url: str, timeout: float) -> int:
    """HTTP status that ``url`` answers to a HEAD or GET request, redirections followed."""
    headers: dict[str, str] = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    # only http and https addresses reach this function: see ``main``
    request: urllib.request.Request = urllib.request.Request(  # noqa: S310
        url, method=method, headers=headers
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def classify(status: int | None) -> str:
    """State of a link from the HTTP status of its page; None when nothing answered."""
    if status is None or status >= HTTPStatus.INTERNAL_SERVER_ERROR:
        return "unreachable"
    if status in UNVERIFIED:
        return "unverified"
    if status >= HTTPStatus.BAD_REQUEST:
        return "dead"
    return "ok"


def probe(url: str, fetch: Fetch, timeout: float) -> int | None:
    """HTTP status of ``url``: that of HEAD when it succeeds, that of GET otherwise.

    Many sites refuse HEAD (405), or answer it with an error and GET with the page.
    """
    status: int | None = None
    for method in ("HEAD", "GET"):
        try:
            status = fetch(method, url, timeout)
        except (OSError, http.client.HTTPException):
            status = None
        if status is not None and status < HTTPStatus.BAD_REQUEST:
            break
    return status


def check_url(
    url: str, fetch: Fetch, timeout: float, delay: float = RETRY_DELAY
) -> Result:
    """Request ``url``; try a second time, after ``delay`` seconds, when it is unreachable."""
    status: int | None = probe(url, fetch, timeout)
    if classify(status) == "unreachable":
        time.sleep(delay)
        status = probe(url, fetch, timeout)
    return Result(url, classify(status), status)


def check_urls(
    urls: list[str], fetch: Fetch, timeout: float, workers: int
) -> list[Result]:
    """Request several URLs, a few at a time."""
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda url: check_url(url, fetch, timeout), urls))


# ---------- Report ----------


def link_findings(links: list[Link], results: list[Result]) -> list[Finding]:
    """One line for each place that uses a link that is not ok."""
    by_url: dict[str, Result] = {result.url: result for result in results}
    return [
        Finding(link.file, link.line, f"{result.state} ({result.detail}): {link.url}")
        for link in links
        if (result := by_url.get(link.url)) and result.state != "ok"
    ]


def summary(results: list[Result]) -> str:
    """ "12 links: 10 ok, 1 unverified, 0 unreachable, 1 dead"."""
    states: Counter[str] = Counter(result.state for result in results)
    counts: str = ", ".join(f"{states[state]} {state}" for state in STATES)
    return f"{plural(len(results), 'link')}: {counts}"


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Check that the links of the report still answer."
    )
    add_source_arguments(parser)
    parser.add_argument(
        "--offline", action="store_true", help="list the links, do not request them"
    )
    parser.add_argument(
        "--strict", action="store_true", help="an unreachable link fails the check too"
    )
    parser.add_argument(
        "--timeout", type=float, default=15, help="seconds per request (default 15)"
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="requests sent at the same time (default 4)",
    )
    args: argparse.Namespace = parser.parse_args(argv)
    try:
        languages: list[str] = editions(args.root, args.lang)
    except SourceError as error:
        parser.error(str(error))

    links: list[Link] = [
        link for link in collect_links(args.root, languages) if link.url.startswith(WEB)
    ]
    urls: list[str] = sorted({link.url for link in links})
    if args.offline:
        for link in sorted(links, key=lambda link: (link.file, link.line)):
            print(format_finding(Finding(link.file, link.line, link.url), args.root))
        print(
            f"ok: {plural(len(urls), 'link')} in {plural(len(links), 'place')}, not requested"
        )
        return 0

    results: list[Result] = check_urls(urls, fetch, args.timeout, args.workers)
    for finding in ordered(link_findings(links, results)):
        print(format_finding(finding, args.root))
    failing: set[str] = {"dead", "unreachable"} if args.strict else {"dead"}
    failed: bool = any(result.state in failing for result in results)
    print(f"{'error' if failed else 'ok'}: {summary(results)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
