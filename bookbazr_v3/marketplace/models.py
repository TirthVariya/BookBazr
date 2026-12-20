import re
from urllib.parse import quote

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models


CONDITION_CHOICES = [
    ('new', 'New'),
    ('like_new', 'Like New'),
    ('good', 'Good'),
    ('fair', 'Fair'),
    ('poor', 'Poor'),
]

SUBJECT_CHOICES = [
    ('engineering', 'Engineering'),
    ('science', 'Science'),
    ('mathematics', 'Mathematics'),
    ('computer_science', 'Computer Science'),
    ('arts', 'Arts & Humanities'),
    ('business', 'Business'),
    ('history', 'History'),
    ('other', 'Other'),
]


class ContactMixin:
    """Turns the free-text contact field into a safe mailto:/tel: link."""
    @property
    def contact_href(self):
        c = (self.contact or '').strip()
        if not c:
            return ''
        if '@' in c:
            return f'mailto:{c}?subject={quote(self.contact_subject)}'
        digits = re.sub(r'[^\d+]', '', c)
        return f'tel:{digits}' if digits else ''

    @property
    def contact_is_email(self):
        return '@' in (self.contact or '')


class Book(ContactMixin, models.Model):
    """Books listed for sale by students."""
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES, default='other')
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    contact = models.CharField(max_length=100, blank=True, help_text='Email or phone')
    image = models.ImageField(upload_to='book_listings/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def contact_subject(self):
        return f'BookBazr: {self.title}'

    def __str__(self):
        return f"{self.title} by {self.author}"


class BookRequest(ContactMixin, models.Model):
    """Books that students are looking for."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests')
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200, blank=True)
    subject = models.CharField(max_length=50, choices=SUBJECT_CHOICES, default='other')
    description = models.TextField(blank=True)
    contact = models.CharField(max_length=100, blank=True)
    max_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(0)])
    image = models.ImageField(upload_to='book_requests/', blank=True, null=True)
    is_fulfilled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def contact_subject(self):
        return f'BookBazr: I have "{self.title}"'

    def __str__(self):
        return f"Request: {self.title}"
