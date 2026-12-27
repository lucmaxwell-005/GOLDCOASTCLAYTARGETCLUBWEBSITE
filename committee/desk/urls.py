from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.urls import path
from . import views
from .public import public

urlpatterns = [
    path("committee/", views.desk),
    path("committee/login/", LoginView.as_view(template_name="login.html")),
    path("committee/logout/", LogoutView.as_view()),
    path("committee/password/", PasswordChangeView.as_view(template_name="account.html", success_url="/committee/")),
    path("committee/setup/", views.setup),
    path("committee/team/", views.team),
    path("committee/edit/", views.edit),
    path("committee/review/<int:pk>/", views.review),
    path("committee/download/<int:pk>/", views.download),
    path("", public),
    path("<path:path>", public),
]
