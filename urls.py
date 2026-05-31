from django.urls import path
from . import views

urlpatterns = [
    path('jobs/', views.job_list),
    path('jobs/<int:pk>/', views.job_detail),
    path('jobs/create/', views.job_create),
]
