from django.urls import path
from . import views

app_name = 'book'

urlpatterns = [
    path('', views.home, name='home'),
    path('list/', views.book_list, name='list'),
    path('rate/', views.book_rate, name='rate'),
    path('review/', views.review, name='review'),
    path('<slug:slug>/', views.book_detail, name='detail'),
]
