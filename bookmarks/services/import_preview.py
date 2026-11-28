from dataclasses import dataclass

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.db.models import Q

from bookmarks.models import Bookmark
from bookmarks.services.parser import parse
from bookmarks.utils import normalize_url

MAX_PREVIEW_BYTES = 256 * 1024
MAX_PREVIEW_ITEMS = 500
validate_url = URLValidator(schemes=["http", "https"])


@dataclass(frozen=True)
class PreviewRow:
    index: int
    title: str
    url: str
    normalized_url: str
    status: str


def preview_netscape(html: str, user: User) -> list[PreviewRow]:
    candidates = parse(html)
    if (len(candidates) > MAX_PREVIEW_ITEMS):
        raise ValidationError(
            f"Too many items in the import file. Maximum allowed is {MAX_PREVIEW_ITEMS}.")

    existing = set()
    for normalized, url in (
        Bookmark.objects.filter(owner=user)
        .filter(
            Q(url_normalized__in=[item.href_normalized for item in candidates])
            | Q(url_normalized="", url__in=[item.href for item in candidates])
        )
        .values_list("url_normalized", "url")
    ):
        existing.add(normalized or normalize_url(url))

    seen = set()
    rows = []
    for index, item in enumerate(candidates):
        try:
            validate_url(item.href or "")
            if not item.href_normalized or len(item.href) > 2048:
                raise ValidationError("Invalid bookmark URL")
        except ValidationError:
            status = "Invalid URL"
        else:
            if item.href_normalized in existing:
                status = "Already saved"
            elif item.href_normalized in seen:
                status = "Duplicate in file"
            else:
                status = "New"
            seen.add(item.href_normalized)
        rows.append(
            PreviewRow(index, item.title, item.href,
                       item.href_normalized, status)
        )
    return rows
