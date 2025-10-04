from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("add", views.add_list, name= "add_list"),
    path("Listing/<int:listings_id>", views.listings, name="listings"),
    path("categories", views.category, name="categories"),
    path("category/<str:content_category>", views.content, name="content"),
    path("mylistings", views.owner, name="owner"),
    path("add_watchlist/<int:listings_id>", views.add_watchlist, name="add_watchlist"),
    path("<int:user_id>/watchlist", views.watchlist, name="watchlist"),
    path("<int:user_id>/remove_watchlist", views.remove_watchlist, name="remove_watchlist"),
    path("<int:listings_id>/add_comment", views.add_comment, name="add_comment"),
    path("<int:listings_id>/add_bid", views.add_bid, name="add_bid"),
    path("<int:listings_id>/close_bid", views.close_bid, name="close_bid")
]
