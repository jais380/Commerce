from django.contrib import admin

from .models import Listings, User, Comment, Bid

# Register your models here.

admin.site.register(Listings)
admin.site.register(User)
admin.site.register(Comment)
admin.site.register(Bid)

