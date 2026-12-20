from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Book


def home(request):
    books = Book.objects.filter(is_approved=True, status="available")
    return render(request, "index.html", {"books": books})


def about(request):
    return render(request, "about.html")


@login_required(login_url="login")
def dashboard(request):
    books = Book.objects.filter(user=request.user)
    return render(request, "dashboard.html", {
        "books": books
    })


@login_required(login_url="login")
def add_book(request):
    if request.method == "POST":
        Book.objects.create(
            user=request.user,
            title=request.POST.get("title"),
            author=request.POST.get("author"),
            description=request.POST.get("description"),
            price=request.POST.get("price") or None,
            condition=request.POST.get("condition"),
            image=request.FILES.get("image"),
        )
        messages.success(request, "Book request added successfully!")
        return redirect("dashboard")

    return render(request, "add_book.html")


def login_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
            if user:
                login(request, user)
                return redirect("home")
        except User.DoesNotExist:
            pass

        messages.error(request, "Invalid email or password")

    return render(request, "login.html")


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")
