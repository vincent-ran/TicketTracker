from django.urls import path
from . import views
urlpatterns = [
    path('register/', views.register_view, name='register_user'),
    path('login/', views.login_view, name='login_user'),
    path('logout/', views.logout_view, name='logout_user'),
    path('delete-account/', views.delete_account, name='delete_user'),
    path('account-deleted/', views.account_deleted, name='account_deleted'),
]
