from django.contrib import admin
from .models import Profile, Forfait, Appointment, Student, Instructor, Secretary, Admin, AppointmentStudent, AppointmentInstructor, AppointmentSecretary


# Register your models here.
admin.site.register(Profile)
admin.site.register(Forfait)
admin.site.register(Appointment)
admin.site.register(Student)
admin.site.register(Instructor)
admin.site.register(Secretary)
admin.site.register(Admin)
admin.site.register(AppointmentStudent)
admin.site.register(AppointmentInstructor)
admin.site.register(AppointmentSecretary)

