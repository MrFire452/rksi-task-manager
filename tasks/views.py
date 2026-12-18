from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from django.db.models import Case, F, When
from django.utils import timezone

from .forms import TaskForm
from .models import Task


def index(request):
    if request.user.is_authenticated:
        return redirect('tasks:task_list')
    return render(request, 'index.html')


def own_task(request, task_id):
    return get_object_or_404(Task, pk=task_id, owner=request.user)


@login_required
def task_list(request):
    filters = {'all': 'Все', 'active': 'В работе', 'late': 'Просроченные', 'done': 'Выполненные'}
    status = request.GET.get('status', 'all')
    items = Task.objects.filter(owner=request.user)
    if status == 'active':
        items = items.filter(completed=False)
    elif status == 'late':
        items = items.filter(completed=False, due_date__lt=timezone.now())
    elif status == 'done':
        items = items.filter(completed=True)
    else:
        status = 'all'
    rank = Case(When(priority='high', then=0), When(priority='normal', then=1), default=2)
    items = items.order_by('completed', rank, F('due_date').asc(nulls_last=True), '-pk')
    return render(request, 'tasks.html', {'items': items, 'filters': filters, 'status': status})


def task_form(request, task=None):
    form = TaskForm(request.POST if request.method == 'POST' else None, instance=task)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        item.owner = request.user
        item.save()
        messages.success(request, 'Задача сохранена.')
        return redirect('tasks:task_list')
    return render(request, 'form.html', {
        'form': form, 'heading': 'Изменить задачу' if task else 'Новая задача', 'back': '/tasks/',
    })


@login_required
def new(request):
    return task_form(request)


@login_required
def edit(request, task_id):
    return task_form(request, own_task(request, task_id))


@login_required
def detail(request, task_id):
    return render(request, 'detail.html', {'task': own_task(request, task_id)})


@login_required
@require_POST
def toggle(request, task_id):
    item = own_task(request, task_id)
    item.completed = not item.completed
    item.save(update_fields=['completed'])
    return redirect('tasks:task_list')


@login_required
@require_http_methods(['GET', 'POST'])
def delete(request, task_id):
    item = own_task(request, task_id)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Задача удалена.')
        return redirect('tasks:task_list')
    return render(request, 'delete.html', {'object': item, 'back': '/tasks/', 'heading': 'Удалить задачу?'})
