from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views.auth import CadastroView, GoogleLoginView, LoginView, LogoutView, MeView

urlpatterns = [
    path("auth/cadastro/", CadastroView.as_view(), name="auth-cadastro"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("auth/google/", GoogleLoginView.as_view(), name="auth-google"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
]
