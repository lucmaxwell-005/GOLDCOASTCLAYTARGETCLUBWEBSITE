from django.db import models


class Revision(models.Model):
    # Append-only snapshots. Published history remains available after a rollback.
    key = models.CharField(max_length=180, db_index=True)
    title = models.CharField(max_length=160)
    body = models.TextField(blank=True)
    pdf = models.BinaryField(null=True)
    author = models.CharField(max_length=150)
    created = models.DateTimeField(auto_now_add=True)
    live = models.BooleanField(default=False)
    withdrawn = models.BooleanField(default=False)

    issue_month = models.CharField(max_length=7, blank=True)
    publisher = models.CharField(max_length=150, blank=True)
    base_version = models.PositiveIntegerField(null=True)
    legacy_title = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ["-pk"]
