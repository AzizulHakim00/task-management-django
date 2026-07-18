from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Case, Count, IntegerField, Q, When
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import TaskForm
from .models import Task


def home(request):
    if request.user.is_authenticated:
        return redirect("tasks:dashboard")
    return render(request, "landing.html")


def health(_request):
    return JsonResponse({"status": "ok"})


@login_required
def dashboard(request):
    tasks = Task.objects.filter(owner=request.user)
    totals = tasks.aggregate(
        total=Count("id"),
        todo=Count("id", filter=Q(status=Task.Status.TODO)),
        in_progress=Count("id", filter=Q(status=Task.Status.IN_PROGRESS)),
        done=Count("id", filter=Q(status=Task.Status.DONE)),
    )

    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    priority = request.GET.get("priority", "").strip()

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if status in Task.Status.values:
        tasks = tasks.filter(status=status)
    if priority in Task.Priority.values:
        tasks = tasks.filter(priority=priority)

    tasks = tasks.annotate(
        status_order=Case(
            When(status=Task.Status.IN_PROGRESS, then=0),
            When(status=Task.Status.TODO, then=1),
            default=2,
            output_field=IntegerField(),
        )
    ).order_by("status_order", "due_date", "-created_at")

    paginator = Paginator(tasks, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "tasks/dashboard.html",
        {
            "page_obj": page_obj,
            "totals": totals,
            "query": query,
            "selected_status": status,
            "selected_priority": priority,
            "status_choices": Task.Status.choices,
            "priority_choices": Task.Priority.choices,
        },
    )


@login_required
def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        task = form.save(commit=False)
        task.owner = request.user
        task.save()
        messages.success(request, "Task created successfully.")
        return redirect("tasks:dashboard")
    return render(request, "tasks/task_form.html", {"form": form, "mode": "create"})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Task updated successfully.")
        return redirect("tasks:dashboard")
    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task, "mode": "edit"},
    )


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("tasks:dashboard")
    return render(request, "tasks/task_confirm_delete.html", {"task": task})


@login_required
@require_POST
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.status = (
        Task.Status.TODO if task.status == Task.Status.DONE else Task.Status.DONE
    )
    task.save(update_fields=["status", "completed_at", "updated_at"])
    messages.success(
        request,
        "Task reopened." if task.status == Task.Status.TODO else "Task completed — nice work!",
    )
    return redirect(request.POST.get("next") or "tasks:dashboard")


def not_found(request, exception):
    return render(request, "404.html", status=404)
