import re

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.core.validators import validate_email
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import BookForm, BookRequestForm
from .models import Book, BookRequest, CONDITION_CHOICES, SUBJECT_CHOICES

BOOKS_PER_PAGE = 12
REQUESTS_PER_PAGE = 12
SUBJECT_ICONS = {
    'engineering': '⚙️', 'science': '🔬', 'mathematics': '📐', 'computer_science': '💻',
    'arts': '🎨', 'business': '💼', 'history': '📜', 'other': '📚',
}
SORTS = {
    'newest': ('Newest first', '-created_at'),
    'price_low': ('Price: low to high', 'price'),
    'price_high': ('Price: high to low', '-price'),
}
VALID_SUBJECTS = {v for v, _ in SUBJECT_CHOICES}
VALID_CONDITIONS = {v for v, _ in CONDITION_CHOICES}


def _safe_next(request, default='home'):
    target = request.POST.get('next') or request.GET.get('next') or ''
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return target
    return reverse(default)


def _page_query(request):
    params = request.GET.copy()
    params.pop('page', None)
    return params.urlencode()


# ================= HOME =================
def home(request):
    search = request.GET.get('search', '').strip()[:100]
    subject = request.GET.get('subject', 'all')
    condition = request.GET.get('condition', 'all')
    sort = request.GET.get('sort', 'newest')
    if subject not in VALID_SUBJECTS:
        subject = 'all'
    if condition not in VALID_CONDITIONS:
        condition = 'all'
    if sort not in SORTS:
        sort = 'newest'

    books = Book.objects.filter(is_available=True).select_related('seller')
    if search:
        books = books.filter(
            Q(title__icontains=search) | Q(author__icontains=search) | Q(description__icontains=search)
        )
    if subject != 'all':
        books = books.filter(subject=subject)
    if condition != 'all':
        books = books.filter(condition=condition)
    books = books.order_by(SORTS[sort][1], '-id')

    page = Paginator(books, BOOKS_PER_PAGE).get_page(request.GET.get('page'))

    stats = {
        'total_books': Book.objects.filter(is_available=True).count(),
        'total_users': User.objects.filter(is_active=True).count(),
        'total_requests': BookRequest.objects.filter(is_fulfilled=False).count(),
    }
    chips = [(v, label, SUBJECT_ICONS.get(v, '📚')) for v, label in SUBJECT_CHOICES]

    return render(request, 'index.html', {
        'page': page,
        'books': page.object_list,
        'search': search,
        'subject': subject,
        'condition': condition,
        'sort': sort,
        'sorts': [(k, v[0]) for k, v in SORTS.items()],
        'subjects': SUBJECT_CHOICES,
        'conditions': CONDITION_CHOICES,
        'chips': chips,
        'stats': stats,
        'page_query': _page_query(request),
        'filtered': bool(search or subject != 'all' or condition != 'all'),
    })


# ================= ABOUT =================
def about(request):
    return render(request, 'about.html')


# ================= SELL / EDIT A BOOK =================
@login_required
def sell_book(request):
    form = BookForm(request.POST or None, request.FILES or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        book = form.save(commit=False)
        book.seller = request.user
        book.save()
        messages.success(request, 'Your book has been listed successfully!')
        return redirect('home')
    return render(request, 'sell.html', {'form': form, 'editing': False})


@login_required
def edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, seller=request.user)
    old_image = book.image.name if book.image else None
    form = BookForm(request.POST or None, request.FILES or None, instance=book, user=request.user)
    if request.method == 'POST' and form.is_valid():
        book = form.save()
        if old_image and old_image != (book.image.name if book.image else None):
            book.image.storage.delete(old_image)
        messages.success(request, 'Listing updated.')
        return redirect('my_listings')
    return render(request, 'sell.html', {'form': form, 'editing': True, 'book': book})


# ================= REQUEST BOOK =================
def request_book(request):
    form = BookRequestForm(request.POST or None, user=request.user if request.user.is_authenticated else None)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.info(request, 'Please sign in to post a request.')
            return redirect(f"{reverse('login')}?next={reverse('request')}")
        if form.is_valid():
            req = form.save(commit=False)
            req.user = request.user
            req.save()
            messages.success(request, 'Your book request has been posted!')
            return redirect('request')

    qs = BookRequest.objects.filter(is_fulfilled=False).select_related('user')
    page = Paginator(qs, REQUESTS_PER_PAGE).get_page(request.GET.get('page'))
    return render(request, 'request.html', {
        'form': form,
        'page': page,
        'book_requests': page.object_list,
        'page_query': _page_query(request),
    })


# ================= MY LISTINGS =================
@login_required
def my_listings(request):
    return render(request, 'my_listings.html', {
        'books': Book.objects.filter(seller=request.user),
        'requests': BookRequest.objects.filter(user=request.user),
    })


@login_required
@require_POST
def mark_sold(request, book_id):
    book = get_object_or_404(Book, id=book_id, seller=request.user)
    book.is_available = False
    book.save(update_fields=['is_available', 'updated_at'])
    messages.success(request, f'"{book.title}" marked as sold.')
    return redirect('my_listings')


@login_required
@require_POST
def relist_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, seller=request.user)
    book.is_available = True
    book.save(update_fields=['is_available', 'updated_at'])
    messages.success(request, f'"{book.title}" is available again.')
    return redirect('my_listings')


@login_required
@require_POST
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id, seller=request.user)
    if book.image:
        book.image.delete(save=False)
    book.delete()
    messages.success(request, 'Listing deleted.')
    return redirect('my_listings')


@login_required
@require_POST
def fulfill_request(request, request_id):
    obj = get_object_or_404(BookRequest, id=request_id, user=request.user)
    obj.is_fulfilled = True
    obj.save(update_fields=['is_fulfilled'])
    messages.success(request, f'"{obj.title}" marked as found.')
    return redirect('my_listings')


@login_required
@require_POST
def delete_request(request, request_id):
    obj = get_object_or_404(BookRequest, id=request_id, user=request.user)
    if obj.image:
        obj.image.delete(save=False)
    obj.delete()
    messages.success(request, 'Request deleted.')
    return redirect('my_listings')


# ================= LOGIN & SIGNUP =================
def _unique_username(email):
    base = re.sub(r'[^\w.@+-]', '', email.split('@')[0])[:120] or 'user'
    username, n = base, 1
    while User.objects.filter(username__iexact=username).exists():
        username = f'{base}{n}'
        n += 1
    return username


def login_view(request):
    if request.user.is_authenticated:
        return redirect(_safe_next(request))

    ctx = {'active_tab': 'in', 'next': request.GET.get('next', ''), 'form_data': {}}

    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        ctx['next'] = request.POST.get('next', '')
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if form_type == 'signup':
            name = ' '.join(request.POST.get('name', '').split())
            confirm = request.POST.get('confirm_password', '')
            ctx.update(active_tab='up', form_data={'name': name, 'email': email})
            error = None
            try:
                if email:
                    validate_email(email)
            except ValidationError:
                error = 'Enter a valid email address.'

            if error is None:
                if not name or not email or not password:
                    error = 'All fields are required.'
                elif password != confirm:
                    error = 'Passwords do not match.'
                elif User.objects.filter(email__iexact=email).exists():
                    error = 'An account with this email already exists.'
            if error is None:
                try:
                    validate_password(password)
                except ValidationError as exc:
                    error = ' '.join(exc.messages)

            if error:
                messages.error(request, error)
                return render(request, 'login.html', ctx)

            first, _, last = name.partition(' ')
            user = User.objects.create_user(
                username=_unique_username(email), email=email, password=password,
                first_name=first[:150], last_name=last[:150],
            )
            login(request, user)
            messages.success(request, f'Welcome to BookBazr, {user.first_name or user.username}!')
            return redirect(_safe_next(request))

        if form_type == 'signin':
            ctx['form_data'] = {'email': email}
            user_obj = User.objects.filter(email__iexact=email).order_by('id').first() if email else None
            user = authenticate(request, username=user_obj.username, password=password) if user_obj else None
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect(_safe_next(request))
            messages.error(request, 'Invalid email or password.')
            return render(request, 'login.html', ctx)

    return render(request, 'login.html', ctx)


# ================= LOGOUT =================
@require_POST
def logout_view(request):
    name = request.user.first_name or request.user.username if request.user.is_authenticated else ''
    logout(request)
    messages.info(request, f"You've been logged out. See you{', ' + name if name else ''}!")
    return redirect('login')
