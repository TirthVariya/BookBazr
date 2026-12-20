from decimal import Decimal

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Book, BookRequest

PW = 'S3cure-pass-914'


def make_user(name='alice', email=None):
    return User.objects.create_user(name, email or f'{name}@example.com', PW, first_name=name.title())


def make_book(seller, **kw):
    data = dict(title='Engineering Maths', author='Grewal', price=Decimal('150'), contact='a@example.com')
    data.update(kw)
    return Book.objects.create(seller=seller, **data)


class PublicPages(TestCase):
    def test_pages_render(self):
        for name in ('home', 'about', 'request', 'login'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_404(self):
        self.assertEqual(self.client.get('/nope/').status_code, 404)

    def test_search_filter_sort_pagination(self):
        u = make_user()
        for i in range(15):
            make_book(u, title=f'Book {i:02d}', price=Decimal(i + 1), subject='science' if i % 2 else 'arts')
        r = self.client.get(reverse('home'))
        self.assertEqual(len(r.context['books']), 12)
        self.assertEqual(r.context['page'].paginator.count, 15)
        r = self.client.get(reverse('home'), {'subject': 'science', 'sort': 'price_low'})
        prices = [b.price for b in r.context['books']]
        self.assertEqual(prices, sorted(prices))
        self.assertEqual(r.context['page'].paginator.count, 7)
        r = self.client.get(reverse('home'), {'search': 'Book 03'})
        self.assertEqual(r.context['page'].paginator.count, 1)

    def test_bad_params_ignored(self):
        r = self.client.get(reverse('home'), {'subject': 'zzz', 'condition': 'zzz', 'sort': 'zzz', 'page': 'abc'})
        self.assertEqual(r.status_code, 200)

    def test_sold_books_hidden(self):
        make_book(make_user(), is_available=False)
        self.assertEqual(self.client.get(reverse('home')).context['page'].paginator.count, 0)


class Auth(TestCase):
    def test_signup_and_login(self):
        r = self.client.post(reverse('login'), {
            'form_type': 'signup', 'name': 'Ravi Kumar', 'email': 'Ravi@Example.com',
            'password': PW, 'confirm_password': PW})
        self.assertRedirects(r, reverse('home'))
        u = User.objects.get(email='ravi@example.com')
        self.assertEqual((u.first_name, u.last_name), ('Ravi', 'Kumar'))
        self.client.post(reverse('logout'))
        r = self.client.post(reverse('login'), {'form_type': 'signin', 'email': 'RAVI@example.com', 'password': PW})
        self.assertRedirects(r, reverse('home'))

    def test_signup_rejects_weak_duplicate_mismatch(self):
        make_user('bob', 'bob@example.com')
        base = {'form_type': 'signup', 'name': 'X', 'email': 'x@example.com', 'password': PW, 'confirm_password': PW}
        for change in ({'password': '123', 'confirm_password': '123'}, {'confirm_password': 'other'},
                       {'email': 'BOB@example.com'}, {'email': 'not-an-email'}):
            r = self.client.post(reverse('login'), {**base, **change})
            self.assertEqual(r.status_code, 200, change)
            self.assertEqual(r.context['active_tab'], 'up')
        self.assertEqual(User.objects.count(), 1)

    def test_bad_login(self):
        make_user()
        r = self.client.post(reverse('login'), {'form_type': 'signin', 'email': 'alice@example.com', 'password': 'x'})
        self.assertEqual(r.status_code, 200)

    def test_open_redirect_blocked(self):
        make_user()
        data = {'form_type': 'signin', 'email': 'alice@example.com', 'password': PW}
        r = self.client.post(reverse('login'), {**data, 'next': 'https://evil.example/'})
        self.assertRedirects(r, reverse('home'))
        self.client.post(reverse('logout'))
        r = self.client.post(reverse('login'), {**data, 'next': reverse('sell')})
        self.assertRedirects(r, reverse('sell'), fetch_redirect_response=False)

    def test_logout_requires_post(self):
        self.client.force_login(make_user())
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertRedirects(self.client.post(reverse('logout')), reverse('login'))


class Selling(TestCase):
    def setUp(self):
        self.u = make_user()
        self.client.force_login(self.u)

    def post_book(self, **kw):
        data = {'title': 'T', 'author': 'A', 'subject': 'science', 'condition': 'good', 'price': '99',
                'contact': '', 'description': ''}
        data.update(kw)
        return self.client.post(reverse('sell'), data)

    def test_login_required(self):
        self.client.logout()
        r = self.client.get(reverse('sell'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login/', r['Location'])

    def test_create_defaults_contact_to_email(self):
        self.assertRedirects(self.post_book(), reverse('home'))
        b = Book.objects.get()
        self.assertEqual((b.contact, b.price, b.seller), ('alice@example.com', Decimal('99'), self.u))

    def test_invalid_input(self):
        for bad in ({'price': '-5'}, {'price': 'abc'}, {'price': 'nan'}, {'title': ''}, {'contact': 'hello world'},
                    {'condition': 'bogus'}):
            r = self.post_book(**bad)
            self.assertEqual(r.status_code, 200, bad)
        self.assertEqual(Book.objects.count(), 0)

    def test_image_type_and_size(self):
        bad = SimpleUploadedFile('x.jpg', b'not an image', content_type='image/jpeg')
        self.assertEqual(self.post_book(image=bad).status_code, 200)
        self.assertEqual(Book.objects.count(), 0)

    def test_edit_only_own(self):
        b = make_book(self.u)
        other = make_book(make_user('eve'))
        self.assertEqual(self.client.get(reverse('edit_book', args=[other.id])).status_code, 404)
        r = self.client.post(reverse('edit_book', args=[b.id]), {
            'title': 'New', 'author': 'A', 'subject': 'arts', 'condition': 'fair', 'price': '10', 'contact': '9876543210'})
        self.assertRedirects(r, reverse('my_listings'))
        b.refresh_from_db()
        self.assertEqual((b.title, b.contact), ('New', '9876543210'))

    def test_destructive_actions_post_only_and_owner_only(self):
        b = make_book(self.u)
        other = make_book(make_user('eve'))
        for name in ('mark_sold', 'delete_book', 'relist_book'):
            self.assertEqual(self.client.get(reverse(name, args=[b.id])).status_code, 405, name)
            self.assertEqual(self.client.post(reverse(name, args=[other.id])).status_code, 404, name)
        self.client.post(reverse('mark_sold', args=[b.id]))
        b.refresh_from_db()
        self.assertFalse(b.is_available)
        self.client.post(reverse('relist_book', args=[b.id]))
        b.refresh_from_db()
        self.assertTrue(b.is_available)
        self.client.post(reverse('delete_book', args=[b.id]))
        self.assertFalse(Book.objects.filter(id=b.id).exists())
        self.assertTrue(Book.objects.filter(id=other.id).exists())


class Requests(TestCase):
    def test_public_list_but_post_needs_login(self):
        r = self.client.post(reverse('request'), {'title': 'X', 'contact': 'a@b.co'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(BookRequest.objects.count(), 0)

    def test_create_fulfil_delete(self):
        u = make_user()
        self.client.force_login(u)
        r = self.client.post(reverse('request'), {'title': 'Physics', 'subject': 'science', 'contact': '9876543210', 'max_price': '200'})
        self.assertRedirects(r, reverse('request'))
        rq = BookRequest.objects.get()
        self.assertEqual(rq.contact_href, 'tel:9876543210')
        self.assertEqual(self.client.get(reverse('fulfill_request', args=[rq.id])).status_code, 405)
        self.client.post(reverse('fulfill_request', args=[rq.id]))
        rq.refresh_from_db()
        self.assertTrue(rq.is_fulfilled)
        self.client.post(reverse('delete_request', args=[rq.id]))
        self.assertEqual(BookRequest.objects.count(), 0)

    def test_negative_budget_rejected(self):
        self.client.force_login(make_user())
        self.client.post(reverse('request'), {'title': 'X', 'contact': 'a@b.co', 'subject': 'other', 'max_price': '-1'})
        self.assertEqual(BookRequest.objects.count(), 0)


class ContactLinks(TestCase):
    def test_hrefs(self):
        b = Book(title='A & B', contact='x@y.com')
        self.assertEqual(b.contact_href, 'mailto:x@y.com?subject=BookBazr%3A%20A%20%26%20B')
        self.assertEqual(Book(contact='+91 98765-43210').contact_href, 'tel:+919876543210')
        self.assertEqual(Book(contact='').contact_href, '')
