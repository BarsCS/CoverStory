from tokenize import String
from typing import Any

from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password

from .models import Profile

class UserRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=True, strip=False)
    password2 = forms.CharField(widget=forms.PasswordInput, required=True, strip=False)

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
        ]

    def clean_password2(self):
        cd = self.cleaned_data
        password = cd.get("password")

        if password is not None and password != cd['password2']:
            raise ValidationError('Passwords don\'t match')

        return cd['password2']

    def clean(self):
        cd = super().clean()
        password = cd.get("password")
        confirmation = cd.get("password2")

        if password is not None and confirmation is not None and password == confirmation:
            user = User(
                username=cd.get("username", ""),
                email=cd.get("email", ""),
            )
            try:
                validate_password(password, user=user)
            except ValidationError as error:
                self.add_error("password2", error)

        return cd

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email = email).exists():
            raise ValidationError("This email already exists")
        return email

        

class ProfileRegisterForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = [
            'name',
        ]
