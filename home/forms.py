# voting/forms.py
from django import forms
from django.contrib.auth.forms import AuthenticationForm

class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Enter username from SMS',
        'class': 'w-full p-3 border rounded-lg'
    }))
         
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Enter password from SMS',
        'class': 'w-full p-3 border rounded-lg'
    }))