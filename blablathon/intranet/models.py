from django.db import models
from django.contrib.auth.models import User


# Create your models here.


# profile is one to one because one user has one profile
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10)
    country = models.CharField(max_length=100)
    birth_date = models.DateField()
    # profile_picture = models.ImageField(upload_to='profile_pictures/', default='profile_pictures/default.jpg')
    is_student = models.BooleanField(default=False)
    is_instructor = models.BooleanField(default=False)
    is_secretary = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username


# forfait is one to many because one forfait may be used by many students
class Forfait(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    number_of_hours = models.IntegerField()
    description = models.TextField()

    def __str__(self):
        return self.name


# je viens d'y penser mais on peut faire des table de liaison pour les rendez-vous
# et en faite les planning ne seront que des pages web plus une table de bdd
# donc on peut faire une table de liaison entre les rendez-vous et differentes personnes genre student:appointment, instructor:appointment, secretary:appointment
class Appointment(models.Model):
    name = models.CharField(max_length=100, default='Appointment'+str(id))
    start_date = models.DateTimeField(default=None, null=True)
    end_date = models.DateTimeField(default=None, null=True)
    location = models.CharField(max_length=255, default="À l'auto-école")
    is_forfait = models.BooleanField(default=False)
    is_accepted = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.name} - {self.start_date} - {self.end_date}'


class Student(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)
    forfait = models.ForeignKey(Forfait, on_delete=models.CASCADE, null=True, related_name='forfait_student', default=Forfait)
    hours_left = models.IntegerField(default=0, null=True)
    total_hours = models.IntegerField(default=0, null=True)
    waiting_forfait_after_demand = models.ForeignKey(Forfait, on_delete=models.CASCADE, null=True, related_name='waiting_forfait_student', default=None, blank=True)
    is_accepted = models.BooleanField(default=False)
    is_rejected = models.BooleanField(default=False)
    

    def __str__(self):
        return self.profile.user.username


class Instructor(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)


    def __str__(self):
        return self.profile.user.username


class Secretary(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)

    def __str__(self):
        return self.profile.user.username


class Admin(models.Model):
    profile = models.OneToOneField(Profile, on_delete=models.CASCADE)

    def __str__(self):
        return self.profile.user.username


class AppointmentStudent(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.student.profile.user.username} - {self.appointment.name}'

class AppointmentInstructor(models.Model):
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.instructor.profile.user.username} - {self.appointment.name}'


class AppointmentSecretary(models.Model):
    secretary = models.ForeignKey(Secretary, on_delete=models.CASCADE, default=None)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, default=None)

    def __str__(self):
        return f'{self.secretary.profile.user.username} - {self.appointment.name}'