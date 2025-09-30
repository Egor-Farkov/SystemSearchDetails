from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.forms import ModelForm

from user.models import User


class CustomUserCreationForm(UserCreationForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update(
            {
                "class": "form-control form-control-user",
                "placeholder": "Адрес электронной почты",
            }
        )
        self.fields["password1"].widget.attrs.update(
            {"class": "form-control form-control-user", "placeholder": "Пароль"}
        )
        self.fields["password2"].widget.attrs.update(
            {
                "class": "form-control form-control-user",
                "placeholder": "Повторите пароль",
            }
        )

    class Meta(UserCreationForm):
        model = User
        fields = ("email",)  # Только необходимые поля


class UserLoginForms(AuthenticationForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {
                "class": "form-control form-control-user",
                "placeholder": "Введите адрес электронной почты",
            }
        )
        self.fields["password"].widget.attrs.update(
            {"class": "form-control form-control-user", "placeholder": "Пароль"}
        )

    class Meta:

        model = User
        fields = ("username", "password")


class UserEditForm(ModelForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)
        self.fields["first_name"].widget.attrs.update(
            {
                "class": "form-control form-control-user",
                "placeholder": "Введите своё имя",
            }
        )
        self.fields["last_name"].widget.attrs.update(
            {
                "class": "form-control form-control-user",
                "placeholder": "Введите свою фамилию",
            }
        )

    class Meta:

        model = User
        fields = ("first_name", "last_name")
