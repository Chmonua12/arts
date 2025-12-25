from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models import Count

class Genre(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название жанра")
    description = models.TextField(blank=True, verbose_name="Описание")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"

class Artist(models.Model):
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    birth_date = models.DateField(verbose_name="Дата рождения", null=True, blank=True)
    death_date = models.DateField(verbose_name="Дата смерти", null=True, blank=True)
    biography = models.TextField(verbose_name="Биография")
    country = models.CharField(max_length=100, verbose_name="Страна")
    portrait = models.ImageField(upload_to='artists/', verbose_name="Портрет", null=True, blank=True)
    
    # Соцсети (добавляем постепенно)
    instagram = models.URLField(blank=True, null=True, verbose_name="Instagram")
    artstation = models.URLField(blank=True, null=True, verbose_name="ArtStation")
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_absolute_url(self):
        return reverse('artist_detail', kwargs={'pk': self.pk})
    
    def like_count(self):
        return self.likes.count()
    
    class Meta:
        verbose_name = "Художник"
        verbose_name_plural = "Художники"
from django.db import models
from django.urls import reverse

class Painting(models.Model):
    ART_TYPES = [
        ('classical', 'Классическая живопись'),
        ('modern', 'Современное искусство'),
        ('digital', 'Цифровое искусство'),
        ('other', 'Другое'),
    ]
    
    art_type = models.CharField(
        max_length=20, 
        choices=ART_TYPES, 
        default='classical',
        verbose_name="Тип искусства"
    )
    
    title = models.CharField(max_length=200, verbose_name="Название")
    artist = models.ForeignKey('Artist', on_delete=models.CASCADE, verbose_name="Художник", related_name='paintings')
    year = models.IntegerField(verbose_name="Год создания")
    technique = models.CharField(max_length=100, verbose_name="Техника")
    dimensions = models.CharField(max_length=100, verbose_name="Размеры", blank=True)
    location = models.CharField(max_length=200, verbose_name="Местонахождение", blank=True)
    image = models.ImageField(upload_to='paintings/', verbose_name="Изображение")
    description = models.TextField(verbose_name="Описание", blank=True)
    genres = models.ManyToManyField('Genre', verbose_name="Жанры")
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('painting_detail', kwargs={'pk': self.pk})
    
    def like_count(self):
        return self.likes.count()
    
    def is_liked_by_user(self, user):
        if user.is_authenticated:
            return self.likes.filter(user=user).exists()
        return False
    
    class Meta:
        verbose_name = "Картина"
        verbose_name_plural = "Картины"


# Новая модель для лайков картин
class PaintingLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='painting_likes')
    painting = models.ForeignKey(Painting, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'painting']
        verbose_name = "Лайк картины"
        verbose_name_plural = "Лайки картин"

# Новая модель для лайков художников
class ArtistLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='artist_likes')
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'artist']
        verbose_name = "Лайки артов"
        verbose_name_plural = "Лайки художников"

# Модель для хранения предпочтений пользователя
class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    favorite_genres = models.ManyToManyField(Genre, blank=True)
    favorite_artists = models.ManyToManyField(Artist, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def update_preferences(self):
        # Обновляем предпочтения на основе лайков пользователя
        from django.db.models import Count
        
        # Любимые жанры (на основе лайков картин)
        liked_paintings = Painting.objects.filter(likes__user=self.user)
        favorite_genres = Genre.objects.filter(
            painting__in=liked_paintings
        ).annotate(
            count=Count('painting')
        ).order_by('-count')[:5]
        
        self.favorite_genres.set(favorite_genres)
        
        # Любимые художники
        favorite_artists = Artist.objects.filter(
            likes__user=self.user
        ).distinct()
        
        self.favorite_artists.set(favorite_artists)
        self.save()
    
    def get_recommended_paintings(self, limit=6):
        """Получить рекомендованные картины на основе предпочтений"""
        from django.db.models import Q
        
        if not self.favorite_genres.exists() and not self.favorite_artists.exists():
            # Если нет предпочтений, показываем популярные картины
            return Painting.objects.annotate(
                like_count=Count('likes')
            ).order_by('-like_count')[:limit]
        
        # Рекомендации на основе жанров и художников
        recommended = Painting.objects.filter(
            Q(genres__in=self.favorite_genres.all()) |
            Q(artist__in=self.favorite_artists.all())
        ).distinct().annotate(
            like_count=Count('likes')
        ).order_by('-like_count')[:limit]
        
        return recommended
    
    def get_recommended_artists(self, limit=6):
        """Получить рекомендованных художников"""
        from django.db.models import Count
        
        # Исключаем уже лайкнутых художников
        liked_artist_ids = self.favorite_artists.values_list('id', flat=True)
        
        # Рекомендуем художников с похожими жанрами
        favorite_genre_ids = self.favorite_genres.values_list('id', flat=True)
        
        recommended = Artist.objects.filter(
            paintings__genres__in=favorite_genre_ids
        ).exclude(
            id__in=liked_artist_ids
        ).distinct().annotate(
            painting_count=Count('paintings'),
            like_count=Count('likes')
        ).order_by('-like_count', '-painting_count')[:limit]
        
        return recommended