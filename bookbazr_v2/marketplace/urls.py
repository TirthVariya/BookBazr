from django.urls import path
from .views import (
    home, about, login_view, logout_view,
    sell_book, request_book, my_listings,
    mark_sold, delete_book,
)

urlpatterns = [
    path('', home, name='home'),
    path('about/', about, name='about'),
    path('sell/', sell_book, name='sell'),
    path('request/', request_book, name='request'),
    path('my-listings/', my_listings, name='my_listings'),
    path('mark-sold/<int:book_id>/', mark_sold, name='mark_sold'),
    path('delete-book/<int:book_id>/', delete_book, name='delete_book'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
]
