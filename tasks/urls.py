from django.urls import path
from tasks.views import show_task
from tasks.views import show_specific_task
urlpatterns = [
    path('Show-task/' , show_task),
    path('Show-task/<int:id>', show_specific_task)
]