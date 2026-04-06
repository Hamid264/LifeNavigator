# game/urls.py

from django.urls import path
from . import views

app_name = 'learn_english_with_game'

urlpatterns = [
    path('start_game/', views.start_game, name='start_game'),
    path('play/', views.play, name='play'),
    path('game-over/', views.game_over, name='game_over'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
]