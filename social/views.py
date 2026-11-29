from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.http import require_POST
from django.db.models import Count

from .models import Post, Profile
from .forms import SignUpForm, LoginForm, PostForm, ProfileForm


def home(request):
    """
    Landing page for visitors and users.
    Displays hero overview, features, and a preview of recent community posts.
    """
    preview_posts = Post.objects.select_related('user', 'user__profile').prefetch_related('likes')[:6]
    total_users_count = User.objects.count()
    total_posts_count = Post.objects.count()

    context = {
        'preview_posts': preview_posts,
        'total_users_count': total_users_count,
        'total_posts_count': total_posts_count,
    }
    return render(request, 'social/home.html', context)


@login_required
def feed(request):
    """
    Core social feed displaying posts from all users in reverse chronological order.
    Includes suggested users and current user summary in the desktop 3-column layout.
    """
    posts = Post.objects.select_related('user', 'user__profile').prefetch_related('likes').all()
    user_liked_ids = set(request.user.liked_posts.values_list('id', flat=True))

    # Suggested users: other registered users excluding the current user
    suggested_users = (
        User.objects.exclude(id=request.user.id)
        .select_related('profile')
        .annotate(num_posts=Count('posts'))
        .order_by('-date_joined')[:5]
    )

    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    context = {
        'posts': posts,
        'user_liked_ids': user_liked_ids,
        'suggested_users': suggested_users,
        'user_profile': user_profile,
    }
    return render(request, 'social/feed.html', context)


def explore(request):
    """
    Discovery page showcasing recent public posts in a responsive visual grid.
    Publicly accessible to everyone.
    """
    posts = Post.objects.select_related('user', 'user__profile').prefetch_related('likes').all()
    user_liked_ids = set()
    if request.user.is_authenticated:
        user_liked_ids = set(request.user.liked_posts.values_list('id', flat=True))

    context = {
        'posts': posts,
        'user_liked_ids': user_liked_ids,
    }
    return render(request, 'social/explore.html', context)


def profile(request, username):
    """
    Dedicated profile page for viewing a user's details, stats, and gallery of posts.
    """
    target_user = get_object_or_404(User, username=username)
    target_profile, _ = Profile.objects.get_or_create(user=target_user)
    posts = target_user.posts.select_related('user').prefetch_related('likes').all()

    is_owner = (request.user.is_authenticated and request.user == target_user)
    user_liked_ids = set()
    if request.user.is_authenticated:
        user_liked_ids = set(request.user.liked_posts.values_list('id', flat=True))

    context = {
        'target_user': target_user,
        'target_profile': target_profile,
        'posts': posts,
        'post_count': posts.count(),
        'likes_received': target_profile.total_likes_received,
        'is_owner': is_owner,
        'user_liked_ids': user_liked_ids,
    }
    return render(request, 'social/profile.html', context)


@login_required
def edit_profile(request):
    """
    Allow authenticated users to edit their own profile bio and profile picture.
    Enforces authorization: users cannot edit another user's profile.
    """
    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile', username=request.user.username)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProfileForm(instance=user_profile)

    context = {
        'form': form,
        'user_profile': user_profile,
    }
    return render(request, 'social/edit_profile.html', context)


@login_required
def create_post(request):
    """
    Form and processing for publishing new posts with caption and optional image.
    """
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            messages.success(request, 'Your post has been published to Connectly!')
            return redirect('feed')
        else:
            messages.error(request, 'Could not publish post. Please check the form errors.')
    else:
        form = PostForm()

    context = {
        'form': form,
    }
    return render(request, 'social/create_post.html', context)


@login_required
@require_POST
def like_post(request, post_id):
    """
    Toggle like/unlike for a post.
    Protects state changes with POST requirement and CSRF protection.
    Supports both JSON response for AJAX and standard redirect fallback.
    """
    post = get_object_or_404(Post, id=post_id)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True

    is_ajax = (
        request.headers.get('x-requested-with') == 'XMLHttpRequest' or
        'application/json' in request.headers.get('Accept', '') or
        request.POST.get('ajax') == '1'
    )

    if is_ajax:
        return JsonResponse({
            'status': 'success',
            'liked': liked,
            'total_likes': post.likes.count(),
            'post_id': post.id,
        })

    referer = request.META.get('HTTP_REFERER')
    if referer:
        return HttpResponseRedirect(referer)
    return redirect('feed')


def signup(request):
    """
    Register a new user account with unique username/email and password validation.
    """
    if request.user.is_authenticated:
        return redirect('feed')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Connectly, @{user.username}! Your account is ready.')
            return redirect('feed')
        else:
            messages.error(request, 'Please correct the errors in the registration form.')
    else:
        form = SignUpForm()

    context = {
        'form': form,
    }
    return render(request, 'social/signup.html', context)


def login_view(request):
    """
    Authenticate an existing user.
    """
    if request.user.is_authenticated:
        return redirect('feed')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, @{user.username}!')
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('feed')
        else:
            messages.error(request, 'Invalid username or password. Please try again.')
    else:
        form = LoginForm(request)

    context = {
        'form': form,
    }
    return render(request, 'social/login.html', context)


def logout_view(request):
    """
    Log out the current user and redirect to home.
    """
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')
