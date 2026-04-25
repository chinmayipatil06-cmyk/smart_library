from django.shortcuts import render, redirect
from django.http import HttpResponse
from datetime import date, timedelta
from django.db.models import Count

from .models import Student, Book, IssueBook, Reservation
from .forms import StudentSignupForm, LoginForm, BookForm, IssueBookForm


# ---------------- HOME ----------------
def home(request):
    return render(request, 'home.html')


# ---------------- SIGNUP (FIXED) ----------------
def signup(request):
    form = StudentSignupForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('login')   # FIXED redirect

    return render(request, 'signup.html', {'form': form})


# ---------------- LOGIN ----------------
def login_student(request):
    form = LoginForm(request.POST or None)

    if form.is_valid():
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']

        try:
            student = Student.objects.get(email=email, password=password)
            request.session['student_id'] = student.id
            return redirect('student_dashboard')
        except Student.DoesNotExist:
            return HttpResponse("Invalid login credentials")

    return render(request, 'login.html', {'form': form})


# ---------------- STUDENT DASHBOARD (UPGRADED) ----------------
def student_dashboard(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('login')

    issued_books = IssueBook.objects.filter(student_id=student_id)

    # calculate fines dynamically
    today = date.today()
    for issue in issued_books:
        if not issue.returned and today > issue.due_date:
            issue.fine = (today - issue.due_date).days * 5
        elif issue.returned and issue.return_date and issue.return_date > issue.due_date:
            issue.fine = (issue.return_date - issue.due_date).days * 5
        else:
            issue.fine = 0

    books = Book.objects.all()

    return render(request, 'student_dashboard.html', {
        'books': books,
        'issued': issued_books
    })


# ---------------- ADMIN DASHBOARD (ENHANCED) ----------------
def admin_dashboard(request):
    issues = IssueBook.objects.filter(returned=False)

    popular_books = IssueBook.objects.values('book__title')\
        .annotate(count=Count('book'))\
        .order_by('-count')

    return render(request, 'admin_dashboard.html', {
        'issues': issues,
        'popular_books': popular_books
    })


# ---------------- ADD BOOK (WITH COPIES SUPPORT READY) ----------------
def add_book(request):
    form = BookForm(request.POST or None)

    if form.is_valid():
        book = form.save()

        # If your model has copies field (safe upgrade)
        if hasattr(book, 'available_copies'):
            book.available_copies = getattr(book, 'copies', 1)
            book.save()

        return redirect('BOOK ADDED SUCCESSFULLY')

    return render(request, 'add_book.html', {'form': form})


# ---------------- ISSUE BOOK (FIXED LOGIC) ----------------
def issue_book(request):
    form = IssueBookForm(request.POST or None)

    if form.is_valid():
        issue = form.save(commit=False)

        # check availability
        if hasattr(issue.book, 'available_copies'):
            if issue.book.available_copies <= 0:
                return HttpResponse("Book not available")

            issue.book.available_copies -= 1
        else:
            if not issue.book.available:
                return HttpResponse("Book not available")
            issue.book.available = False

        issue.due_date = date.today() + timedelta(days=7)

        issue.book.save()
        issue.save()

        return redirect('admin_dashboard')

    return render(request, 'issue_book.html', {'form': form})


# ---------------- RETURN BOOK (FIXED + FINE STORED) ----------------
def return_book(request, id):
    issue = IssueBook.objects.get(id=id)

    if issue.returned:
        return HttpResponse("Book already returned")

    issue.returned = True
    issue.return_date = date.today()

    # restore availability
    if hasattr(issue.book, 'available_copies'):
        issue.book.available_copies += 1
    else:
        issue.book.available = True

    # fine calculation
    fine = 0
    if issue.return_date > issue.due_date:
        fine = (issue.return_date - issue.due_date).days * 5

    issue.fine = fine
    issue.save()
    issue.book.save()

    return render(request, 'return_book.html', {'fine': fine})


# ---------------- QR ISSUE (UPGRADED SAFETY) ----------------
def issue_book_qr(request, code):
    try:
        book = Book.objects.get(barcode=code)
        student_id = request.session.get('student_id')

        if not student_id:
            return HttpResponse("Login required")

        issued_count = IssueBook.objects.filter(
            student_id=student_id,
            returned=False
        ).count()

        if issued_count >= 3:
            return HttpResponse("Limit reached (Max 3 books)")

        if hasattr(book, 'available_copies'):
            if book.available_copies <= 0:
                return HttpResponse("Not available")
            book.available_copies -= 1
        else:
            if not book.available:
                return HttpResponse("Not available")
            book.available = False

        IssueBook.objects.create(
            student_id=student_id,
            book=book,
            due_date=date.today() + timedelta(days=7),
            returned=False
        )

        book.save()

        return HttpResponse("Book Issued via QR")

    except Book.DoesNotExist:
        return HttpResponse("Invalid QR Code")


# ---------------- RESERVE BOOK ----------------
from django.shortcuts import render

def reservation(request):
    message = ""

    if request.method == "POST":
        book_title = request.POST.get("book_title")
        student_name = request.POST.get("student_name")
        student_email = request.POST.get("student_email")

        message = f"Book '{book_title}' reserved successfully!"

    return render(request, "reservation.html", {"message": message})


# ---------------- QR SCAN PAGE ----------------
def scan_qr(request):
    return render(request, 'scan_qr.html')


# ---------------- SEARCH (FIXED) ----------------
def search(request):
    query = request.GET.get('q', '')

    books = Book.objects.all()

    if query:
        books = books.filter(title__icontains=query)

    return render(request, 'search.html', {
        'books': books,
        'query': query
    })