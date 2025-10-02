# Models & Database Controls imports
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from .models import Post, Like, Comment, Follow, View, PostViewDuration
from django.db.models import Count, Sum
from django.contrib.auth.models import User

# Authenticating imports
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login , logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .forms import CustomUserCreationForm
from django.contrib.auth.forms import AuthenticationForm

from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import now
from datetime import timedelta
from django.urls import reverse
import requests

import random
from .Extra_Tools import *
from .Algorithm import *
# from .Algorithm_temp import *



@csrf_exempt
def record_view(request, post_id):
    if request.method == "POST":
        try:
            post = Post.objects.get(id=post_id)
            view = View.objects.create(viewer=request.user, post=post)
        except Post.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Post not found'}, status=404)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)


def start_viewing_post(request, post_id):
    print("\n\n I am in start_viewing_post func \n\n")
    """Marks the start of a user's viewing session for a post."""
    if request.user.is_authenticated:
        post = get_object_or_404(Post, id=post_id)
        view_entry, created = PostViewDuration.objects.get_or_create(
            viewer=request.user, post=post, end_time=None
        )
        if created:
            view_entry.start_time = now()
            view_entry.save()

            # Record-View
            record_url = request.build_absolute_uri(reverse('record_view', args=[post_id]))
            requests.get(record_url)

        return JsonResponse({"message": "Viewing started"})
    return JsonResponse({"error": "User not authenticated"}, status=401)


def stop_viewing_post(request, post_id):
    """Marks the end of a user's viewing session for a post."""
    if request.user.is_authenticated:
        try:
            view_entry = PostViewDuration.objects.get(viewer=request.user, post_id=post_id, end_time=None)
            view_entry.end_time = now()
            print(f"      Post Viewing Time:  {int((view_entry.end_time - view_entry.start_time).total_seconds())}sec.")
            view_entry.save()

            return JsonResponse({"message": "Viewing stopped"})
        except PostViewDuration.DoesNotExist:
            return JsonResponse({"error": "No active viewing session found"}, status=400)
    return JsonResponse({"error": "User not authenticated"}, status=401)










# def get_random_posts(Authors=None):
#     if Authors is not None:
#         Posts = Post.objects.filter(author__in=Authors)
#     else:
#         Posts = Post.objects.all()

#     List_Posts = list(Posts)
    
#     for i in range(128):
#         random.shuffle(List_Posts)

#     return List_Posts






@login_required
def Home(request):

    # Examples
    print(Round_nums(999))        # 999
    print(Round_nums(1550))       # 1K
    print(Round_nums(450000))     # 450K
    print(Round_nums(1250000))    # 1.2M
    print(Round_nums(45000000))   # 45M
    print(Round_nums(1000000000)) # 1B




    followings = request.user.following.all()
    Followed_list = []
    for i in followings:
        Followed_list.append(i.followed)
    user = request.user if request.user.is_authenticated else None
    Posts = get_ranked_posts(user, Followed_list) #return just the posts of who the request user is following

    for post in Posts:
        Likes = Like.objects.filter(post=post)
        Likes_num = len(Likes)
        
        post.image = f"../media/{post.image}"
        comments_list = post.comments_list()

        user_likes = Like.objects.filter(user=request.user)
        user_liked_posts = {like.post.id for like in user_likes}


    context = {
        'posts': Posts,
        'comments_list' : comments_list,
        'user_liked_posts': user_liked_posts,
    
    }
    return render(request, "Explor_Followed.html", context)


from django.shortcuts import render
from .models import Post, Like
from .Algorithm import get_ranked_posts

def Randomlly_Posts(request):
    # Check if a specific post ID is provided in the URL
    shared_post_id = request.GET.get('post_id')
    
    # Get the ranked posts using your algorithm
    user = request.user if request.user.is_authenticated else None
    Posts = get_ranked_posts(user)
    
    # If a shared post ID is provided, move that post to the top
    if shared_post_id:
        try:
            shared_post = Post.objects.get(id=shared_post_id)
            # Remove the shared post from the list if it exists
            Posts = [post for post in Posts if post.id != shared_post.id]
            # Insert the shared post at the top
            Posts.insert(0, shared_post)
        except Post.DoesNotExist:
            pass  # If the post doesn't exist, ignore and proceed

    # Prepare context for the template
    context = {
        'posts': Posts,
        'user_liked_posts': set(Like.objects.filter(user=request.user).values_list('post_id', flat=True)) if request.user.is_authenticated else set(),
    }
    return render(request, "Expor_Randomlly.html", context)





@login_required
def like_post(request, post_id):
    if request.method == "POST":
        post = get_object_or_404(Post, id=post_id)
        user = request.user
        # print(f"    post:{post}\n   user:{user}")

        # Check if the user has already liked the post
        like, created = Like.objects.get_or_create(user=user, post=post)
        # print(f"    created:{created}\n    like:{like}")
        if not created:
            # User has already liked the post, so remove the like
            like.delete()
            liked = False
        else:
            liked = True

        # Return the new like count
        likes_count = post.likes.count()
        # print(f"    likes_count:{likes_count}")



        return JsonResponse({'likes_count': likes_count, 'liked': liked})
    
    return redirect('home_page')

def comment_post(request, post_id):

    post = get_object_or_404(Post, id=post_id)
    
    if request.method == 'POST' :
        new_comment=Comment.objects.create(
            post=post,
            author=request.user,
            content=request.POST.get('body')
        )

        print(f"    new_comment:{new_comment}")

        return redirect('Home_url')

@login_required
def view_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    
    # Track the view if the user hasn't already viewed the post
    if not View.objects.filter(user=request.user, post=post).exists():
        View.objects.create(user=request.user, post=post)
    
    return render(request, 'posts/post_detail.html', {'post': post})

@login_required
def User_Profile(request): # The "request.user" Profile-Page
    Followers = Follow.objects.filter(followed=request.user)
    Followers = len(Followers)

    Followeds = Follow.objects.filter(follower=request.user)
    Followeds = len(Followeds)

    Views = View.objects.filter(post__author=request.user)
    Views = len(Views)

    Posts = Post.objects.filter(author=request.user)
    Posts_Len = len(Posts)

    context = {
        "Followers" : Followers,
        "Followeds" : Followeds,
        "Views" : Views,
        "Posts_Len" : Posts_Len,
        "Posts" : Posts,
        }

    return render(request, "User_Profile.html", context)

# def Temp_Profile(request):
#     return render(request, "Profile_temp.html")





def Users_Page(request, user_id): # The Other User's Profile-Page
    user = get_object_or_404(User, id=user_id)

    Followers = Follow.objects.filter(followed=user)
    Followers_len = Followers.count()

    # if request.user in list(Followers):
    #     Is_RequestUser_Following_ThisUser = True
    #     print(True)
    # else:
    #     Is_RequestUser_Following_ThisUser = False
    #     print(False)

    try:
        Follow.objects.get(follower=request.user, followed=user)
        Is_RequestUser_Following_ThisUser = True
    except:
        Is_RequestUser_Following_ThisUser = False


    Followeds = Follow.objects.filter(follower=user)
    Followeds_len = len(Followeds)

    Views = View.objects.filter(post__author=user)
    Views_len = len(Views)

    Posts = Post.objects.filter(author__username=user)
    Posts_Len = len(Posts)
    print(user, Posts, sep='\n')

    context = {
        "user" : user,
        "Is_RequestUser_Following_ThisUser" : Is_RequestUser_Following_ThisUser,
        "Followers" : Followers_len,
        "Followeds" : Followeds_len,
        "Views" : Views_len,
        "Posts_Len" : Posts_Len,
        "Posts" : Posts,
        }
    print(context)

    return render(request, "Users_Page.html", context)






















from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib import messages

def Signup(request):
    field_errors = {}  # Dictionary to store field-specific errors

    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        # اعتبارسنجی داده‌ها
        if password1 != password2:
            field_errors['password2'] = "Passwords do not match."

        if User.objects.filter(username=username).exists():
            field_errors['username'] = "Username already exists."

        if User.objects.filter(email=email).exists():
            field_errors['email'] = "Email already exists."

        # اگر خطایی وجود نداشت، کاربر ایجاد شود
        if not field_errors:
            user = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                password=password1
            )
            user.save()

            # لاگین کاربر پس از ثبت‌نام
            login(request, user)
            messages.success(request, "Account created successfully!")
            return redirect('Home_url')  # به صفحه اصلی هدایت شود

    # اگر خطا وجود داشت یا درخواست GET بود، فرم را با خطاها نمایش دهید
    return render(request, 'Signup.html', {'field_errors': field_errors})


def Login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # احراز هویت کاربر
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully!")
            return redirect('Home_url')  # به صفحه اصلی هدایت شود
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('Login')

    return render(request, 'Login.html')



from django.contrib.auth import logout
def Logout(request):
    logout(request)
    return redirect('Login') 









