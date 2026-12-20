from django.urls import path
from .views import (
    home, about, login_view, logout_view,
    add_book, dashboard 
)

urlpatterns = [
    path("", home, name="home"),
    path("about/", about, name="about"),
    path("add-book/", add_book, name="add_book"),
    path("dashboard/", dashboard, name="dashboard"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
]
