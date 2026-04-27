from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .forms import LoginForm, RegisterForm, AppointmentForm
from .models import (
    Profile,
    Student,
    Appointment,
    AppointmentInstructor,
    AppointmentSecretary,
    AppointmentStudent,
    Instructor,
    Secretary,
    Forfait,
)
from posts.models import Post
from datetime import datetime


# Intranet home page view
def intranet_home(request):
    context = {"posts": Post.objects.all().order_by("-created_at")[:3]}
    return render(request, "intranet/intranet_home.html", context)


# Login view
def intranet_login(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.POST.get("next", "intranet:intranet_home")
                return redirect(next_url)
            else:
                context = {
                    "form": form,
                    "error": "Mot de passe ou nom d'utilisateur incorrect",
                }
                return render(request, "intranet/intranet_login.html", context)
        else:
            context = {"form": form, "error": "Formulaire invalide"}
            return render(request, "intranet/intranet_login.html", context)
    else:
        form = LoginForm()
    return render(request, "intranet/intranet_login.html", {"form": form})


# Logout view
def intranet_logout(request):
    logout(request)
    return redirect("intranet:intranet_home")


# Registration view
def intranet_register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )
            profile = Profile.objects.create(
                user=user,
                phone=form.cleaned_data["phone"],
                address=form.cleaned_data["address"],
                city=form.cleaned_data["city"],
                postal_code=form.cleaned_data["postal_code"],
                country=form.cleaned_data["country"],
                birth_date=form.cleaned_data["birth_date"],
                is_student=form.cleaned_data["is_student"],
                is_instructor=form.cleaned_data["is_instructor"],
                is_secretary=form.cleaned_data["is_secretary"],
                is_admin=form.cleaned_data["is_admin"],
            )
            if form.cleaned_data["is_student"]:
                Student.objects.create(profile=profile)
            return redirect("intranet:intranet_login")
    else:
        form = RegisterForm()
    return render(request, "intranet/intranet_register.html", {"form": form})


# Decorator to ensure user is a secretary or admin
def need_to_be_secretary(view):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("intranet:intranet_login")
        if request.user.profile.is_secretary or request.user.profile.is_admin:
            return view(request, *args, **kwargs)
        return redirect("intranet:intranet_home")

    return wrapper


# Decorator to ensure user is an instructor or secretary
def need_to_be_instructor_or_secretary(view):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("intranet:intranet_login")
        if request.user.profile.is_secretary or request.user.profile.is_instructor:
            return view(request, *args, **kwargs)
        return redirect("intranet:intranet_home")

    return wrapper


# View for listing all students using the previous decorator
@need_to_be_instructor_or_secretary
def intranet_students(request):
    students = Student.objects.all()
    return render(request, "intranet/intranet_students.html", {"students": students})


# View for a single student using the previous decorator
@need_to_be_instructor_or_secretary
def intranet_single_student(request, student_id):
    try:
        student = Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        return redirect("intranet:intranet_home")

    if request.method == "POST" and "status" in request.POST:
        status = request.POST.get("status")
        if status == "accept":
            student.is_accepted = True
            student.is_rejected = False
        elif status == "reject":
            student.is_accepted = False
            student.is_rejected = True
        student.save()
        return redirect("intranet:intranet_students")

    appointments = get_all_appointments_for_student(student)

    return render(
        request,
        "intranet/intranet_single_student.html",
        {"student": student, "appointments": appointments},
    )


# View for user profile (student only)
def intranet_profile(request):
    if request.user.is_authenticated and not request.user.profile.is_student:
        return redirect("intranet:intranet_home")
    student = Student.objects.get(profile=request.user.profile)
    total_hours = student.total_hours
    number_of_hours = student.hours_left
    progress_percent = 0

    if total_hours > 0:
        progress_percent = (number_of_hours / total_hours) * 100

    progress_percent = 100 - progress_percent

    context = {
        "student": student,
        "total_hours": total_hours,
        "number_of_hours": number_of_hours,
        "progress_percent": int(progress_percent),
    }
    return render(request, "intranet/intranet_profile.html", context)


# get all appointments for a student (helper function)
def get_all_appointments_for_student(student):
    appointments = []
    student_appointments = AppointmentStudent.objects.filter(student=student)
    for student_appoint in student_appointments:
        appointment = Appointment.objects.get(
            id=student_appoint.appointment_id)
        instructor_appointments = AppointmentInstructor.objects.filter(
            appointment=appointment
        )
        secretary_appointments = AppointmentSecretary.objects.filter(
            appointment=appointment
        )
        if instructor_appointments:
            appointment.instructor = Instructor.objects.get(
                id=instructor_appointments[0].instructor_id
            )
        if secretary_appointments:
            appointment.secretary = Secretary.objects.get(
                id=secretary_appointments[0].secretary_id
            )
        appointments.append(appointment)
    return appointments


# get all appointments for an instructor (helper function)
def get_all_appointments_for_instructor(instructor):
    appointments = []
    instructor_appointments = AppointmentInstructor.objects.filter(
        instructor=instructor
    )
    for instructor_appoint in instructor_appointments:
        appointment = Appointment.objects.get(
            id=instructor_appoint.appointment_id)
        student_appointments = AppointmentStudent.objects.filter(
            appointment=appointment
        )
        if student_appointments:
            appointment.student = Student.objects.get(
                id=student_appointments[0].student_id
            )
        appointments.append(appointment)
    return appointments


# get all appointments for a secretary (helper function)
def get_all_appointments_for_secretary(secretary):
    appointments = []
    secretary_appointments = AppointmentSecretary.objects.filter(
        secretary=secretary)
    for secretary_appoint in secretary_appointments:
        appointment = Appointment.objects.get(
            id=secretary_appoint.appointment_id)
        student_appointments = AppointmentStudent.objects.filter(
            appointment=appointment
        )
        if student_appointments:
            appointment.student = Student.objects.get(
                id=student_appointments[0].student_id
            )
        appointments.append(appointment)
    return appointments


# create a table for the personal planning of a user
def create_personal_planning_table(user):
    profile = user.profile
    table = ""
    if profile.is_student:
        student = Student.objects.get(profile=profile)
        appointments = get_all_appointments_for_student(student)
        table = "<table class='table-draggable'><tr><th>Intitulé</th><th>Instructeur</th><th>Secrétaire</th><th>Date</th><th>De</th><th>À</th></tr>"
        for appointment in appointments:
            if appointment.is_accepted or appointment.is_rejected:
                continue

            table += "<tr>"
            table += f"<td>{appointment.name}</td>"
            if hasattr(appointment, "instructor"):
                table += f"<td>{appointment.instructor.profile.user.username}</td>"
            else:
                table += "<td></td>"
            if hasattr(appointment, "secretary"):
                table += f"<td>{appointment.secretary.profile.user.username}</td>"
            else:
                table += "<td></td>"
            table += f"<td>{appointment.start_date.strftime('%Y-%m-%d')}</td>"
            table += f"<td>{appointment.start_date.strftime('%H:%M')}</td>"
            table += f"<td>{appointment.end_date.strftime('%H:%M')}</td>"
            table += "</tr>"
        table += "</table>"
    elif profile.is_instructor:
        instructor = Instructor.objects.get(profile=profile)
        appointments = get_all_appointments_for_instructor(instructor)
        table = "<table><tr><th>Demande</th><th>Élève</th><th>Date</th><th>De</th><th>À</th></tr>"
        for appointment in appointments:
            if appointment.is_accepted or appointment.is_rejected:
                continue
            table += "<tr>"
            table += f"<td>{appointment.name}</td>"
            if hasattr(appointment, "student"):
                table += f"<td>{appointment.student.profile.user.username}</td>"
            else:
                table += "<td></td>"
            table += f"<td>{appointment.start_date.strftime('%Y-%m-%d')}</td>"
            table += f"<td>{appointment.start_date.strftime('%H:%M')}</td>"
            table += f"<td>{appointment.end_date.strftime('%H:%M')}</td>"
            table += "</tr>"
        table += "</table>"
    elif profile.is_secretary:
        secretary = Secretary.objects.get(profile=profile)
        appointments = get_all_appointments_for_secretary(secretary)
        table = "<table><tr><th>Demande</th><th>Élève</th><th>Date</th><th>De</th><th>À</th></tr>"
        for appointment in appointments:
            if appointment.is_accepted or appointment.is_rejected:
                continue
            table += "<tr>"
            table += f"<td>{appointment.name}</td>"
            if hasattr(appointment, "student"):
                table += f"<td>{appointment.student.profile.user.username}</td>"
            else:
                table += "<td></td>"
            table += f"<td>{appointment.start_date.strftime('%Y-%m-%d')}</td>"
            table += f"<td>{appointment.start_date.strftime('%H:%M')}</td>"
            table += f"<td>{appointment.end_date.strftime('%H:%M')}</td>"
            table += "</tr>"
        table += "</table>"
    return table


# View for personal planning
def intranet_planning(request):
    context = {"table": create_personal_planning_table(request.user)}
    return render(request, "intranet/intranet_planning.html", context)


# View for listing all instructors (for secretary only)
@need_to_be_secretary
def intranet_instructors(request):
    instructors = Instructor.objects.all()
    return render(
        request, "intranet/intranet_instructors.html", {
            "instructors": instructors}
    )


# View for a single instructor (for secretary only)
@need_to_be_secretary
def intranet_single_instructor(request, instructor_id):
    try:
        instructor = Instructor.objects.get(id=instructor_id)
    except Instructor.DoesNotExist:
        return redirect("intranet:intranet_home")

    appointments = get_all_appointments_for_instructor(instructor)

    return render(
        request,
        "intranet/intranet_single_instructor.html",
        {"instructor": instructor, "appointments": appointments},
    )


# a decorator to check if a student has enough hours to make an appointment
def has_student_enough_hours(student):
    student = Student.objects.get(profile=student.profile)
    if student.hours_left > 0:
        return True
    return False


# utils function to convert a date to a timestamp
def date_to_timestamp(date):
    return datetime.strptime(date, "%Y-%m-%dT%H:%M")


# calculate the hours left for a student and the appointment duration and return if the student has enough hours left to make/take an appointment
def does_student_is_in_time_limit(student, appointment):
    student = Student.objects.get(profile=student.profile)
    start_date_as_unix_timestamp = date_to_timestamp(
        appointment["start_date"]
    ).timestamp()
    end_date_as_unix_timestamp = date_to_timestamp(
        appointment["end_date"]).timestamp()
    appointment_duration = (
        end_date_as_unix_timestamp - start_date_as_unix_timestamp
    ) / 3600
    if student.hours_left - appointment_duration >= 0:
        return True
    return False


# view for the student to make an appointment to an instructor (must have enough hours)
def intranet_lesson_appointment(request):
    if not request.user.profile.is_student:
        return redirect("intranet:intranet_home")
    student = Student.objects.get(profile=request.user.profile)
    if not student.is_accepted:
        return redirect("intranet:intranet_home")

    instructors = Instructor.objects.all()
    select_instructor_html = "<select name='instructor_id'>"
    for instructor in instructors:
        select_instructor_html += f"<option value='{instructor.id}'>{instructor.profile.user.username}</option>"
    select_instructor_html += "</select>"

    if request.method == "POST":
        if not has_student_enough_hours(student):
            errors = [
                "Vous n'avez pas assez d'heures pour prendre ce rendez-vous"]
            context = {"student": student,
                       "form": AppointmentForm(), "errors": errors}
            return render(request, "intranet/intranet_lesson_appointment.html", context)
        pre_appointment = {
            "name": request.POST.get("name"),
            "start_date": request.POST.get("start_date"),
            "end_date": request.POST.get("end_date"),
            "location": request.POST.get("location"),
        }

        if does_student_is_in_time_limit(student, pre_appointment):
            appointment = Appointment.objects.create(
                name=pre_appointment["name"],
                start_date=pre_appointment["start_date"],
                end_date=pre_appointment["end_date"],
                location=pre_appointment["location"],
            )
            AppointmentStudent.objects.create(
                appointment=appointment, student=student)
            AppointmentInstructor.objects.create(
                appointment=appointment,
                instructor=Instructor.objects.get(
                    id=request.POST.get("instructor_id")),
            )
            return redirect("intranet:intranet_home")
        else:
            errors = [
                "Vous n'avez pas assez d'heures pour prendre ce rendez-vous"]
            context = {"student": student, "form": AppointmentForm(
            ), "errors": errors, "select_instructor_html": select_instructor_html}
            return render(request, "intranet/intranet_lesson_appointment.html", context)

    form = AppointmentForm()
    context = {
        "select_instructor_html": select_instructor_html,
        "student": student,
        "form": form,
    }
    return render(request, "intranet/intranet_lesson_appointment.html", context)


# view for the student to make an appointment to a secretary (must have no hours left to make a forfait appointment)
def intranet_forfait_appointment(request):
    if not request.user.profile.is_student:
        return redirect("intranet:intranet_home")

    student = Student.objects.get(profile=request.user.profile)
    if not student.is_accepted:
        return redirect("intranet:intranet_home")
    if request.method == "POST" and not has_student_enough_hours(student):
        pre_appointment = {
            "name": request.POST.get("name"),
            "start_date": request.POST.get("start_date"),
            "end_date": request.POST.get("end_date"),
            "location": request.POST.get("location"),
            "forfait": request.POST.get("forfait_id"),
            "type_of_appointment": True,
        }
        appointment = Appointment.objects.create(
            name=pre_appointment["name"],
            start_date=pre_appointment["start_date"],
            end_date=pre_appointment["end_date"],
            location=pre_appointment["location"],
            is_forfait=pre_appointment["type_of_appointment"],
        )
        AppointmentStudent.objects.create(
            appointment=appointment, student=student)
        AppointmentSecretary.objects.create(
            appointment=appointment,
            secretary=Secretary.objects.get(
                id=request.POST.get("secretary_id")),
        )
        student.waiting_forfait_after_demand = Forfait.objects.get(
            id=pre_appointment["forfait"]
        )
        student.save()
        return redirect("intranet:intranet_home")
    secretaries = Secretary.objects.all()
    forfaits = Forfait.objects.all()
    select_secretary_html = "<select name='secretary_id'>"
    for secretary in secretaries:
        select_secretary_html += (
            f"<option value='{secretary.id}'>{secretary.profile.user.username}</option>"
        )
    select_secretary_html += "</select>"
    select_forfait_html = "<select name='forfait_id'>"
    for forfait in forfaits:
        select_forfait_html += f"<option value='{forfait.id}'>{forfait.name}</option>"
    select_forfait_html += "</select>"
    form = AppointmentForm()
    context = {
        "select_secretary_html": select_secretary_html,
        "select_forfait_html": select_forfait_html,
        "student": student,
        "form": form,
    }
    return render(request, "intranet/intranet_forfait_appointment.html", context)


# View for secretary to accept or reject a forfait appointment with a student
@need_to_be_secretary
def intranet_accords_forfait(request):
    secretary = Secretary.objects.get(profile=request.user.profile)
    list_of_appointments = AppointmentSecretary.objects.filter(
        secretary=secretary)
    table_appointments_html = "<table><tr><th>Élève</th><th>Intitulé</th><th>Date</th><th>De</th><th>À</th><th>Actions</th></tr>"
    if request.method == "POST":
        appointment_id = request.POST.get("appointment_id")
        appointment = Appointment.objects.get(id=appointment_id)
        if "is_accepted" in request.POST:
            appointment.is_accepted = True
            appointment.save()
            student = Student.objects.get(
                id=AppointmentStudent.objects.get(
                    appointment=appointment).student_id
            )
            student.hours_left -= student.waiting_forfait_after_demand.number_of_hours
            student.forfait = student.waiting_forfait_after_demand
            student.waiting_forfait_after_demand = None
            student.save()
        elif "is_rejected" in request.POST:
            appointment.is_rejected = True
            appointment.save()
        return redirect("intranet:intranet_accords_forfait")

    for appointment in list_of_appointments:
        if appointment.appointment.is_accepted or appointment.appointment.is_rejected:
            continue
        student = Student.objects.get(
            id=AppointmentStudent.objects.get(
                appointment=appointment.appointment
            ).student_id
        )
        table_appointments_html += f"<tr><td>{student.profile.user.username}</td><td>{appointment.appointment.name}</td><td>{appointment.appointment.start_date.strftime('%Y-%m-%d')}</td><td>{appointment.appointment.start_date.strftime('%H:%M')}</td><td>{appointment.appointment.end_date.strftime('%H:%M')}</td><td><input type='hidden' name='appointment_id' value='{appointment.appointment.id}'><input type='submit' name='is_accepted' value='Accepter'><input type='submit' class='alert' name='is_rejected' value='Rejeter'></td></tr>"
    table_appointments_html += "</table>"
    return render(
        request,
        "intranet/intranet_accords_forfait.html",
        {
            "appointments": list_of_appointments,
            "table_appointments_html": table_appointments_html,
        },
    )


# View for instructor to accept or reject a lesson appointment with a student
@need_to_be_instructor_or_secretary
def intranet_accords_lesson(request):
    list_of_appointments = AppointmentInstructor.objects.filter(
        instructor__profile=request.user.profile,
        appointment__is_accepted=False,
        appointment__is_rejected=False,
    )
    table_appointments_html = "<table><tr><th>Élève</th><th>Intitulé</th><th>Date</th><th>De</th><th>À</th><th>Actions</th></tr>"
    if request.method == "POST":
        appointment_id = request.POST.get("appointment_id")
        appointment = Appointment.objects.get(id=appointment_id)
        if "is_accepted" in request.POST:
            appointment.is_accepted = True
            appointment.save()
            student = Student.objects.get(
                id=AppointmentStudent.objects.get(
                    appointment=appointment).student_id
            )
            start_date_as_unix_timestamp = date_to_timestamp(
                appointment.start_date.strftime("%Y-%m-%dT%H:%M")
            ).timestamp()
            end_date_as_unix_timestamp = date_to_timestamp(
                appointment.end_date.strftime("%Y-%m-%dT%H:%M")
            ).timestamp()
            appointment_duration = (
                end_date_as_unix_timestamp - start_date_as_unix_timestamp
            ) / 3600
            student.hours_left -= appointment_duration
            student.total_hours += appointment_duration
            student.save()
        elif "is_rejected" in request.POST:
            appointment.is_rejected = True
            appointment.save()
        return redirect("intranet:intranet_accords_lesson")

    for appointment in list_of_appointments:
        if appointment.appointment.is_accepted or appointment.appointment.is_rejected:
            continue
        student = Student.objects.get(
            id=AppointmentStudent.objects.get(
                appointment=appointment.appointment
            ).student_id
        )
        table_appointments_html += f"<tr><td>{student.profile.user.username}</td><td>{appointment.appointment.name}</td><td>{appointment.appointment.start_date.strftime('%Y-%m-%d')}</td><td>{appointment.appointment.start_date.strftime('%H:%M')}</td><td>{appointment.appointment.end_date.strftime('%H:%M')}</td><td><input type='hidden' name='appointment_id' value='{appointment.appointment.id}'><input type='submit' name='is_accepted' value='Accepter'><input type='submit' name='is_rejected' value='Rejeter'></td></tr>"
    table_appointments_html += "</table>"
    return render(
        request,
        "intranet/intranet_accords_lesson.html",
        {
            "appointments": list_of_appointments,
            "table_appointments_html": table_appointments_html,
        },
    )


# View of the global planning for the secretary
@need_to_be_secretary
def intranet_global_planning(request):
    appointments = Appointment.objects.all()
    table_appointments_html = "<table><tr><th>Élève</th><th>Instructeur</th><th>Secrétaire</th><th>Intitulé</th><th>Date</th><th>De</th><th>À</th></tr>"
    for appointment in appointments:
        if appointment.is_accepted or appointment.is_rejected:
            continue
        student = None
        instructor = None
        secretary = None
        student_appointments = AppointmentStudent.objects.filter(
            appointment=appointment
        )
        if student_appointments:
            student = Student.objects.get(
                id=student_appointments[0].student_id)
        instructor_appointments = AppointmentInstructor.objects.filter(
            appointment=appointment
        )
        if instructor_appointments:
            instructor = Instructor.objects.get(
                id=instructor_appointments[0].instructor_id
            )
        secretary_appointments = AppointmentSecretary.objects.filter(
            appointment=appointment
        )
        if secretary_appointments:
            secretary = Secretary.objects.get(
                id=secretary_appointments[0].secretary_id)
        table_appointments_html += "<tr>"
        if student:
            table_appointments_html += f"<td>{student.profile.user.username}</td>"
        else:
            table_appointments_html += "<td></td>"
        if instructor:
            table_appointments_html += f"<td>{instructor.profile.user.username}</td>"
        else:
            table_appointments_html += "<td></td>"
        if secretary:
            table_appointments_html += f"<td>{secretary.profile.user.username}</td>"
        else:
            table_appointments_html += "<td></td>"
        table_appointments_html += f"<td>{appointment.name}</td>"
        table_appointments_html += (
            f"<td>{appointment.start_date.strftime('%Y-%m-%d')}</td>"
        )
        table_appointments_html += (
            f"<td>{appointment.start_date.strftime('%H:%M')}</td>"
        )
        table_appointments_html += f"<td>{appointment.end_date.strftime('%H:%M')}</td>"
        table_appointments_html += "</tr>"
    table_appointments_html += "</table>"
    return render(
        request,
        "intranet/intranet_global_planning.html",
        {"table_appointments_html": table_appointments_html},
    )
