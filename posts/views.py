from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count
from django.contrib.auth.decorators import login_required
from .models import Category, Post, Author, Comment, Like, Favorite

def get_author(user):
    qs = Author.objects.filter(user=user)
    if qs.exists():
        return qs[0]
    return None

def homepage(request):
    categories = Category.objects.all()[0:6]
    featured = Post.objects.filter(featured=True)
    latest = Post.objects.order_by('-timestamp')[0:3]
    context = {
        'object_list': featured,
        'latest': latest,
        'categories': categories,
    }
    return render(request, 'homepage.html', context)

def post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    latest = Post.objects.order_by('-timestamp')[:3]
    comments = post.comments.filter(active=True)
    
    # Like functionality
    liked = False
    disliked = False
    is_favorited = False
    
    if request.user.is_authenticated:
        user_like = Like.objects.filter(user=request.user, post=post).first()
        if user_like:
            if user_like.value == 'Like':
                liked = True
            elif user_like.value == 'Dislike':
                disliked = True
        
        # Check if favorited
        is_favorited = Favorite.objects.filter(user=request.user, post=post).exists()
    
    like_count = Like.objects.filter(post=post, value='Like').count()
    dislike_count = Like.objects.filter(post=post, value='Dislike').count()

    if request.method == 'POST':
        if request.user.is_authenticated:
            content = request.POST.get('content')
            if content:
                Comment.objects.create(
                    post=post,
                    user=request.user,
                    content=content
                )
                return redirect('post', slug=slug)

    context = {
        'post': post,
        'latest': latest,
        'comments': comments,
        'liked': liked,
        'disliked': disliked,
        'like_count': like_count,
        'dislike_count': dislike_count,
        'is_favorited': is_favorited,
    }
    return render(request, 'post.html', context)

@login_required
def like_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    user = request.user
    
    like_obj = Like.objects.filter(user=user, post=post).first()
    
    if like_obj:
        if like_obj.value == 'Like':
            like_obj.delete()
        else:
            like_obj.value = 'Like'
            like_obj.save()
    else:
        Like.objects.create(user=user, post=post, value='Like')
    
    return redirect('post', slug=slug)

@login_required
def dislike_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    user = request.user
    
    like_obj = Like.objects.filter(user=user, post=post).first()
    
    if like_obj:
        if like_obj.value == 'Dislike':
            like_obj.delete()
        else:
            like_obj.value = 'Dislike'
            like_obj.save()
    else:
        Like.objects.create(user=user, post=post, value='Dislike')
    
    return redirect('post', slug=slug)

@login_required
def toggle_favorite(request, slug):
    post = get_object_or_404(Post, slug=slug)
    favorite = Favorite.objects.filter(user=request.user, post=post).first()
    
    if favorite:
        favorite.delete()
    else:
        Favorite.objects.create(user=request.user, post=post)
    
    return redirect('post', slug=slug)

@login_required
def my_favorites(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('post')
    context = {
        'favorites': favorites,
    }
    return render(request, 'favorites.html', context)

@login_required
def report(request):
    # Just simple counts
    total_posts = Post.objects.count()
    total_comments = Comment.objects.count()
    total_likes = Like.objects.filter(value='Like').count()
    total_favorites = Favorite.objects.count()
    
    context = {
        'total_posts': total_posts,
        'total_comments': total_comments,
        'total_likes': total_likes,
        'total_favorites': total_favorites,
    }
    return render(request, 'report.html', context)

def about(request):
    return render(request, 'about_page.html')

def search(request):
    queryset = Post.objects.all()
    query = request.GET.get('q')
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query) |
            Q(overview__icontains=query)
        ).distinct()
    context = {
        'object_list': queryset
    }
    return render(request, 'search_bar.html', context)

def postlist(request, slug):
    category = get_object_or_404(Category, slug=slug)
    posts = Post.objects.filter(categories__in=[category])

    context = {
        'posts': posts,
        'category': category,
    }
    return render(request, 'post_list.html', context)

def allposts(request):
    posts = Post.objects.order_by('-timestamp')

    context = {
        'posts': posts,
    }
    return render(request, 'all_posts.html', context)