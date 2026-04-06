from django.urls import path, include
from . import views

app_name = 'posting'

urlpatterns = [
    path('', views.post_list, name='post_list'),  # Home page showing all posts
    path('add_post/', views.add_post, name='add_post'),
    path('delete/<int:pk>/', views.delete_post, name='delete_post'),
    path('edit/<int:pk>/', views.edit_post, name='edit_post'),
    path('detail/<int:pk>', views.detail_post, name='detail'),
    path('edit_comment/<int:pk>', views.edit_comment, name='edit_comment'),
    path('delete_comment/<int:pk>', views.delete_comment, name='delete_comment'),
]