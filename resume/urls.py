from django.urls import path
from . import views

app_name = 'resume'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('create_profile/', views.create_profile, name='create_profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('add_education/', views.add_education, name='add_education'),
    path('edit_education/<int:id>/', views.edit_education, name='edit_education'),
    path('add_experience/', views.add_experience, name='add_experience'),
    path('edit_experience/<int:id>/', views.edit_experience, name='edit_experience'),
    path('add_skill/', views.add_skill, name='add_skill'),
    path('edit_skill/<int:id>/', views.edit_skill, name='edit_skill'),
    path('delete_education/<int:id>/', views.delete_education,name='delete_education'),
    path('delete_experience/<int:id>/', views.delete_experience,name='delete_experience'),
    path('delete_skill/<int:id>/', views.delete_skill, name='delete_skill'),
    path('add_other/', views.add_other, name='add_other'),
    path('edit_other/<int:id>/', views.edit_other, name='edit_other'),
    path('delete_other/<int:id>/', views.delete_other, name='delete_other'),
    path('download/pdf/', views.download_pdf, name='download_pdf'),
    path('download/docx/', views.download_docx, name='download_docx'),
    path('profile/<int:user_id>/', views.profile_view, name='profile'),
    path('download_europass/', views.download_europass_final_spacing, name='download_europass'),
    path('download_europass_pdf/', views.download_europass_pdf, name='download_europass_pdf'),
]

