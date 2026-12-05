from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django import forms

from .models import Blog, Comment, UserProfile


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)


class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = [ "title", "category", "featured_image", "short_description", "blog_body", "status", ]
        widgets = { "short_description": forms.Textarea(attrs={"rows": 3}), "blog_body": forms.Textarea(attrs={"rows": 10}),}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(
                attrs={ "rows": 3, "placeholder": "Write a comment...", "class": "form-control", }
            ),
        }


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["bio", "picture"]


class AccountForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        existing_email = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if existing_email.exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email