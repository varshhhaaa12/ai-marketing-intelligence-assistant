
import ipaddress
import socket
from urllib.parse import urljoin, urlsplit, urldefrag

import requests
from bs4 import BeautifulSoup


MAX_RESPONSE_BYTES = 5 * 1024 * 1024
MAX_REDIRECTS = 5

HEADERS = {
    "User-Agent": "MarketingIntelligenceBot/1.0"
}

REQUEST_TIMEOUT = (5, 10)


def validate_public_url(url):
    """Allow HTTP(S) URLs that resolve only to public IP addresses."""

    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.username
            or parsed.password
        ):
            return False

        _ = parsed.port
        hostname = parsed.hostname

        if hostname.lower() == "localhost":
            return False

        try:
            addresses = [ipaddress.ip_address(hostname)]
        except ValueError:
            addresses = [
                ipaddress.ip_address(result[4][0])
                for result in socket.getaddrinfo(
                    hostname,
                    parsed.port or (
                        443 if parsed.scheme == "https" else 80
                    )
                )
            ]

        return bool(addresses) and all(
            address.is_global for address in addresses
        )

    except (ValueError, OSError):
        return False


def normalize_hostname(hostname):
    """Normalize hostnames so www.example.com matches example.com."""

    if not hostname:
        return ""

    hostname = hostname.lower().rstrip(".")

    if hostname.startswith("www."):
        hostname = hostname[4:]

    return hostname


def get_page_response(url):
    """Request a URL while validating every redirect destination."""

    current_url = url

    for _ in range(MAX_REDIRECTS + 1):

        if not validate_public_url(current_url):
            raise ValueError(
                "URL is invalid or resolves to a non-public address."
            )

        response = requests.get(
            current_url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=False,
            stream=True
        )

        if response.is_redirect or response.is_permanent_redirect:
            location = response.headers.get("Location")
            response.close()

            if not location:
                raise ValueError(
                    "Redirect response has no Location header."
                )

            current_url = urljoin(current_url, location)
            continue

        return response, current_url

    raise ValueError("Too many redirects.")


def check_internal_link(url, found_on):
    """
    Check an internal link and report HTTP 4xx/5xx responses.

    HEAD is attempted first. GET is used as a fallback when
    the server does not support HEAD.
    """

    current_url = url

    try:
        for _ in range(MAX_REDIRECTS + 1):

            if not validate_public_url(current_url):
                return {
                    "url": url,
                    "found_on": found_on,
                    "status_code": None,
                    "error": "URL is invalid or resolves to a non-public address."
                }

            response = requests.head(
                current_url,
                headers=HEADERS,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False
            )

            if response.is_redirect or response.is_permanent_redirect:
                location = response.headers.get("Location")
                response.close()

                if not location:
                    return {
                        "url": url,
                        "found_on": found_on,
                        "status_code": None,
                        "error": "Redirect response has no Location header."
                    }

                current_url = urljoin(current_url, location)
                continue

            status_code = response.status_code
            response.close()

            # Some websites do not support HEAD requests.
            if status_code in (403, 405, 501):
                response = requests.get(
                    current_url,
                    headers=HEADERS,
                    timeout=REQUEST_TIMEOUT,
                    allow_redirects=False,
                    stream=True
                )

                if response.is_redirect or response.is_permanent_redirect:
                    location = response.headers.get("Location")
                    response.close()

                    if not location:
                        return {
                            "url": url,
                            "found_on": found_on,
                            "status_code": None,
                            "error": "Redirect response has no Location header."
                        }

                    current_url = urljoin(current_url, location)
                    continue

                status_code = response.status_code
                response.close()

            if status_code >= 400:
                return {
                    "url": url,
                    "found_on": found_on,
                    "status_code": status_code
                }

            return None

        return {
            "url": url,
            "found_on": found_on,
            "status_code": None,
            "error": "Too many redirects."
        }

    except requests.RequestException as error:
        return {
            "url": url,
            "found_on": found_on,
            "status_code": None,
            "error": str(error)
        }


def fetch_page(url):
    """Fetch a page and extract SEO information and broken internal links."""

    response = None

    try:
        response, current_url = get_page_response(url)

        if response.status_code >= 400:
            raise ValueError(
                f"Website returned HTTP {response.status_code}"
            )

        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            raise ValueError(
                "The URL did not return an HTML page."
            )

        content = bytearray()

        for chunk in response.iter_content(chunk_size=8192):
            content.extend(chunk)

            if len(content) > MAX_RESPONSE_BYTES:
                raise ValueError(
                    "HTML page exceeds the 5 MB limit."
                )

        soup = BeautifulSoup(bytes(content), "html.parser")

        title_tag = soup.find("title")

        meta_tag = soup.find(
            "meta",
            attrs={
                "name": lambda value:
                    value and value.lower() == "description"
            }
        )

        title = (
            title_tag.get_text(strip=True)
            if title_tag else None
        )

        description = (
            meta_tag.get("content", "").strip()
            if meta_tag else None
        )

        headings = [
            heading.get_text(" ", strip=True)
            for heading in soup.find_all("h1")
        ]

        page_host = normalize_hostname(
            urlsplit(current_url).hostname
        )

        internal_links = set()
        external_links = set()

        for link in soup.find_all("a", href=True):
            href = link["href"].strip()

            if not href:
                continue

            absolute_url = urldefrag(
                urljoin(current_url, href)
            ).url

            parsed_link = urlsplit(absolute_url)

            if (
                parsed_link.scheme not in ("http", "https")
                or not parsed_link.hostname
            ):
                continue

            link_host = normalize_hostname(
                parsed_link.hostname
            )

            if link_host == page_host:
                internal_links.add(absolute_url)
            else:
                external_links.add(absolute_url)

        # Check every unique internal link.
        broken_internal_links = []

        for internal_link in sorted(internal_links):
            result = check_internal_link(
                internal_link,
                current_url
            )

            if result is not None:
                broken_internal_links.append(result)

        images = [
            {
                "src": image.get("src"),
                "has_alt": bool(
                    image.get("alt", "").strip()
                )
            }
            for image in soup.find_all("img")
        ]

        return {
            "url": current_url,
            "http_status": response.status_code,
            "title": title,
            "title_length": len(title) if title else 0,
            "meta_description": description,
            "meta_description_length": (
                len(description) if description else 0
            ),
            "h1_headings": headings,
            "internal_links": sorted(internal_links),
            "external_links": sorted(external_links),
            "broken_internal_links": broken_internal_links,
            "broken_internal_links_count": len(
                broken_internal_links
            ),
            "images": images
        }

    finally:
        if response is not None:
            response.close()
