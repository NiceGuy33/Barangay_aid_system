from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("signup/", views.SignUpView.as_view(), name="signup"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),

    path("residents/new/", views.resident_create, name="resident_create"),
    path("residents/<int:pk>/", views.resident_detail, name="resident_detail"),
    path("residents/<int:pk>/edit/", views.resident_edit, name="resident_edit"),
    path("residents/<int:pk>/delete/", views.resident_delete, name="resident_delete"),
    path("residents/<int:resident_pk>/requests/new/", views.idrequest_create, name="idrequest_create"),

    path("idrequests/<int:pk>/approve/", views.idrequest_approve, name="idrequest_approve"),
    path("idrequests/<int:pk>/reject/", views.idrequest_reject, name="idrequest_reject"),
    path("idrequests/<int:pk>/issue/", views.idrequest_issue, name="idrequest_issue"),
    path("idrequests/<int:pk>/delete/", views.idrequest_delete, name="idrequest_delete"),
]


