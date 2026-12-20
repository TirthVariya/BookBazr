from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('sell/', views.sell_book, name='sell'),
    path('edit-book/<int:book_id>/', views.edit_book, name='edit_book'),
    path('request/', views.request_book, name='request'),
    path('my-listings/', views.my_listings, name='my_listings'),
    path('mark-sold/<int:book_id>/', views.mark_sold, name='mark_sold'),
    path('relist/<int:book_id>/', views.relist_book, name='relist_book'),
    path('delete-book/<int:book_id>/', views.delete_book, name='delete_book'),
    path('request/<int:request_id>/fulfilled/', views.fulfill_request, name='fulfill_request'),
    path('request/<int:request_id>/delete/', views.delete_request, name='delete_request'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
