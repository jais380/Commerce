from django.contrib.auth.models import AbstractUser
from django.db import models

class Listings(models.Model):
    CATEGORY_CHOICES = [
        ('practice', 'Practice'),
        ('sport', 'Sport'),
        ('fashion', 'Fashion'),
        ('pastery', 'Pastery'),
    ]

    title = models.CharField(max_length=64)
    description = models.CharField(max_length=500)
    price = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    image = models.URLField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    owner = models.CharField(max_length=64)
    status = models.CharField(max_length=64, blank=True)

    def __str__(self):
        return f"{self.id}: {self.title}"


class User(AbstractUser):
    listings= models.ManyToManyField(Listings, blank=True, related_name="listings")


class Comment(models.Model):
    listings_id= models.CharField(max_length=1000)
    username= models.CharField(max_length=1000)
    comment= models.CharField(max_length=100000000)
    timestamp= models.DateTimeField(auto_now_add=True)

class Bid(models.Model):
    listings_id= models.CharField(max_length=1000)
    username= models.CharField(max_length=1000)
    price= models.IntegerField()
