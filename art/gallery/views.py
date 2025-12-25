from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Painting, Artist, Genre, PaintingLike, ArtistLike, UserPreference


@login_required
@require_POST
def like_painting(request, pk):
    painting = get_object_or_404(Painting, pk=pk)
    like, created = PaintingLike.objects.get_or_create(
        user=request.user,
        painting=painting
    )
    
    if not created:
        # Если лайк уже существует - убираем его
        like.delete()
        liked = False
    else:
        liked = True
    
    # Обновляем предпочтения пользователя
    user_pref, created = UserPreference.objects.get_or_create(user=request.user)
    user_pref.update_preferences()
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'like_count': painting.like_count()
        })
    
    return redirect('painting_detail', pk=pk)

@login_required
@require_POST
def like_artist(request, pk):
    artist = get_object_or_404(Artist, pk=pk)
    like, created = ArtistLike.objects.get_or_create(
        user=request.user,
        artist=artist
    )
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    
    # Обновляем предпочтения пользователя
    user_pref, created = UserPreference.objects.get_or_create(user=request.user)
    user_pref.update_preferences()
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'like_count': artist.like_count()
        })
    
    return redirect('artist_detail', pk=pk)

def painting_detail(request, pk):
    painting = get_object_or_404(Painting, pk=pk)
    is_liked = painting.is_liked_by_user(request.user) if request.user.is_authenticated else False
    
    # Рекомендации для этого произведения
    recommendations = []
    if request.user.is_authenticated:
        user_pref, created = UserPreference.objects.get_or_create(user=request.user)
        recommendations = user_pref.get_recommended_paintings(limit=4)
    
    return render(request, 'gallery/painting_detail.html', {
        'painting': painting,
        'is_liked': is_liked,
        'recommendations': recommendations
    })

def artist_detail(request, pk):
    artist = get_object_or_404(Artist, pk=pk)
    paintings = Painting.objects.filter(artist=artist)
    is_liked = False
    
    if request.user.is_authenticated:
        is_liked = ArtistLike.objects.filter(user=request.user, artist=artist).exists()
    
    # Рекомендации
    recommendations = []
    if request.user.is_authenticated:
        user_pref, created = UserPreference.objects.get_or_create(user=request.user)
        recommendations = user_pref.get_recommended_artists(limit=4)
    
    return render(request, 'gallery/artist_detail.html', {
        'artist': artist,
        'paintings': paintings,
        'is_liked': is_liked,
        'recommendations': recommendations
    })


def artist_list(request):
    artists = Artist.objects.all().order_by('last_name', 'first_name')
    
    # Добавляем информацию о лайках для текущего пользователя
    for artist in artists:
        if request.user.is_authenticated:
            artist.is_liked = ArtistLike.objects.filter(user=request.user, artist=artist).exists()
        else:
            artist.is_liked = False
    
    # Рекомендации
    recommendations = []
    if request.user.is_authenticated:
        user_pref, created = UserPreference.objects.get_or_create(user=request.user)
        recommendations = user_pref.get_recommended_artists(limit=3)
    
    return render(request, 'gallery/artist_list.html', {
        'artists': artists,
        'recommendations': recommendations
    })

def home(request):
    # Классические картины (живописцы) - БОЛЬШЕ КАРТИН
    classical_paintings = Painting.objects.filter(
        art_type='classical'
    ).order_by('-id')[:10]  # Увеличили до 10, чтобы карусель работала
    
    # Современные картины - БОЛЬШЕ КАРТИН
    modern_paintings = Painting.objects.filter(
        art_type__in=['modern', 'digital']
    ).order_by('-id')[:10]  # Увеличили до 10
    
    artists = Artist.objects.all()[:8]
    
    # Рекомендации для залогиненных пользователей
    recommendations = []
    if request.user.is_authenticated:
        user_pref, created = UserPreference.objects.get_or_create(user=request.user)
        recommendations = user_pref.get_recommended_paintings(limit=6)
    
    return render(request, 'gallery/home.html', {
        'classical_paintings': classical_paintings,
        'modern_paintings': modern_paintings,
        'artists': artists,
        'recommendations': recommendations
    })

def painting_list(request):
    art_type = request.GET.get('type', '')
    
    if art_type:
        paintings = Painting.objects.filter(art_type=art_type)
    else:
        paintings = Painting.objects.all()
    
    return render(request, 'gallery/painting_list.html', {
        'paintings': paintings,
        'selected_type': art_type
    })

def painting_detail(request, pk):
    painting = get_object_or_404(Painting, pk=pk)
    return render(request, 'gallery/painting_detail.html', {'painting': painting})

def artist_list(request):
    artists = Artist.objects.all().order_by('last_name', 'first_name')
    return render(request, 'gallery/artist_list.html', {'artists': artists})

def artist_detail(request, pk):
    artist = get_object_or_404(Artist, pk=pk)
    paintings = Painting.objects.filter(artist=artist)
    return render(request, 'gallery/artist_detail.html', {
        'artist': artist,
        'paintings': paintings
    })

def genre_list(request):
    genres = Genre.objects.all().order_by('name')
    return render(request, 'gallery/genre_list.html', {'genres': genres})

def genre_detail(request, pk):
    genre = get_object_or_404(Genre, pk=pk)
    paintings = Painting.objects.filter(genres=genre)
    return render(request, 'gallery/genre_detail.html', {
        'genre': genre,
        'paintings': paintings
    })