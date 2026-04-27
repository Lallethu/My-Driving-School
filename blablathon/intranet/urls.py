from django.urls import path, include
from . import views

app_name = "intranet"

urlpatterns = [
    path("", views.intranet_home, name="intranet_home"),
    path(
        "lesson_appointment/",
        views.intranet_lesson_appointment,
        name="intranet_lesson_appointment",
    ),
    path(
        "forfait_appointment/",
        views.intranet_forfait_appointment,
        name="intranet_forfait_appointment",
    ),
    path(
        "accords_forfait/",
        views.intranet_accords_forfait,
        name="intranet_accords_forfait",
    ),
    path(
        "accords_lesson/", views.intranet_accords_lesson, name="intranet_accords_lesson"
    ),
    path("login/", views.intranet_login, name="intranet_login"),
    path("logout/", views.intranet_logout, name="intranet_logout"),
    path("register/", views.intranet_register, name="intranet_register"),
    path("profile/", views.intranet_profile, name="intranet_profile"),
    path("planning/", views.intranet_planning, name="intranet_planning"),
    path(
        "global_planning/",
        views.intranet_global_planning,
        name="intranet_global_planning",
    ),
    path("instructors/", views.intranet_instructors, name="intranet_instructors"),
    path(
        "instructors/<int:instructor_id>/",
        views.intranet_single_instructor,
        name="intranet_single_instructor",
    ),
    path("students/", views.intranet_students, name="intranet_students"),
    path(
        "students/<int:student_id>/",
        views.intranet_single_student,
        name="intranet_single_student",
    ),
    path("posts/", include("posts.urls")),
]
