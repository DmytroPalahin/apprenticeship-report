import http.client

import pytest

import check_links
from check_links import (
    Link,
    Result,
    check_url,
    classify,
    collect_links,
    link_findings,
    probe,
    summary,
)

KEDRO: str = "https://docs.kedro.org/en/stable/a%20b"
# in a .tex file, a bare "%" starts a comment
KEDRO_IN_TEX: str = KEDRO.replace("%", "\\%")
INTRODUCTION: str = "fr/context/introduction.tex"


class Site:
    """A stand-in for the network: answers each request from a script, and remembers it.

    An answer is an HTTP status, or an exception that the request raises.
    """

    def __init__(self, *answers: int | Exception) -> None:
        self.answers: list[int | Exception] = list(answers)
        self.requests: list[tuple[str, str]] = []

    def __call__(self, method: str, url: str, _timeout: float) -> int:
        self.requests.append((method, url))
        answer: int | Exception = (
            self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        )
        if isinstance(answer, Exception):
            raise answer
        return answer

    @property
    def methods(self) -> list[str]:
        return [method for method, _ in self.requests]


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """No test reaches the network or waits before a second try."""

    def refuse(method: str, url: str, timeout: float) -> int:
        raise AssertionError(f"unexpected request: {method} {url}")

    monkeypatch.setattr(check_links, "fetch", refuse)
    monkeypatch.setattr(check_links.time, "sleep", lambda _seconds: None)


# ---------- The links of the sources ----------


def test_links_of_the_bibliography_and_of_the_text(tree):
    tree.append(
        INTRODUCTION,
        "Voir \\url{https://example.org/a\\_b\\#c}, \\href{https://example.org/50\\%}{ce lien}\n"
        "et \\link{https://example.net/}{celui-ci}. % \\url{https://example.org/commented}\n",
    )
    tree.append(
        "fr/glossary/terms.tex",
        "\\term{web}{Web}{Voir \\url{https://example.com/web}.}\n",
    )
    assert collect_links(tree.root, ["fr"]) == [
        Link(KEDRO, tree.path("common/bibliography/references.bib"), 5),
        Link("https://example.org/a_b#c", tree.path(INTRODUCTION), 4),
        Link("https://example.org/50%", tree.path(INTRODUCTION), 4),
        Link("https://example.net/", tree.path(INTRODUCTION), 5),
        Link("https://example.com/web", tree.path("fr/glossary/terms.tex"), 4),
    ]


def test_links_of_the_editions_that_are_checked(tree):
    tree.append("en/context/introduction.tex", "See \\url{https://example.org/en}.\n")
    assert [link.url for link in collect_links(tree.root, ["fr"])] == [KEDRO]
    assert [link.url for link in collect_links(tree.root, ["fr", "en"])] == [
        KEDRO,
        "https://example.org/en",
    ]


# ---------- Requests ----------


@pytest.mark.parametrize(
    ("status", "state"),
    [
        (200, "ok"),
        (204, "ok"),
        (304, "ok"),
        (400, "dead"),
        (401, "dead"),
        (404, "dead"),
        (410, "dead"),
        (403, "unverified"),
        (429, "unverified"),
        (500, "unreachable"),
        (503, "unreachable"),
        (None, "unreachable"),
    ],
)
def test_state_of_a_link(status, state):
    assert classify(status) == state


def test_head_is_enough_when_it_succeeds():
    site: Site = Site(200)
    assert probe("https://example.org", site, 5) == 200
    assert site.methods == ["HEAD"]


@pytest.mark.parametrize(
    "head", [405, 404, 403, 500, OSError("timed out"), http.client.BadStatusLine("x")]
)
def test_get_follows_a_head_that_fails(head):
    site: Site = Site(head, 200)
    assert probe("https://example.org", site, 5) == 200
    assert site.methods == ["HEAD", "GET"]


def test_the_answer_to_get_is_the_last_word():
    assert probe("https://example.org", Site(405, 404), 5) == 404
    assert probe("https://example.org", Site(404, OSError("reset")), 5) is None


def test_a_link_that_answers_is_requested_once():
    site: Site = Site(405, 404)
    assert check_url("https://example.org/gone", site, 5) == Result(
        "https://example.org/gone", "dead", 404
    )
    assert site.methods == ["HEAD", "GET"]


def test_an_unreachable_link_is_tried_a_second_time():
    site: Site = Site(OSError("down"), 503, 200)
    assert check_url("https://example.org", site, 5).state == "ok"
    assert site.methods == ["HEAD", "GET", "HEAD"]

    down: Site = Site(OSError("unknown host"))
    result: Result = check_url("https://nowhere.example", down, 5)
    assert (result.state, result.status, result.detail) == (
        "unreachable",
        None,
        "no answer",
    )
    assert down.methods == ["HEAD", "GET", "HEAD", "GET"]


# ---------- Report ----------


def test_each_place_of_a_bad_link_is_reported(tmp_path):
    a, b = tmp_path / "a.tex", tmp_path / "b.bib"
    links: list[Link] = [
        Link("https://x.example/1", a, 3),
        Link("https://x.example/2", a, 9),
        Link("https://x.example/1", b, 4),
    ]
    results: list[Result] = [
        Result("https://x.example/1", "dead", 404),
        Result("https://x.example/2", "ok", 200),
    ]
    assert [
        (finding.file, finding.line, finding.message)
        for finding in link_findings(links, results)
    ] == [
        (a, 3, "dead (HTTP 404): https://x.example/1"),
        (b, 4, "dead (HTTP 404): https://x.example/1"),
    ]


def test_summary_counts_every_state():
    results: list[Result] = [
        Result("a", "ok", 200),
        Result("b", "ok", 200),
        Result("c", "unverified", 403),
    ]
    assert summary(results) == "3 links: 2 ok, 1 unverified, 0 unreachable, 0 dead"


# ---------- Command line ----------


def run(tree, capsys, *options: str) -> tuple[int, list[str]]:
    status: int = check_links.main(["--root", str(tree.root), "--lang", "fr", *options])
    return status, capsys.readouterr().out.splitlines()


def test_offline_lists_the_links_without_any_request(tree, capsys):
    tree.append(
        INTRODUCTION,
        f"Voir \\url{{{KEDRO_IN_TEX}}} et \\href{{mailto:a@example.com}}{{ce contact}}.\n",
    )
    assert run(tree, capsys, "--offline") == (
        0,
        [
            f"src/common/bibliography/references.bib:5: {KEDRO}",
            f"src/fr/context/introduction.tex:4: {KEDRO}",
            "ok: 1 link in 2 places, not requested",
        ],
    )


def test_every_link_answers(tree, capsys, monkeypatch):
    site: Site = Site(200)
    monkeypatch.setattr(check_links, "fetch", site)
    assert run(tree, capsys) == (
        0,
        ["ok: 1 link: 1 ok, 0 unverified, 0 unreachable, 0 dead"],
    )
    assert site.requests == [("HEAD", KEDRO)]


def test_a_dead_link_fails_the_check(tree, capsys, monkeypatch):
    tree.append(
        INTRODUCTION,
        f"Voir \\url{{{KEDRO_IN_TEX}}} et \\url{{https://example.org/ok}}.\n",
    )
    monkeypatch.setattr(
        check_links,
        "fetch",
        lambda _method, url, _timeout: 404 if url == KEDRO else 200,
    )
    assert run(tree, capsys) == (
        1,
        [
            f"src/common/bibliography/references.bib:5: dead (HTTP 404): {KEDRO}",
            f"src/fr/context/introduction.tex:4: dead (HTTP 404): {KEDRO}",
            "error: 2 links: 1 ok, 0 unverified, 0 unreachable, 1 dead",
        ],
    )


def test_a_site_that_refuses_scripts_does_not_fail_the_check(tree, capsys, monkeypatch):
    monkeypatch.setattr(check_links, "fetch", Site(403))
    assert run(tree, capsys, "--strict") == (
        0,
        [
            f"src/common/bibliography/references.bib:5: unverified (HTTP 403): {KEDRO}",
            "ok: 1 link: 0 ok, 1 unverified, 0 unreachable, 0 dead",
        ],
    )


def test_an_unreachable_link_fails_only_a_strict_check(tree, capsys, monkeypatch):
    monkeypatch.setattr(check_links, "fetch", Site(OSError("timed out")))
    line: str = (
        f"src/common/bibliography/references.bib:5: unreachable (no answer): {KEDRO}"
    )
    assert run(tree, capsys) == (
        0,
        [line, "ok: 1 link: 0 ok, 0 unverified, 1 unreachable, 0 dead"],
    )
    assert run(tree, capsys, "--strict") == (
        1,
        [line, "error: 1 link: 0 ok, 0 unverified, 1 unreachable, 0 dead"],
    )
