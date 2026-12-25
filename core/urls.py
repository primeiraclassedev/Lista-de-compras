from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views.auth import CadastroView, GoogleLoginView, LoginView, LogoutView
from .views.catalogo import (
    CategoriaListView,
    CategoriaProdutosView,
    ProdutoListView,
    UnidadeMedidaListView,
)
from .views.listas import (
    ComprarItemView,
    ComprarLoteView,
    ListaCompartilhadaView,
    ListaDetailView,
    ListaDuplicarView,
    ListaListCreateView,
)
from .views.perfil import PerfilView, TrocarSenhaView

urlpatterns = [
    # Autenticação e perfil
    path("auth/cadastro/", CadastroView.as_view(), name="auth-cadastro"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("auth/google/", GoogleLoginView.as_view(), name="auth-google"),
    path("auth/me/", PerfilView.as_view(), name="auth-me"),
    path("auth/trocar-senha/", TrocarSenhaView.as_view(), name="auth-trocar-senha"),
    # Catálogo (montar a lista por categoria)
    path("categorias/", CategoriaListView.as_view(), name="categorias"),
    path(
        "categorias/<int:pk>/produtos/",
        CategoriaProdutosView.as_view(),
        name="categoria-produtos",
    ),
    path("produtos/", ProdutoListView.as_view(), name="produtos"),
    path("unidades-medida/", UnidadeMedidaListView.as_view(), name="unidades-medida"),
    # Listas de compras
    path("listas/", ListaListCreateView.as_view(), name="listas"),
    path(
        "listas/compartilhada/<uuid:token>/",
        ListaCompartilhadaView.as_view(),
        name="lista-compartilhada",
    ),
    path("listas/<uuid:pk>/", ListaDetailView.as_view(), name="lista-detalhe"),
    path("listas/<uuid:pk>/duplicar/", ListaDuplicarView.as_view(), name="lista-duplicar"),
    path("listas/<uuid:pk>/comprar/", ComprarLoteView.as_view(), name="lista-comprar-lote"),
    path(
        "listas/<uuid:pk>/itens/<int:item_id>/comprar/",
        ComprarItemView.as_view(),
        name="lista-comprar-item",
    ),
]
