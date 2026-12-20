from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Book, BookRequest, SUBJECT_CHOICES


# ================= HOME =================
def home(request):
    search = request.GET.get('search', '').strip()
    subject = request.GET.get('subject', 'all')
    condition = request.GET.get('condition', 'all')

    books = Book.objects.filter(is_available=True).select_related('seller')

    if search:
        books = books.filter(
            Q(title__icontains=search) |
            Q(author__icontains=search) |
            Q(description__icontains=search)
        )
    if subject != 'all':
        books = books.filter(subject=subject)
    if condition != 'all':
        books = books.filter(condition=condition)

    stats = {
        'total_books': Book.objects.filter(is_available=True).count(),
        'total_users': User.objects.count(),
        'total_requests': BookRequest.objects.filter(is_fulfilled=False).count(),
    }

    return render(request, 'index.html', {
        'books': books,
        'search': search,
        'subject': subject,
        'condition': condition,
        'subjects': SUBJECT_CHOICES,
        'stats': stats,
    })


# ================= ABOUT =================
def about(request):
    return render(request, 'about.html')


# ================= SELL A BOOK =================
@login_required(login_url='login')
def sell_book(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        author = request.POST.get('author', '').strip()
        subject = request.POST.get('subject', 'other')
        description = request.POST.get('description', '').strip()
        price = request.POST.get('price', '0')
        condition = request.POST.get('condition', 'good')
        contact = request.POST.get('contact', '').strip()
        image = request.FILES.get('image')

        if not title or not author or not price:
            messages.error(request, 'Title, author, and price are required.')
            return redirect('sell')

        try:
            price = float(price)
            if price < 0:
                raise ValueError
        except ValueError:
            messages.error(request, 'Enter a valid price.')
            return redirect('sell')

        Book.objects.create(
            seller=request.user,
            title=title,
            author=author,
            subject=subject,
            description=description,
            price=price,
            condition=condition,
            contact=contact,
            image=image,
        )
        messages.success(request, 'Your book has been listed successfully!')
        return redirect('home')

    return render(request, 'sell.html', {'subjects': SUBJECT_CHOICES})


# ================= REQUEST BOOK =================
@login_required(login_url='login')
def request_book(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        author = request.POST.get('author', '').strip()
        subject = request.POST.get('subject', 'other')
        description = request.POST.get('description', '').strip()
        contact = request.POST.get('contact', '').strip()
        max_price = request.POST.get('max_price', '').strip()
        image = request.FILES.get('image')

        if not title:
            messages.error(request, 'Book title is required.')
            return redirect('request')

        max_price_val = None
        if max_price:
            try:
                max_price_val = float(max_price)
            except ValueError:
                pass

        BookRequest.objects.create(
            user=request.user,
            title=title,
            author=author,
            subject=subject,
            description=description,
            contact=contact,
            max_price=max_price_val,
            image=image,
        )
        messages.success(request, 'Your book request has been posted!')
        return redirect('request')

    book_requests = BookRequest.objects.filter(is_fulfilled=False).select_related('user')
    return render(request, 'request.html', {
        'book_requests': book_requests,
        'subjects': SUBJECT_CHOICES,
    })


# ================= MY LISTINGS =================
@login_required(login_url='login')
def my_listings(request):
    books = Book.objects.filter(seller=request.user)
    requests = BookRequest.objects.filter(user=request.user)
    return render(request, 'my_listings.html', {
        'books': books,
        'requests': requests,
    })


# ================= MARK BOOK SOLD =================
@login_required(login_url='login')
def mark_sold(request, book_id):
    book = get_object_or_404(Book, id=book_id, seller=request.user)
    book.is_available = False
    book.save()
    messages.success(request, f'"{book.title}" marked as sold.')
    return redirect('my_listings')


# ================= DELETE BOOK =================
@login_required(login_url='login')
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, seller=request.user)
    book.delete()
    messages.success(request, 'Listing deleted.')
    return redirect('my_listings')


# ================= LOGIN & SIGNUP =================
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'signup':
            name = request.POST.get('name', '').strip()
            email = request.POST.get('email', '').strip()
            password = request.POST.get('password', '')
            confirm = request.POST.get('confirm_password', '')

            if not name or not email or not password:
                messages.error(request, 'All fields are required.')
                return redirect('login')

            if password != confirm:
                messages.error(request, 'Passwords do not match.')
                return redirect('login')

            if len(password) < 6:
                messages.error(request, 'Password must be at least 6 characters.')
                return redirect('login')

            if User.objects.filter(email=email).exists():
                messages.error(request, 'An account with this email already exists.')
                return redirect('login')

            base_username = email.split('@')[0]
            username = base_username
            count = 1
            while User.objects.filter(username=username).exists():
                username = f'{base_username}{count}'
                count += 1

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=name.split()[0] if name else '',
                last_name=' '.join(name.split()[1:]) if len(name.split()) > 1 else '',
            )
            login(request, user)
            messages.success(request, f'Welcome to BookBazr, {user.first_name or user.username}!')
            return redirect('home')

        elif form_type == 'signin':
            email = request.POST.get('email', '').strip()
            password = request.POST.get('password', '')

            try:
                user_obj = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, 'Invalid email or password.')
                return redirect('login')

            user = authenticate(request, username=user_obj.username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid email or password.')
                return redirect('login')

    return render(request, 'login.html')


# ================= LOGOUT =================
@login_required
def logout_view(request):
    name = request.user.first_name or request.user.username
    logout(request)
    messages.info(request, f'You\'ve been logged out. See you, {name}!')
    return redirect('login')
