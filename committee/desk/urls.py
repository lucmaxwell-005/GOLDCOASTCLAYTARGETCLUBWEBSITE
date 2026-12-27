from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from . import views
from .public import public

urlpatterns = [
    path("committee/preview/<int:pk>/", views.preview),
    path("committee/undo/", views.undo),
    path("committee/events.js", views.events_js),
    path("committee/", views.desk),
    path("committee/login/", LoginView.as_view(template_name="login.html")),
    path("committee/logout/", LogoutView.as_view()),
    path("committee/password/", views.ChangePassword.as_view()),
    path("committee/setup/", views.setup),
    path("committee/team/", views.team),
    path("committee/edit/", views.edit),
    path("committee/review/<int:pk>/", views.review),
    path("committee/download/<int:pk>/", views.download),
    path("", public),
    path("<path:path>", public),
]
