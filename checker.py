
"""Check Markdown files for broken links."""

import re
import socket
import ipaddress
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError


LINK_PATTERN = re.compile(
    r"!?\[[^\]]*\]\(\s*(<[^>]+>|[^)\s]+)"
)


@dataclass
class LinkIssue:
    file: str
    link: str
    message: str


def extract_links(content: str) -> list[str]:
    """Extract ordinary inline Markdown links and images."""
    links = []

    for match in LINK_PATTERN.finditer(content):
        link = match.group(1).strip("<>")
        if link:
            links.append(link)

    return links


def is_public_host(hostname: str) -> bool:
    """Reject local and non-public IP addresses."""
    if not hostname:
        return False

    if hostname.lower() == "localhost":
        return False

    try:
        addresses = socket.getaddrinfo(
            hostname, None, type=socket.SOCK_STREAM
        )

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])
            if not ip.is_global:
                return False

        return bool(addresses)

    except (OSError, ValueError):
        return False


class NoRedirectHandler(HTTPRedirectHandler):
    """Do not automatically follow redirects."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def check_external_link(url: str, timeout: int = 5) -> str | None:
    """Check a public HTTP(S) link without following redirects."""
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        return "Unsupported URL scheme"

    if parsed.username or parsed.password:
        return "URLs containing credentials are not allowed"

    if not is_public_host(parsed.hostname or ""):
        return "Host is not publicly accessible or could not be resolved"

    request = Request(
        url,
        method="HEAD",
        headers={"User-Agent": "MarkdownLinkDoctor/0.1"},
    )

    opener = build_opener(NoRedirectHandler())

    try:
        response = opener.open(request, timeout=timeout)
        response.close()
        return None

    except HTTPError as error:
        if error.code in {405, 501}:
            return "Server does not support HEAD requests"
        if 300 <= error.code < 400:
            return None
        return f"HTTP {error.code}"

    except (URLError, TimeoutError, OSError) as error:
        return f"Connection failed: {error}"


def check_file(
    markdown_file: Path,
    check_external: bool = False,
    timeout: int = 5,
) -> list[LinkIssue]:
    """Find broken local links and optionally check external links."""
    issues = []
    content = markdown_file.read_text(encoding="utf-8")

    for link in extract_links(content):
        parsed = urlparse(link)

        # Ignore anchors and email links.
        if link.startswith("#") or parsed.scheme == "mailto":
            continue

        # Check external links only when requested.
        if parsed.scheme in {"http", "https"}:
            if check_external:
                error = check_external_link(link, timeout)
                if error:
                    issues.append(
                        LinkIssue(str(markdown_file), link, error)
                    )
            continue

        if parsed.scheme:
            continue

        # Resolve relative links against the Markdown file.
        target = unquote(parsed.path)

        if not target:
            continue

        target_path = (
            markdown_file.parent / target
        ).resolve()

        if not target_path.exists():
            issues.append(
                LinkIssue(
                    str(markdown_file),
                    link,
                    "Local file does not exist",
                )
            )

    return issues


def check_directory(
    directory: Path,
    check_external: bool = False,
    timeout: int = 5,
) -> list[LinkIssue]:
    """Check all Markdown files in a directory."""
    issues = []

    for markdown_file in sorted(directory.rglob("*.md")):
        if ".git" in markdown_file.parts:
            continue

        issues.extend(
            check_file(
                markdown_file,
                check_external=check_external,
                timeout=timeout,
            )
        )

    return issues
