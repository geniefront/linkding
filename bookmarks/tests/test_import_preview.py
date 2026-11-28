from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookmarks.models import Bookmark, Tag

BOOKMARKS = b"""<!DOCTYPE NETSCAPE-Bookmark-file-1>
<DL><P>
<DT><A HREF="https://example.com/existing">Already here</A>
<DT><A HREF="https://example.com/new" TAGS="shard-tag">Workshop New</A>
<DT><A HREF="https://example.com/new">Duplicate</A>
<DT><A HREF="https://example.com/later" TAGS="not-selected">Try Later</A>
<DT><A HREF="bad-link">Malformed</A>
</DL><P>
"""


class ImportPreviewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("operator", password="local-pass")
        now = timezone.now()
        Bookmark.objects.create(
            owner=self.user, url="https://example.com/existing",
            title="Existing title", date_added=now, date_modified=now,
        )
        self.client.force_login(self.user)
        self.url = reverse("linkding:settings.import")

    def preview(self):
        return self.client.post(
            self.url,
            {
                "import_file": SimpleUploadedFile("bookmarks.html", BOOKMARKS),
                "mode": "preview",
            },
        )

    def test_preview_classifies_rows_without_writing_bookmarks_or_tags(self):
        response = self.preview()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [row.status for row in response.context["rows"]],
            ["Already saved", "New", "Duplicate in file", "New", "Invalid URL"],
        )
        self.assertContains(response, "Bookmark import preview")
        self.assertEqual(Bookmark.objects.count(), 1)
        self.assertFalse(Tag.objects.exists())
