from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('paintings/', views.painting_list, name='painting_list'),
    path('paintings/<int:pk>/', views.painting_detail, name='painting_detail'),
    path('artists/', views.artist_list, name='artist_list'),
    path('artists/<int:pk>/', views.artist_detail, name='artist_detail'),
    path('genres/', views.genre_list, name='genre_list'),
    path('genres/<int:pk>/', views.genre_detail, name='genre_detail'),
    
    # Новые URL для лайков
    path('painting/<int:pk>/like/', views.like_painting, name='like_painting'),
    path('artist/<int:pk>/like/', views.like_artist, name='like_artist'),
]