from .categoria import CategoriaAdmin
from .produto import ProdutoAdmin
from .usuarios import UsuarioAdmin
from .itemlista import ItemListaAdmin
from .listacompras import ListaComprasAdmin
from .unidademedida import UnidadeMedidaAdmin
from .itemlistainline import ItemListaInline

__all__ = [
    "CategoriaAdmin",
    "ProdutoAdmin",
    "UsuarioAdmin",
    "ItemListaAdmin",  
    "ListaComprasAdmin",
    "UnidadeMedidaAdmin",
]