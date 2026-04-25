from django.db import models
from django.contrib.auth.models import User


# ---------------- STUDENT ----------------
class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# ---------------- BOOK ----------------
class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    available = models.BooleanField(default=True)

    # For QR / Barcode
    barcode = models.CharField(max_length=100, unique=True, null=True, blank=True)

    # For E-Books
    pdf = models.FileField(upload_to='ebooks/', null=True, blank=True)

    def __str__(self):
        return self.title


# ---------------- ISSUE BOOK ----------------
class IssueBook(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)

    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()

    returned = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student} - {self.book}"


# ---------------- USER PROFILE (OPTIONAL ADVANCED) ----------------
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    role = models.CharField(max_length=10)  # student/faculty
    borrow_limit = models.IntegerField(default=3)

    def __str__(self):
        return self.user.username


# ---------------- RESERVATION ----------------
class Reservation(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)

    priority = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.student} reserved {self.book}"


# ---------------- FINE ----------------
class Fine(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    issue = models.ForeignKey(IssueBook, on_delete=models.CASCADE)

    amount = models.FloatField()
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student} - ₹{self.amount}"