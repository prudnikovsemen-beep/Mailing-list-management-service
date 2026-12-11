# users/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordResetForm, SetPasswordForm
from .models import User

class StyleFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class UserRegisterForm(StyleFormMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ('email', 'phone', 'country')

class UserLoginForm(StyleFormMixin, AuthenticationForm):
    pass

class UserPasswordResetForm(StyleFormMixin, PasswordResetForm):
    pass

class UserSetPasswordForm(StyleFormMixin, SetPasswordForm):
    pass
