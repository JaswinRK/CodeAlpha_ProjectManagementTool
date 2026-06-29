from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, Task
from .forms import ProjectForm, TaskForm
from comments.models import Comment
from comments.forms import CommentForm
 
 
@login_required
def project_list(request):
    owned = Project.objects.filter(created_by=request.user)
    joined = Project.objects.filter(members=request.user)
    return render(request, 'projects/project_list.html', {
        'owned_projects': owned,
        'joined_projects': joined,
    })
 
 
@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()
            form.save_m2m()
            messages.success(request, 'Project created successfully!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/create_project.html', {'form': form, 'title': 'Create Project'})
 
 
@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_member(request.user):
        messages.error(request, 'You are not a member of this project.')
        return redirect('project_list')
 
    todo_tasks = project.tasks.filter(status='todo')
    in_progress_tasks = project.tasks.filter(status='in_progress')
    done_tasks = project.tasks.filter(status='done')
 
    return render(request, 'projects/project_detail.html', {
        'project': project,
        'todo_tasks': todo_tasks,
        'in_progress_tasks': in_progress_tasks,
        'done_tasks': done_tasks,
    })
 
 
@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.created_by != request.user:
        messages.error(request, 'Only the project owner can edit this project.')
        return redirect('project_detail', pk=pk)
 
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/create_project.html', {'form': form, 'title': 'Edit Project'})
 
 
@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.created_by != request.user:
        messages.error(request, 'Only the project owner can delete this project.')
        return redirect('project_detail', pk=pk)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted.')
        return redirect('project_list')
    return render(request, 'projects/project_confirm_delete.html', {'project': project})
 
 
@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    if not project.is_member(request.user):
        messages.error(request, 'You are not a member of this project.')
        return redirect('project_list')
 
    if request.method == 'POST':
        form = TaskForm(project, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('project_detail', pk=project_pk)
    else:
        form = TaskForm(project)
    return render(request, 'projects/task_form.html', {'form': form, 'project': project, 'title': 'Create Task'})
 
 
@login_required
def task_detail(request, project_pk, task_pk):
    project = get_object_or_404(Project, pk=project_pk)
    task = get_object_or_404(Task, pk=task_pk, project=project)
    if not project.is_member(request.user):
        messages.error(request, 'You are not a member of this project.')
        return redirect('project_list')
 
    comments = task.comments.all().order_by('created_at')
    comment_form = CommentForm()
 
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added!')
            return redirect('task_detail', project_pk=project_pk, task_pk=task_pk)
 
    return render(request, 'projects/task_detail.html', {
        'project': project,
        'task': task,
        'comments': comments,
        'comment_form': comment_form,
    })
 
 
@login_required
def task_edit(request, project_pk, task_pk):
    project = get_object_or_404(Project, pk=project_pk)
    task = get_object_or_404(Task, pk=task_pk, project=project)
    if not project.is_member(request.user):
        messages.error(request, 'Access denied.')
        return redirect('project_list')
 
    if request.method == 'POST':
        form = TaskForm(project, request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated!')
            return redirect('task_detail', project_pk=project_pk, task_pk=task_pk)
    else:
        form = TaskForm(project, instance=task)
    return render(request, 'projects/task_form.html', {'form': form, 'project': project, 'title': 'Edit Task'})
 
 
@login_required
def task_delete(request, project_pk, task_pk):
    project = get_object_or_404(Project, pk=project_pk)
    task = get_object_or_404(Task, pk=task_pk, project=project)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted.')
        return redirect('project_detail', pk=project_pk)
    return render(request, 'projects/task_confirm_delete.html', {'task': task, 'project': project})
 
 
@login_required
def task_update_status(request, project_pk, task_pk):
    """AJAX endpoint to update task status via drag-drop"""
    project = get_object_or_404(Project, pk=project_pk)
    task = get_object_or_404(Task, pk=task_pk, project=project)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['todo', 'in_progress', 'done']:
            task.status = new_status
            task.save()
    return redirect('project_detail', pk=project_pk)