from django.urls import path
from .views import (
    UserRegistrationView, 
    UserLoginView, 
    ProfileV1View, 
    ProfileV2View
)

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    # Versioned endpoints
    path('v1/profile/', ProfileV1View.as_view(), name='profile-v1'),
    path('v2/profile/', ProfileV2View.as_view(), name='profile-v2'),
]