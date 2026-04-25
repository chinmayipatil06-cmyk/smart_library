from django import forms
from .models import Student, Book, IssueBook

class StudentSignupForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'email', 'password']


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author']


class IssueBookForm(forms.ModelForm):
    class Meta:
        model = IssueBook
        fields = ['student', 'book', 'due_date']