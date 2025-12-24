"""API module initialization."""
from .endpoints import router, set_rag_service
from .models import *

__all__ = ['router', 'set_rag_service']
