from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Resident, IDRequest
from .views import _generate_request_code
import datetime


class BarangayAIDSystemTests(TestCase):
    def setUp(self):
        # Create users
        self.normal_user = User.objects.create_user(username="normaluser", password="password123")
        self.staff_user = User.objects.create_user(username="staffuser", password="password123", is_staff=True)
        
        # Create a resident
        self.resident = Resident.objects.create(
            first_name="Juan",
            middle_name="Protacio",
            last_name="Dela Cruz",
            suffix="Jr.",
            birthdate=datetime.date(1990, 5, 12),
            address="123 Barangay Rizal Street"
        )
        
        # Create an ID request
        self.id_request = IDRequest.objects.create(
            resident=self.resident,
            request_code="BAR-1-TESTCODE",
            purpose="Employment Requirements"
        )

    def test_resident_str(self):
        self.assertEqual(str(self.resident), "Dela Cruz, Juan")

    def test_id_request_str(self):
        self.assertEqual(str(self.id_request), "BAR-1-TESTCODE (Submitted)")

    def test_request_code_generator(self):
        code1 = _generate_request_code(self.resident.pk)
        code2 = _generate_request_code(self.resident.pk)
        self.assertNotEqual(code1, code2)
        self.assertTrue(code1.startswith(f"BAR-{self.resident.pk}-"))

    def test_dashboard_access_required(self):
        # Unauthenticated user should be redirected to login page
        response = self.client.get(reverse("core:dashboard"))
        self.assertRedirects(response, f"/login/?next=/")

    def test_dashboard_logged_in(self):
        self.client.login(username="normaluser", password="password123")
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dela Cruz, Juan")

    def test_dashboard_search(self):
        self.client.login(username="normaluser", password="password123")
        
        # Search for existing resident
        response = self.client.get(reverse("core:dashboard") + "?q=Juan")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dela Cruz, Juan")
        
        # Search for non-existing resident
        response = self.client.get(reverse("core:dashboard") + "?q=NonExistent")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No residents found.")

    def test_resident_create_edit_delete(self):
        self.client.login(username="normaluser", password="password123")
        
        # Create resident
        response = self.client.post(reverse("core:resident_create"), {
            "first_name": "Maria",
            "last_name": "Clara",
            "address": "Pasay City"
        })
        # Redirects to detail page of new resident (pk=2 since resident in setUp is pk=1)
        new_resident = Resident.objects.get(first_name="Maria")
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": new_resident.pk}))
        
        # Edit resident
        response = self.client.post(reverse("core:resident_edit", kwargs={"pk": new_resident.pk}), {
            "first_name": "Maria",
            "last_name": "Clara-Salvi",
            "address": "Intramuros"
        })
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": new_resident.pk}))
        new_resident.refresh_from_db()
        self.assertEqual(new_resident.last_name, "Clara-Salvi")
        self.assertEqual(new_resident.address, "Intramuros")
        
        # Delete resident
        response = self.client.post(reverse("core:resident_delete", kwargs={"pk": new_resident.pk}))
        self.assertRedirects(response, reverse("core:dashboard"))
        with self.assertRaises(Resident.DoesNotExist):
            Resident.objects.get(pk=new_resident.pk)

    def test_id_request_creation_and_cancellation(self):
        self.client.login(username="normaluser", password="password123")
        
        # Create request
        response = self.client.post(reverse("core:idrequest_create", kwargs={"resident_pk": self.resident.pk}), {
            "purpose": "Bank Transaction"
        })
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": self.resident.pk}))
        
        # Verify request exists in database
        requests = IDRequest.objects.filter(resident=self.resident, purpose="Bank Transaction")
        self.assertTrue(requests.exists())
        req = requests.first()
        self.assertEqual(req.status, IDRequest.RequestStatus.SUBMITTED)
        
        # Cancel request (normal user)
        response = self.client.post(reverse("core:idrequest_delete", kwargs={"pk": req.pk}))
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": self.resident.pk}))
        self.assertFalse(IDRequest.objects.filter(pk=req.pk).exists())

    def test_workflow_transitions_and_permissions(self):
        # Normal user cannot approve/reject/issue
        self.client.login(username="normaluser", password="password123")
        
        # Try to approve
        response = self.client.post(reverse("core:idrequest_approve", kwargs={"pk": self.id_request.pk}))
        # Redirects to login since it uses user_passes_test is_staff
        self.assertEqual(response.status_code, 302)
        self.id_request.refresh_from_db()
        self.assertEqual(self.id_request.status, IDRequest.RequestStatus.SUBMITTED)
        
        # Login as staff user
        self.client.login(username="staffuser", password="password123")
        
        # Step 1: Open approve view (should transition to in_review automatically)
        response = self.client.get(reverse("core:idrequest_approve", kwargs={"pk": self.id_request.pk}))
        self.assertEqual(response.status_code, 200)
        self.id_request.refresh_from_db()
        self.assertEqual(self.id_request.status, IDRequest.RequestStatus.IN_REVIEW)
        
        # Step 2: Approve the request
        response = self.client.post(reverse("core:idrequest_approve", kwargs={"pk": self.id_request.pk}), {
            "reviewed_notes": "All documents are valid."
        })
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": self.resident.pk}))
        self.id_request.refresh_from_db()
        self.assertEqual(self.id_request.status, IDRequest.RequestStatus.APPROVED)
        self.assertEqual(self.id_request.reviewed_notes, "All documents are valid.")
        self.assertEqual(self.id_request.reviewed_by, "staffuser")
        
        # Step 3: Issue the ID
        response = self.client.post(reverse("core:idrequest_issue", kwargs={"pk": self.id_request.pk}))
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": self.resident.pk}))
        self.id_request.refresh_from_db()
        self.assertEqual(self.id_request.status, IDRequest.RequestStatus.ISSUED)
        
        # Normal user tries to cancel/delete an ISSUED request (should be forbidden)
        self.client.login(username="normaluser", password="password123")
        response = self.client.post(reverse("core:idrequest_delete", kwargs={"pk": self.id_request.pk}))
        self.assertRedirects(response, reverse("core:resident_detail", kwargs={"pk": self.resident.pk}))
        # Request should still exist because deletion was blocked
        self.assertTrue(IDRequest.objects.filter(pk=self.id_request.pk).exists())

    def test_user_signup(self):
        response = self.client.post(reverse("core:signup"), {
            "username": "newtestuser",
            "email": "newtest@example.com",
            "password1": "Secr3tP@ss!",
            "password2": "Secr3tP@ss!"
        })
        self.assertRedirects(response, reverse("core:dashboard"))
        self.assertTrue(User.objects.filter(username="newtestuser").exists())

