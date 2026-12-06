from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from complaint.models import Complaint, ComplaintHistory, CrimeCategory
from notification.models import Notification
from .forms import UserRegistrationForm, UserProfileForm

def home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    categories = CrimeCategory.objects.filter(is_active=True).order_by('name')
    return render(request, 'home.html', {'categories': categories})

def about_view(request):
    return render(request, 'about.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            Notification.objects.create(
                user=user,
                message=f"Welcome to ANTISCAM, {user.username}! Your digital defense profile has been successfully set up."
            )
            messages.success(request, f"Account created successfully. Welcome, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserRegistrationForm()
    return render(request, 'user/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') and request.user.profile.role == 'officer':
            return redirect('cyber_officer:officer_dashboard')
        elif request.user.is_staff or request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            if hasattr(user, 'profile'):
                role = user.profile.role
                if role == 'admin' or user.is_superuser or user.is_staff:
                    return redirect('admin_dashboard')
                elif role == 'officer':
                    return redirect('cyber_officer:officer_dashboard')
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'user/login.html', {'form': form})

def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')

@login_required
def dashboard_view(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
        
    user_complaints = Complaint.objects.filter(user=request.user)
    
    # Calculate stats
    total_complaints = user_complaints.count()
    pending_complaints = user_complaints.filter(status='pending').count()
    investigation_complaints = user_complaints.filter(status='under_investigation').count()
    resolved_complaints = user_complaints.filter(status='resolved').count()
    closed_complaints = user_complaints.filter(status='closed').count()
    
    # Get recent complaints and notifications
    recent_complaints = user_complaints.order_by('-created_at')[:5]
    recent_notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    context = {
        'total_complaints': total_complaints,
        'pending_complaints': pending_complaints,
        'investigation_complaints': investigation_complaints,
        'resolved_complaints': resolved_complaints,
        'closed_complaints': closed_complaints,
        'recent_complaints': recent_complaints,
        'recent_notifications': recent_notifications,
    }
    return render(request, 'user/dashboard.html', context)

@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "Error updating profile.")
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'user/profile.html', {'form': form})

@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep the user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'user/change_password.html', {'form': form})

@login_required
def officer_dashboard(request):
    return redirect('cyber_officer:officer_dashboard')

@login_required
def officer_complaint_detail(request, complaint_id):
    return redirect('cyber_officer:officer_complaint_detail', complaint_id=complaint_id)
