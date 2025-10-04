from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.db.models import Count

from .models import User, Listings, Comment, Bid



def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")


def index(request):
    return render(request, "auctions/index.html", {
        "listings": Listings.objects.all()
    })    


@login_required
def add_list(request):
    if request.method == "POST":
        # Get form data from POST request
        title = request.POST["title"]
        description = request.POST["description"]
        price = request.POST["price"]
        image = request.POST["image"]
        category = request.POST["category"]
        owner = request.POST["owner"]
        
        # Create and save new listing
        listing = Listings(
            title=title,
            description=description,
            price=price,
            image=image,
            category=category,
            owner=owner
        )
        listing.save()
        
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/add_list.html", {
            "message": "CREATE YOUR NEW LISTING FOR THE BIDDING WAR"
        })
    


@login_required
def listings(request, listings_id):
    listings = Listings.objects.get(pk=listings_id)
    comments = Comment.objects.filter(listings_id=listings_id)
    highest_bid = Bid.objects.filter(listings_id=listings_id).order_by('-price').first()
    if highest_bid and highest_bid.price >= listings.price:

        # Update the current listing price with the highest bid 
        listings.price = highest_bid.price
        listings.save()
        return render(request, "auctions/listings.html", {
            "message": "Place a higher Bid if you can :)",
            "listings": listings,
            "comments": comments,
            "bids": highest_bid
        })
    else:
        return render(request, "auctions/listings.html", {
                "message": "Place a higher Bid if you can :)",
                "listings": listings,
                "comments": comments,
                "bids": highest_bid
            })


@login_required
def category(request):

    # Get all categories alphabetical other with their number of listings
    categories = Listings.objects.values('category').annotate(count=Count('category')).order_by('category')
    return render(request, "auctions/category.html", {
        "categories":categories
    })

@login_required
def content(request, content_category):
    contents= Listings.objects.filter(category=content_category)
    return render(request, "auctions/content.html", {
        "contents": contents,
        "category_name": content_category
    })

@login_required
def owner(request):

    # Get the id, ownership and title of all listings
    owners= Listings.objects.values('id', 'owner', 'title').annotate(count=Count('owner'))
    return render(request, "auctions/mylistings.html", {
        "owners": owners
    })

@login_required
def add_watchlist(request, listings_id):
    if request.method == "POST":

        # Get form data from POST request
        listings= Listings.objects.get(pk=listings_id)
        user= User.objects.get(pk=int(request.POST["watchlist"]))
        user.listings.add(listings)
        return HttpResponseRedirect(reverse("watchlist", args=(user.id,)))

@login_required
def watchlist(request, user_id):
    watchlist= User.objects.get(id=user_id)
    return render(request, "auctions/watchlist.html", {
        "watchlists": watchlist.listings.all()
    })

@login_required
def remove_watchlist(request, user_id):
    if request.method == "POST":

        # Get form data from POST request
        user_watchlist= User.objects.get(pk=user_id)
        listings_watchlist= Listings.objects.get(pk=int(request.POST["remove_watchlist"]))
        user_watchlist.listings.remove(listings_watchlist)
        return HttpResponseRedirect(reverse('watchlist', args=(user_id,)))
    

@login_required
def add_comment(request, listings_id):
    if request.method == "POST":

        # Get form data from POST request
        listings_id= Listings.objects.get(pk=listings_id)
        username= User.objects.get(username=str(request.POST["username"]))
        comment= request.POST["comment"]

        # Create and save new comment
        comments= Comment(
            listings_id=listings_id.id,
            username=username,
            comment=comment
        )

        comments.save()
        listings_id= listings_id.id

        return HttpResponseRedirect(reverse("listings", args=(listings_id,)))
    

@login_required
def add_bid(request, listings_id):
    if request.method == "POST":

        # Get form data from POST request
        listings_id=Listings.objects.get(pk=listings_id)
        username=User.objects.get(username=str(request.POST["username"]))
        bid=float(request.POST["bid"])



        highest_bid = Bid.objects.filter(listings_id=listings_id.id).order_by('-price').first()

        if highest_bid and bid <= highest_bid.price:
            return render(request, "auctions/add_bid.html", {
                "listings": listings_id,
                "message": "Bid is less than or exactly the current price. Try add small money nah!! :)"
            })
        
        elif bid <= listings_id.price:
            return render(request, "auctions/add_bid.html", {
                "listings": listings_id, 
                "message": "Bid is less than or exactly the starting price. Be the first to add small money nah!! :)"
            })
        
        # Create and save bids
        bids= Bid(
            listings_id=listings_id.id,
            username=username,
            price=bid
        )

        bids.save()

        listings_id=listings_id.id

        return HttpResponseRedirect(reverse("listings", args=(listings_id,)))
    

@login_required
def close_bid(request, listings_id):
    if request.method == "POST":

        # Get form data from POST request
        listings= Listings.objects.get(pk=listings_id)
        listings.status= request.POST["status"]

        # Save a closed bid
        listings.save()

    return HttpResponseRedirect(reverse("listings", args=(listings_id,)))