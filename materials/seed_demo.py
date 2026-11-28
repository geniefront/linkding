from django.contrib.auth.models import User
from django.utils import timezone

from bookmarks.models import Bookmark

user, created = User.objects.get_or_create(username="workshop")
if created:
    user.set_password("demo-workshop-100")
    user.save()
now = timezone.now()
Bookmark.objects.get_or_create(
    owner=user,
    url="https://example.com/existing",
    defaults={"date_added": now, "date_modified": now, "title": "Existing title"},
)
print("Demo user: workshop")
