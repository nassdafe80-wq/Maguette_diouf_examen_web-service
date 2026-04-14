from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AuteurViewSet, LivreViewSet, TagViewSet, EmpruntViewSet, ProfilView

router = DefaultRouter()
router.register(r'auteurs', AuteurViewSet)
router.register(r'livres', LivreViewSet)
router.register(r'tags', TagViewSet)
router.register(r'emprunts', EmpruntViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('profil/', ProfilView.as_view()),
]