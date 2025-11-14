from django.urls import path
from . import views
from django.contrib.auth import views as auth_views # Use Django's built-in login/logout

urlpatterns = [
    # --- Homepage ---
    path('', views.home_view, name='home'),
    
    # --- Authentication ---
    path('signup/', views.signup_view, name='signup'),
    
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    
    # --- THIS IS THE MODIFIED LINE ---
    # It now points to our new function in views.py
    path('logout/', views.custom_logout_view, name='logout'),
    # --- END OF MODIFIED LINE ---
    
    # --- Core App ---
    path('submit/', views.submit_report_view, name='submit_report'),
    path('report/<int:pk>/', views.report_detail_view, name='report_detail'),
    path('info/', views.community_info_view, name='community_info'),
]