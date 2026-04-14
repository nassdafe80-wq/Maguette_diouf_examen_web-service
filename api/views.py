from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Auteur, Livre, Tag, Emprunt, ProfilLecteur
from .serializers import (
    AuteurSerializer,
    LivreSerializer,
    LivreDetailSerializer,
    TagSerializer,
    EmpruntSerializer,
    ProfilSerializer
)
from .permissions import EstProprietaireOuReadOnly, EstUtilisateurOuReadOnly
from .filters import LivreFilter, EmpruntFilter
from .pagination import StandardPagination


# ───────── AUTEUR ─────────

class AuteurViewSet(viewsets.ModelViewSet):
    queryset = Auteur.objects.all()
    serializer_class = AuteurSerializer
    pagination_class = StandardPagination
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['nom', 'nationalite']
    ordering_fields = ['nom']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def livres(self, request, pk=None):
        auteur = self.get_object()
        serializer = LivreSerializer(auteur.livres.all(), many=True)
        return Response(serializer.data)


# ───────── LIVRE ─────────

class LivreViewSet(viewsets.ModelViewSet):
    queryset = Livre.objects.select_related('auteur').all()
    permission_classes = [EstProprietaireOuReadOnly]
    filterset_class = LivreFilter
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['titre', 'isbn', 'auteur__nom']
    ordering_fields = ['titre']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return LivreDetailSerializer
        return LivreSerializer

    def perform_create(self, serializer):
        serializer.save(cree_par=self.request.user)

    @action(detail=False, methods=['get'])
    def disponibles(self, request):
        livres = self.get_queryset().filter(disponible=True)
        serializer = self.get_serializer(livres, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def emprunter(self, request, pk=None):
        livre = self.get_object()
        if not livre.disponible:
            return Response({'erreur': 'Livre indisponible'}, status=400)
        livre.disponible = False
        livre.save()
        return Response({'message': 'Livre emprunté'})

    @action(detail=True, methods=['post'])
    def rendre(self, request, pk=None):
        livre = self.get_object()
        livre.disponible = True
        livre.save()
        return Response({'message': 'Livre rendu'})


# ───────── TAG ─────────

class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


# ───────── EMPRUNT ─────────

class EmpruntViewSet(viewsets.ModelViewSet):
    queryset = Emprunt.objects.all()
    serializer_class = EmpruntSerializer
    permission_classes = [IsAuthenticated, EstUtilisateurOuReadOnly]
    filterset_class = EmpruntFilter
    filter_backends = [DjangoFilterBackend, OrderingFilter]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Emprunt.objects.all()
        return Emprunt.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        livre = serializer.validated_data['livre']
        livre.disponible = False
        livre.save()
        serializer.save(utilisateur=self.request.user)

    @action(detail=True, methods=['post'])
    def retourner(self, request, pk=None):
        emprunt = self.get_object()
        emprunt.rendu = True
        emprunt.save()
        emprunt.livre.disponible = True
        emprunt.livre.save()
        return Response({'message': 'Livre retourné'})


# ───────── PROFIL ─────────

class ProfilView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfilSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profil, _ = ProfilLecteur.objects.get_or_create(
            utilisateur=self.request.user
        )
        return profil