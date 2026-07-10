from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib import messages
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from .models import Task
from .forms import TaskForm, UserRegistrationForm, CustomPasswordChangeForm


# ─── Auth Views ────────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('task_list')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created! Welcome, {user.username}!')
            return redirect('task_list')
    else:
        form = UserRegistrationForm()
    return render(request, 'tasks/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('task_list')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect(request.GET.get('next', 'task_list'))
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'tasks/login.html', {'form': form})


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Logged out successfully.')
        return redirect('login')
    return render(request, 'tasks/logout_confirm.html')


def password_reset_view(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            users = User.objects.filter(email=email)
            if users.exists():
                for user in users:
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    token = default_token_generator.make_token(user)
                    reset_link = request.build_absolute_uri(
                        f'/password-reset-confirm/{uid}/{token}/'
                    )
                    # In production, use send_mail properly with EMAIL settings
                    # send_mail(
                    #     'Password Reset Request',
                    #     f'Click this link to reset your password:\n{reset_link}',
                    #     settings.DEFAULT_FROM_EMAIL,
                    #     [email],
                    # )
                    messages.info(request, f'[Dev mode] Reset link: {reset_link}')
            messages.success(request, 'If that email exists, a reset link has been sent.')
            return redirect('password_reset_done')
    else:
        form = PasswordResetForm()
    return render(request, 'tasks/password_reset.html', {'form': form})


def password_reset_done_view(request):
    return render(request, 'tasks/password_reset_done.html')


def password_reset_confirm_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Password reset successful. Please login.')
                return redirect('login')
        else:
            form = SetPasswordForm(user)
        for field in form.fields.values():
            field.widget.attrs['class'] = 'form-control'
        return render(request, 'tasks/password_reset_confirm.html', {'form': form})
    else:
        messages.error(request, 'Invalid or expired reset link.')
        return redirect('password_reset')


@login_required
def password_update_view(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password updated successfully!')
            return redirect('task_list')
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'tasks/password_update.html', {'form': form})


# ─── Task Views ────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    status_filter = request.GET.get('status', 'All')
    tasks = Task.objects.filter(user=request.user)
    if status_filter != 'All':
        tasks = tasks.filter(task_status=status_filter)
    context = {
        'tasks': tasks,
        'current_filter': status_filter,
        'status_choices': ['All', 'Pending', 'Completed', 'Incomplete'],
        'total_count': Task.objects.filter(user=request.user).count(),
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully.')
            return redirect('task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Create'})


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully.')
            return redirect('task_list')
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'action': 'Update', 'task': task})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted.')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})
