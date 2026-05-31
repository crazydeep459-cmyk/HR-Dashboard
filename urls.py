from django.urls import path
from . import views

urlpatterns = [
    path('screen/', views.run_screen),
    path('results/', views.get_results),
]
