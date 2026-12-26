from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Work, Like
from .services import compute_embedding, get_similar_works
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import UserRegisterForm
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Work, Like
from .services import compute_embedding, get_similar_works, get_personal_recommendations


def work_list(request):
    works = Work.objects.all().order_by('-created_at')
    personalized = []
    if request.user.is_authenticated:
        personalized = get_personal_recommendations(request.user)
    return render(request, 'works/list.html', {'works': works, 'personalized': personalized})


def work_detail(request, pk):
    work = get_object_or_404(Work, pk=pk)
    similar = get_similar_works(work, top_n=3)
    liked = Like.objects.filter(user=request.user, work=work).exists() if request.user.is_authenticated else False
    return render(request, 'works/detail.html', {
        'work': work, 'similar': similar,
        'liked': liked, 'likes_count': work.likes.count()
    })

@login_required
def profile(request):
    works = Work.objects.filter(author=request.user)
    liked = [l.work for l in request.user.work_likes.all()]
    return render(request, 'works/profile.html', {'works': works, 'liked': liked})

@login_required
def work_create(request):
    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']
        tags = request.POST.get('tags', '')
        content = request.POST['content']
        embedding = compute_embedding(description + ' ' + tags)
        Work.objects.create(
            author=request.user,
            title=title,
            description=description,
            tags=tags,
            content=content,
            embedding=embedding,
        )
        return redirect('work_list')
    return render(request, 'works/create.html')


def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('work_list')
    else:
        form = UserRegisterForm()
    return render(request, 'works/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('work_list')
    else:
        form = AuthenticationForm()
    return render(request, 'works/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('work_list')




@login_required
@require_POST
def toggle_like(request, pk):
    work = get_object_or_404(Work, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, work=work)
    if not created:
        like.delete()
    return redirect('work_detail', pk=pk)