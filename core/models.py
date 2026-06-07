from django.db import models


class Resident(models.Model):
    """Barangay resident record used to request and issue IDs."""

    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    suffix = models.CharField(max_length=20, blank=True)

    birthdate = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
        ]

    def __str__(self) -> str:
        full_name = f"{self.last_name}, {self.first_name}".strip(", ")
        return full_name


class IDRequest(models.Model):
    """A request from a resident to issue a Barangay ID."""

    class RequestStatus(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        IN_REVIEW = "in_review", "In Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        ISSUED = "issued", "Issued"

    resident = models.ForeignKey(Resident, on_delete=models.CASCADE, related_name="id_requests")

    request_code = models.CharField(max_length=30, unique=True)
    status = models.CharField(
        max_length=20,
        choices=RequestStatus.choices,
        default=RequestStatus.SUBMITTED,
    )

    purpose = models.CharField(max_length=255, blank=True)

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Simple workflow fields
    reviewed_by = models.CharField(max_length=120, blank=True)
    reviewed_notes = models.TextField(blank=True)

    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    issued_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.request_code} ({self.get_status_display()})"

