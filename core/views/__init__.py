from .auth import CadastroView, GoogleLoginView, LoginView, LogoutView, MeView
from .catalogo import (
    CategoriaListView,
    CategoriaProdutosView,
    ProdutoListView,
    UnidadeMedidaListView,
)
from .listas import (
    ComprarItemView,
    ComprarLoteView,
    ListaCompartilhadaView,
    ListaDetailView,
    ListaDuplicarView,
    ListaListCreateView,
)
from .perfil import PerfilView, TrocarSenhaView

__all__ = [
    "CadastroView",
    "GoogleLoginView",
    "LoginView",
    "LogoutView",
    "MeView",
    "CategoriaListView",
    "CategoriaProdutosView",
    "ProdutoListView",
    "UnidadeMedidaListView",
    "ListaListCreateView",
    "ListaDetailView",
    "ListaDuplicarView",
    "ComprarItemView",
    "ComprarLoteView",
    "ListaCompartilhadaView",
    "PerfilView",
    "TrocarSenhaView",
]
