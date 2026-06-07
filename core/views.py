from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from .forms import IDRequestForm, IDRequestReviewForm, ResidentForm, SignUpForm
from .models import IDRequest, Resident

from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import user_passes_test


@login_required
def idrequest_create(request, resident_pk: int):
    resident = get_object_or_404(Resident, pk=resident_pk)
    if request.method == "POST":
        form = IDRequestForm(request.POST)
        if form.is_valid():
            idreq = form.save(commit=False)
            idreq.resident = resident
            # Collision-safe generation with retry (unique constraint on model will enforce final guard)
            for _ in range(10):
                candidate = _generate_request_code(resident.pk)
                if not IDRequest.objects.filter(request_code=candidate).exists():
                    idreq.request_code = candidate
                    break
            idreq.save()
            messages.success(request, f"ID request {idreq.request_code} has been created.")
            return redirect("core:resident_detail", pk=resident.pk)
    else:
        form = IDRequestForm()
    return render(request, "core/idrequest_form.html", {"form": form, "resident": resident})




def _is_staff_user(user):
    return user.is_authenticated and user.is_staff


class SignUpView(View):
    def get(self, request):
        form = SignUpForm()
        return render(request, "registration/signup.html", {"form": form})

    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("core:dashboard")
        return render(request, "registration/signup.html", {"form": form})


class CustomLoginView(LoginView):
    authentication_form = AuthenticationForm
    template_name = "registration/login.html"


class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("core:login")


@login_required
def dashboard(request):
    query = request.GET.get("q", "").strip()
    
    residents_count = Resident.objects.count()
    requests_count = IDRequest.objects.count()
    pending_count = IDRequest.objects.filter(status__in=[IDRequest.RequestStatus.SUBMITTED, IDRequest.RequestStatus.IN_REVIEW]).count()
    
    if query:
        from django.db.models import Q
        my_residents = Resident.objects.filter(
            Q(first_name__icontains=query) |
            Q(middle_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(address__icontains=query)
        )
    else:
        my_residents = Resident.objects.all()[:10]
        
    return render(
        request,
        "core/dashboard.html",
        {
            "residents_count": residents_count,
            "requests_count": requests_count,
            "pending_count": pending_count,
            "my_residents": my_residents,
            "query": query,
        },
    )


@login_required
def resident_create(request):
    if request.method == "POST":
        form = ResidentForm(request.POST)
        if form.is_valid():
            resident = form.save()
            return redirect("core:resident_detail", pk=resident.pk)
    else:
        form = ResidentForm()
    return render(request, "core/resident_form.html", {"form": form})

@login_required
def resident_edit(request, pk: int):
    resident = get_object_or_404(Resident, pk=pk)
    if request.method == "POST":
        form = ResidentForm(request.POST, instance=resident)
        if form.is_valid():
            resident = form.save()
            messages.success(request, f"Resident {resident} updated successfully.")
            return redirect("core:resident_detail", pk=resident.pk)
    else:
        form = ResidentForm(instance=resident)
    return render(request, "core/resident_form.html", {"form": form, "resident": resident, "is_edit": True})


@login_required
def resident_delete(request, pk: int):
    resident = get_object_or_404(Resident, pk=pk)
    if request.method == "POST":
        name = str(resident)
        resident.delete()
        messages.success(request, f"Resident {name} and all their ID requests have been deleted.")
        return redirect("core:dashboard")
    return render(request, "core/resident_confirm_delete.html", {"resident": resident})


@login_required
def resident_detail(request, pk: int):
    resident = get_object_or_404(Resident, pk=pk)
    requests = resident.id_requests.all().order_by("-submitted_at")
    return render(request, "core/resident_detail.html", {"resident": resident, "requests": requests})


def _generate_request_code(resident_pk: int) -> str:
    """Collision-resistant-ish request code generator.

    Uses random + resident pk so it remains human-readable.
    (We still rely on the DB unique constraint as the final guard.)
    """
    import secrets

    return f"BAR-{resident_pk}-{secrets.token_hex(4).upper()}"


@user_passes_test(_is_staff_user)
def idrequest_approve(request, pk: int):
    idreq = get_object_or_404(IDRequest, pk=pk)

    if idreq.status == IDRequest.RequestStatus.SUBMITTED:
        idreq.status = IDRequest.RequestStatus.IN_REVIEW
        idreq.reviewed_by = str(request.user)
        idreq.save()

    if request.method == "POST":
        form = IDRequestReviewForm(request.POST, instance=idreq)
        if form.is_valid():
            if idreq.status in {IDRequest.RequestStatus.SUBMITTED, IDRequest.RequestStatus.IN_REVIEW}:
                idreq = form.save(commit=False)
                idreq.status = IDRequest.RequestStatus.APPROVED
                idreq.reviewed_by = str(request.user)
                idreq.approved_at = idreq.approved_at or idreq.updated_at
                idreq.save()
                messages.success(request, f"ID request {idreq.request_code} has been approved.")
            return redirect("core:resident_detail", pk=idreq.resident.pk)
    else:
        form = IDRequestReviewForm(instance=idreq)

    return render(request, "core/idrequest_form.html", {"form": form, "resident": idreq.resident, "idreq": idreq, "action_name": "Approve"})


@user_passes_test(_is_staff_user)
def idrequest_reject(request, pk: int):
    idreq = get_object_or_404(IDRequest, pk=pk)

    if idreq.status == IDRequest.RequestStatus.SUBMITTED:
        idreq.status = IDRequest.RequestStatus.IN_REVIEW
        idreq.reviewed_by = str(request.user)
        idreq.save()

    if request.method == "POST":
        form = IDRequestReviewForm(request.POST, instance=idreq)
        if form.is_valid():
            if idreq.status in {IDRequest.RequestStatus.SUBMITTED, IDRequest.RequestStatus.IN_REVIEW}:
                idreq = form.save(commit=False)
                idreq.status = IDRequest.RequestStatus.REJECTED
                idreq.reviewed_by = str(request.user)
                idreq.rejected_at = idreq.rejected_at or idreq.updated_at
                idreq.save()
                messages.warning(request, f"ID request {idreq.request_code} has been rejected.")
            return redirect("core:resident_detail", pk=idreq.resident.pk)
    else:
        form = IDRequestReviewForm(instance=idreq)

    return render(request, "core/idrequest_form.html", {"form": form, "resident": idreq.resident, "idreq": idreq, "action_name": "Reject"})


@user_passes_test(_is_staff_user)
def idrequest_issue(request, pk: int):
    idreq = get_object_or_404(IDRequest, pk=pk)

    if request.method == "POST":
        if idreq.status == IDRequest.RequestStatus.APPROVED:
            idreq.status = IDRequest.RequestStatus.ISSUED
            idreq.reviewed_by = str(request.user)
            idreq.issued_at = idreq.issued_at or idreq.updated_at
            idreq.save()
            messages.success(request, f"ID request {idreq.request_code} has been issued.")
        return redirect("core:resident_detail", pk=idreq.resident.pk)

    return render(
        request,
        "core/idrequest_form.html",
        {"form": IDRequestReviewForm(instance=idreq), "resident": idreq.resident, "idreq": idreq, "action_name": "Issue"},
    )


@login_required
def idrequest_delete(request, pk: int):
    idreq = get_object_or_404(IDRequest, pk=pk)
    
    if not request.user.is_staff and idreq.status not in {IDRequest.RequestStatus.SUBMITTED, IDRequest.RequestStatus.IN_REVIEW}:
        messages.error(request, "You cannot delete/cancel an ID request that has already been approved, rejected, or issued.")
        return redirect("core:resident_detail", pk=idreq.resident.pk)
        
    resident_pk = idreq.resident.pk
    code = idreq.request_code
    
    if request.method == "POST":
        idreq.delete()
        messages.success(request, f"ID request {code} has been cancelled.")
        return redirect("core:resident_detail", pk=resident_pk)
        
    return render(
        request, 
        "core/idrequest_confirm_delete.html", 
        {"idreq": idreq, "resident": idreq.resident}
    )




