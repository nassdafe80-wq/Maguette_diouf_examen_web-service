from rest_framework import serializers
from .models import Auteur, Livre, Tag, Emprunt, ProfilLecteur


class AuteurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Auteur
        fields = '__all__'
        read_only_fields = ['id', 'date_creation']


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'nom']


class LivreSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        source='tags',
        write_only=True,
        required=False
    )

    class Meta:
        model = Livre
        fields = [
            'id', 'titre', 'isbn', 'annee_publication',
            'categorie', 'auteur', 'auteur_nom',
            'disponible', 'tags', 'tag_ids'
        ]
        read_only_fields = ['id']

    def get_auteur_nom(self, obj):
        return obj.auteur.nom

    def validate_isbn(self, value):
        clean = value.replace('-', '')
        if not clean.isdigit() or len(clean) != 13:
            raise serializers.ValidationError(
                "L'ISBN doit contenir exactement 13 chiffres."
            )
        return value

    def validate_annee_publication(self, value):
        if value < 1000 or value > 2025:
            raise serializers.ValidationError(
                "L'année doit être entre 1000 et 2025."
            )
        return value

    def validate(self, data):
        if data.get('categorie') == 'essai':
            auteur = data.get('auteur')
            if auteur and not auteur.biographie:
                raise serializers.ValidationError(
                    "Les essais requièrent une biographie de l'auteur."
                )
        return data


class LivreDetailSerializer(serializers.ModelSerializer):
    auteur = AuteurSerializer(read_only=True)
    auteur_id = serializers.PrimaryKeyRelatedField(
        queryset=Auteur.objects.all(),
        source='auteur',
        write_only=True
    )
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        source='tags',
        write_only=True,
        required=False
    )

    class Meta:
        model = Livre
        fields = [
            'id', 'titre', 'isbn', 'annee_publication',
            'categorie', 'auteur', 'auteur_id',
            'disponible', 'tags', 'tag_ids'
        ]


class EmpruntSerializer(serializers.ModelSerializer):
    utilisateur_nom = serializers.SerializerMethodField()
    livre_titre = serializers.SerializerMethodField()

    class Meta:
        model = Emprunt
        fields = [
            'id', 'utilisateur', 'utilisateur_nom',
            'livre', 'livre_titre',
            'date_emprunt', 'date_retour_prevue', 'rendu'
        ]
        read_only_fields = ['id', 'date_emprunt', 'utilisateur']

    def get_utilisateur_nom(self, obj):
        return obj.utilisateur.username

    def get_livre_titre(self, obj):
        return obj.livre.titre

    def validate(self, data):
        livre = data.get('livre')
        if livre and not livre.disponible:
            raise serializers.ValidationError(
                "Ce livre n'est pas disponible à l'emprunt."
            )
        return data


class ProfilSerializer(serializers.ModelSerializer):
    livres_favoris = LivreSerializer(many=True, read_only=True)
    favori_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Livre.objects.all(),
        source='livres_favoris',
        write_only=True,
        required=False
    )

    class Meta:
        model = ProfilLecteur
        fields = [
            'id', 'adresse', 'telephone', 'date_naissance',
            'livres_favoris', 'favori_ids'
        ]


class AuteurAvecLivresSerializer(serializers.ModelSerializer):
    livres = LivreSerializer(many=True, read_only=True)
    nb_livres = serializers.SerializerMethodField()

    class Meta:
        model = Auteur
        fields = ['id', 'nom', 'nationalite', 'biographie', 'nb_livres', 'livres']

    def get_nb_livres(self, obj):
        return obj.livres.count()
