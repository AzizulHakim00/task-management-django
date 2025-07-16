from django.shortcuts import render
from django.http import HttpResponse
# Create your views here.

    #goes to home ...
def home(request):
    return HttpResponse("Welcome to the ftask management system") 

    #goes to contact ...
def contact(request):
    return HttpResponse("<h1 style ='color: red'>This is contact page<h1>")

    # tasks list 
def show_task(request):
    return HttpResponse("this is our task page")


def show_specific_task(request, id):
    print("id", id)
    print("id type", type(id))
    return HttpResponse(f"this is specific task_list {id}")

    # Work with database
    # Transform data
    # Data pass
    # Http response / Json Response 

