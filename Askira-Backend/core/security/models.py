from django.db import models

class CSPViolation(models.Model):
    """
    Model for storing Content Security Policy violation reports.

    This model stores CSP violation reports sent by browsers for later analysis.
    """

    # Basic information about the violation
    blocked_uri = models.CharField(max_length=50,blank=True, help_text="The URI that was blocked")
    violated_directive = models.CharField(max_length=50,blank=True, help_text="The directive that was violated")
    document_uri = models.TextField(blank=True, help_text="The URI of the document where the violation occurred")
    referrer = models.TextField(blank=True, help_text="The referrer of the document where the violation occurred")

    # Source information
    source_file = models.TextField(blank=True, help_text="The source file where the violation occurred")
    line_number = models.TextField(blank=True, help_text="The line number where the violation occurred")
    column_number = models.TextField(blank=True, help_text="The column number where the violation occurred")

    # Request information
    user_agent = models.TextField(blank=True, help_text="The user agent of the browser that reported the violation")
    ip_address = models.GenericIPAddressField(blank=True, null=True, help_text="The IP address of the client that reported the violation")

    # Full report
    report = models.TextField(blank=True, help_text="The full CSP violation report as JSON")

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, help_text="When the violation was reported")

    class Meta:
        verbose_name = "CSP Violation"
        verbose_name_plural = "CSP Violations"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["-created_at"], name='csp_created_at_idx'),
            models.Index(fields=["violated_directive"], name='directive_idx'),
            models.Index(fields=["blocked_uri"], name='blocked_uri_idx'),
        ]

    def __str__(self):
        return f"{self.violated_directive} violated by {self.blocked_uri}"