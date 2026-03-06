from django.urls import path
from . import views

urlpatterns = [
    path('spark-chat/', views.spark_chat, name='spark_chat'),
    path('verify/', views.verify_request, name='verify_request'),
    path('async-chat/', views.async_chat, name='async_chat'),
]