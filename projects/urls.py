from django.urls import path
from . import views
 
urlpatterns = [
    path('', views.project_list, name='project_list'),
    path('create/', views.project_create, name='project_create'),
    path('<int:pk>/', views.project_detail, name='project_detail'),
    path('<int:pk>/edit/', views.project_edit, name='project_edit'),
    path('<int:pk>/delete/', views.project_delete, name='project_delete'),
    path('<int:project_pk>/task/create/', views.task_create, name='task_create'),
    path('<int:project_pk>/task/<int:task_pk>/', views.task_detail, name='task_detail'),
    path('<int:project_pk>/task/<int:task_pk>/edit/', views.task_edit, name='task_edit'),
    path('<int:project_pk>/task/<int:task_pk>/delete/', views.task_delete, name='task_delete'),
    path('<int:project_pk>/task/<int:task_pk>/status/', views.task_update_status, name='task_update_status'),
]
 