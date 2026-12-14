from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import RegisterForm, TaskForm
from .models import Task


def home(request):
    """Landing page; redirects authenticated users to their workspace."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "core/home.html")


def register_view(request):
    """Register a new user account and sign them in."""
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Account created for {user.username}.")
            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    """Display the user's workspace with sidebar views, priority filter, and search."""
    status_filter = request.GET.get("status", "all")
    priority_filter = request.GET.get("priority", "all")
    query = request.GET.get("q", "").strip()
    today = timezone.localdate()

    user_tasks = Task.objects.filter(user=request.user)

    total_count = user_tasks.count()
    completed_count = user_tasks.filter(is_completed=True).count()
    pending_count = total_count - completed_count
    today_count = user_tasks.filter(is_completed=False, due_date=today).count()
    overdue_count = user_tasks.filter(is_completed=False, due_date__lt=today).count()
    high_count = user_tasks.filter(is_completed=False, priority=Task.Priority.HIGH).count()

    tasks = user_tasks
    if status_filter == "pending":
        tasks = tasks.filter(is_completed=False)
    elif status_filter == "today":
        tasks = tasks.filter(is_completed=False, due_date__lte=today)
    elif status_filter == "high":
        tasks = tasks.filter(is_completed=False, priority=Task.Priority.HIGH)
    elif status_filter == "completed":
        tasks = tasks.filter(is_completed=True)
    else:
        status_filter = "all"

    if priority_filter in {Task.Priority.LOW, Task.Priority.MEDIUM, Task.Priority.HIGH}:
        tasks = tasks.filter(priority=priority_filter)
    else:
        priority_filter = "all"

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))

    context = {
        "tasks": tasks,
        "status_filter": status_filter,
        "priority_filter": priority_filter,
        "query": query,
        "total_count": total_count,
        "completed_count": completed_count,
        "pending_count": pending_count,
        "today_count": today_count,
        "overdue_count": overdue_count,
        "high_count": high_count,
        "today": today,
    }
    return render(request, "core/dashboard.html", context)


@login_required
@require_POST
def task_quick_add(request):
    """Quickly add a task inline from the workspace."""
    title = request.POST.get("title", "").strip()
    priority = request.POST.get("priority", Task.Priority.MEDIUM)
    due_date = request.POST.get("due_date") or None
    if priority not in {Task.Priority.LOW, Task.Priority.MEDIUM, Task.Priority.HIGH}:
        priority = Task.Priority.MEDIUM

    if not title:
        messages.error(request, "Please enter a task title.")
        return redirect("dashboard")

    Task.objects.create(
        user=request.user,
        title=title[:200],
        priority=priority,
        due_date=due_date,
    )
    return redirect("dashboard")


@login_required
@require_POST
def task_clear_completed(request):
    """Delete all completed tasks for the current user."""
    deleted_count, _ = Task.objects.filter(user=request.user, is_completed=True).delete()
    if deleted_count:
        messages.success(request, f"Cleared {deleted_count} completed task(s).")
    return redirect("dashboard")


@login_required
def task_create(request):
    """Create a new task for the current user."""
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, "Task created.")
            return redirect("dashboard")
    else:
        form = TaskForm()

    return render(request, "core/task_form.html", {"form": form, "mode": "Create"})


@login_required
def task_update(request, pk):
    """Edit an existing task owned by the current user."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated.")
            return redirect("dashboard")
    else:
        form = TaskForm(instance=task)

    return render(request, "core/task_form.html", {"form": form, "task": task, "mode": "Edit"})


@login_required
@require_POST
def task_toggle(request, pk):
    """Toggle completion status for a task owned by the current user."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_completed = not task.is_completed
    task.save(update_fields=["is_completed", "updated_at"])
    next_url = request.POST.get("next") or "dashboard"
    return redirect(next_url)


@login_required
def task_delete(request, pk):
    """Confirm and delete a task owned by the current user."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("dashboard")
    return render(request, "core/task_confirm_delete.html", {"task": task})
