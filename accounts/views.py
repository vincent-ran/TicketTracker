from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout

# Register a new user (Create)
def register_view(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login_user')
    context = {'form': form}
    return render(request, 'accounts/register.html', context)

# Login as existing user
def login_view(request):
    form = AuthenticationForm(data=request.POST or None)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('home')
    context = {'form': form}
    return render(request, 'accounts/login.html', context)

# Logout as existing user
def logout_view(request):
    logout(request)
    return redirect('home')

# Delete as existing user (Delete)
@login_required
def delete_account(request):
    if request.method == "POST":
        user = request.user
        logout(request)
        user.delete()
        return redirect('account_deleted')

    return redirect('home')

# Display account deletion confirmation
def account_deleted(request):
    return render(request, "accounts/deleted.html")
