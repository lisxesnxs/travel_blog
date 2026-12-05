from django.urls import path
from . import views

urlpatterns = [
    path('', views.trip_list, name='trip_list'),
    path('quiz/', views.take_quiz, name='take_quiz'),
    path('login/', views.login_view, name='login'),
    path('create/', views.create_trip, name='create_trip'),
    path('apply/<int:trip_id>/', views.apply_trip, name='apply_trip'),
]
