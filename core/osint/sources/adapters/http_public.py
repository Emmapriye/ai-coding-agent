from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from html import unescape
import re


class HTTPPublicSource:
    """
    Minimal public-web retrieval adapter.

    Only retrieves explicitly supplied public URLs.
    It does not bypass authentication, access controls,
    robots restrictions, or private systems.
    """

    name = "http_public"

    def __init__(self, timeout=10):
        self.timeout = timeout

    def fetch(self, url):
        request = Request(
            url,
            headers={
                "User-Agent": "AI-OSINT-Research/1.0"
            },
        )

        try:
            with urlopen(
                request,
                timeout=self.timeout,
            ) as response:

                raw = response.read()

                content_type = response.headers.get(
                    "Content-Type",
                    "",
                )

                text = raw.decode(
                    "utf-8",
                    errors="replace",
                )

                # Basic HTML-to-text cleanup.
                if "html" in content_type.lower():
                    text = re.sub(
                        r"<script.*?</script>",
                        " ",
                        text,
                        flags=re.I | re.S,
                    )

                    text = re.sub(
                        r"<style.*?</style>",
                        " ",
                        text,
                        flags=re.I | re.S,
                    )

                    text = re.sub(
                        r"<[^>]+>",
                        " ",
                        text,
                    )

                    text = unescape(text)

                text = re.sub(
                    r"\s+",
                    " ",
                    text,
                ).strip()

                return {
                    "success": True,
                    "url": url,
                    "content": text,
                    "content_type": content_type,
                    "status_code": getattr(
                        response,
                        "status",
                        200,
                    ),
                }

        except HTTPError as exc:
            return {
                "success": False,
                "url": url,
                "error": f"HTTP {exc.code}",
            }

        except URLError as exc:
            return {
                "success": False,
                "url": url,
                "error": str(exc.reason),
            }

        except Exception as exc:
            return {
                "success": False,
                "url": url,
                "error": str(exc),
            }
