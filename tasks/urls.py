from django.urls import path

from . import views

app_name = 'tasks'
urlpatterns = [
    path('', views.index, name='index'),
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/new/', views.new, name='new'),
    path('tasks/<int:task_id>/', views.detail, name='detail'),
    path('tasks/<int:task_id>/edit/', views.edit, name='edit'),
    path('tasks/<int:task_id>/delete/', views.delete, name='delete'),
    path('tasks/<int:task_id>/toggle/', views.toggle, name='toggle'),
]
