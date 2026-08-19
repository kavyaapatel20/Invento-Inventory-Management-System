from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role == 'Admin':
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. You do not have administrator privileges.")
        return redirect('dashboard')
    return wrapper

def staff_or_admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role in ['Admin', 'Manager', 'Staff']:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Unauthorized role.")
        return redirect('login')
    return wrapper

def manager_or_admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role in ['Admin', 'Manager']:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. You must be a Manager or Administrator.")
        return redirect('dashboard')
    return wrapper
