import re

from django import forms
from django.core.validators import validate_email

from .models import Book, BookRequest, CONDITION_CHOICES, SUBJECT_CHOICES

MAX_IMAGE_BYTES = 5 * 1024 * 1024
PHONE_RE = re.compile(r'^\+?[\d\s\-()]{7,20}$')


def _clean_contact(value):
    value = (value or '').strip()
    if not value:
        return value
    if '@' in value:
        validate_email(value)
    elif not PHONE_RE.match(value):
        raise forms.ValidationError('Enter a valid email address or phone number.')
    return value


def _clean_image(image):
    if image and hasattr(image, 'size') and image.size > MAX_IMAGE_BYTES:
        raise forms.ValidationError('Image is too large (max 5 MB).')
    return image


class _Base(forms.ModelForm):
    """Shared contact/image cleaning; blank contact falls back to the user's email."""

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_contact(self):
        contact = _clean_contact(self.cleaned_data.get('contact'))
        if not contact and self.user is not None:
            contact = self.user.email
        if not contact:
            raise forms.ValidationError('Add an email or phone so people can reach you.')
        return contact

    def clean_image(self):
        return _clean_image(self.cleaned_data.get('image'))


class BookForm(_Base):
    condition = forms.ChoiceField(choices=CONDITION_CHOICES, initial='good')

    class Meta:
        model = Book
        fields = ['title', 'author', 'subject', 'condition', 'price', 'contact', 'description', 'image']
        labels = {'contact': 'Contact (Email or Phone)', 'price': 'Price (₹)'}
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Engineering Mathematics', 'maxlength': 200}),
            'author': forms.TextInput(attrs={'placeholder': 'e.g. B.S. Grewal', 'maxlength': 200}),
            'price': forms.NumberInput(attrs={'placeholder': 'e.g. 150', 'min': 0, 'step': 1, 'inputmode': 'numeric'}),
            'contact': forms.TextInput(attrs={'placeholder': 'e.g. your@email.com (defaults to your account email)', 'maxlength': 100}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Edition, condition details, any notes for the buyer…'}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
        }


class BookRequestForm(_Base):
    class Meta:
        model = BookRequest
        fields = ['title', 'author', 'subject', 'max_price', 'contact', 'description']
        labels = {'max_price': 'Max Budget (₹)'}
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': "Book you're looking for", 'maxlength': 200}),
            'author': forms.TextInput(attrs={'placeholder': 'Author name (optional)', 'maxlength': 200}),
            'max_price': forms.NumberInput(attrs={'placeholder': 'e.g. 200', 'min': 0, 'step': 1, 'inputmode': 'numeric'}),
            'contact': forms.TextInput(attrs={'placeholder': 'Email or phone so sellers can reach you', 'maxlength': 100}),
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Edition preferences, condition requirements…'}),
        }
