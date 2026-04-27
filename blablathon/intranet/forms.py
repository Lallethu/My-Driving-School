from django import forms
from .models import Appointment


# pour la page de login on dois avoir deux grosse etape: si la requete est en post on dois verifier les informations et connecter l'utilisateur si elles sont correctes, sinon on dois afficher le formulaire de login.
# pour les deux etapes on dois utiliser la fonction authenticate de django.contrib.auth. et pour la deuxieme etape on dois utiliser la fonction login de django.contrib.auth.
# mais on dois aussi utiliser la class form de django pour le formulaire de login.
class LoginForm(forms.Form):
    username = forms.CharField(label="Nom d'utilisateur")
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)


class RegisterForm(forms.Form):
    username = forms.CharField(label="Nom d'utilisateur")
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    password_confirmation = forms.CharField(
        label="Confirmation du mot de passe", widget=forms.PasswordInput
    )
    phone = forms.CharField(label="Téléphone")
    address = forms.CharField(label="Adresse")
    city = forms.CharField(label="Ville")
    postal_code = forms.CharField(label="Code postal")
    country = forms.CharField(label="Pays")
    birth_date = forms.DateField(
        label="Date de naissance", widget=forms.DateInput(attrs={"type": "date"})
    )
    is_student = forms.BooleanField(
        label="Étudiant", required=False, widget=forms.HiddenInput(), initial=True
    )
    is_instructor = forms.BooleanField(
        label="Instructeur", required=False, widget=forms.HiddenInput()
    )
    is_secretary = forms.BooleanField(
        label="Secrétaire", required=False, widget=forms.HiddenInput()
    )
    is_admin = forms.BooleanField(
        label="Administrateur", required=False, widget=forms.HiddenInput()
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirmation = cleaned_data.get("password_confirmation")
        if password != password_confirmation:
            raise forms.ValidationError("Les mots de passe ne correspondent pas")
        return cleaned_data


class AppointmentForm(forms.ModelForm):
    name = forms.CharField(label="Titre de l'entretien", initial="Leçon de conduite")
    location = forms.CharField(label="Lieu", empty_value="Auto-école")
    start_date = forms.DateTimeField(
        label="Date de début : relatif a la demande de forfait",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
    )
    end_date = forms.DateTimeField(
        label="Date de fin : relatif a la demande de forfait",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}),
    )

    class Meta:
        model = Appointment
        fields = ["name", "location",  "start_date", "end_date"]
