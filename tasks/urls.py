from django.urls import path
from tasks.views import show_task

urlpatterns = [
    path('Show-task/' , show_task)
]