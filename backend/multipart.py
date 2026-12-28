from email.parser import BytesParser
from email.policy import HTTP


def parse_file(
    content_type: str, body: bytes, field: str = "file"
) -> tuple[str | None, bytes | None]:
    raw = f"Content-Type: {content_type}\r\n\r\n".encode() + body
    message = BytesParser(policy=HTTP).parsebytes(raw)

    if not message.is_multipart():
        return None, None

    for part in message.iter_parts():
        if part.get_param("name", header="content-disposition") == field:
            return _fix_name(part.get_filename()), part.get_payload(decode=True)

    return None, None


def _fix_name(name: str | None) -> str | None:
    """The browser sends the name as UTF-8 bytes, but the email system reads them as ASCII; we return the correct UTF-8."""

    if name is None:
        return None
    try:
        return name.encode("ascii", "surrogateescape").decode("utf-8")
    except UnicodeError:
        return name.encode("utf-8", "surrogateescape").decode("utf-8", "replace")
