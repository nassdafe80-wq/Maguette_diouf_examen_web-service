from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from .models import Auteur, Livre, Tag, Emprunt
import datetime


class AuteurAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user('testuser', password='pass123')
        self.admin = User.objects.create_superuser('admin', password='admin123')
        self.auteur = Auteur.objects.create(nom='Victor Hugo', nationalite='Française')

    def test_liste_auteurs_sans_authentification(self):
        response = self.client.get('/api/auteurs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_creer_auteur_authentifie(self):
        self.client.force_authenticate(user=self.user)
        data = {'nom': 'Albert Camus', 'nationalite': 'Française'}
        response = self.client.post('/api/auteurs/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Auteur.objects.count(), 2)

    def test_creer_auteur_non_authentifie(self):
        data = {'nom': 'Molière', 'nationalite': 'Française'}
        response = self.client.post('/api/auteurs/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_detail_auteur(self):
        response = self.client.get(f'/api/auteurs/{self.auteur.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nom'], 'Victor Hugo')

    def test_stats(self):
        response = self.client.get('/api/auteurs/stats/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_auteurs', response.data)


class LivreAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user('testuser', password='pass123')
        self.auteur = Auteur.objects.create(nom='Victor Hugo', nationalite='Française')
        self.livre = Livre.objects.create(
            titre='Les Misérables',
            isbn='9782070409228',
            annee_publication=1862,
            auteur=self.auteur,
            cree_par=self.user
        )

    def test_liste_livres_sans_auth(self):
        response = self.client.get('/api/livres/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_creer_livre_authentifie(self):
        self.client.force_authenticate(user=self.user)
        data = {
            'titre': 'Notre-Dame de Paris',
            'isbn': '9782070409143',
            'annee_publication': 1831,
            'auteur': self.auteur.pk
        }
        response = self.client.post('/api/livres/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_validation_isbn_invalide(self):
        self.client.force_authenticate(user=self.user)
        data = {
            'titre': 'Test',
            'isbn': 'INVALID',
            'annee_publication': 2020,
            'auteur': self.auteur.pk
        }
        response = self.client.post('/api/livres/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('isbn', response.data)

    def test_validation_annee_invalide(self):
        self.client.force_authenticate(user=self.user)
        data = {
            'titre': 'Test',
            'isbn': '9782070409143',
            'annee_publication': 3000,
            'auteur': self.auteur.pk
        }
        response = self.client.post('/api/livres/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_emprunter_livre_disponible(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/livres/{self.livre.pk}/emprunter/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.livre.refresh_from_db()
        self.assertFalse(self.livre.disponible)

    def test_emprunter_livre_non_disponible(self):
        self.livre.disponible = False
        self.livre.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/livres/{self.livre.pk}/emprunter/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_filtre_disponible(self):
        response = self.client.get('/api/livres/?disponible=true')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filtre_search(self):
        response = self.client.get('/api/livres/?search=misérables')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_permission_modifier_livre_autre_utilisateur(self):
        autre_user = User.objects.create_user('autre', password='pass123')
        self.client.force_authenticate(user=autre_user)
        response = self.client.patch(
            f'/api/livres/{self.livre.pk}/',
            {'titre': 'Hacked'},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
