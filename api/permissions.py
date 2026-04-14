from rest_framework.permissions import BasePermission, SAFE_METHODS


class EstProprietaireOuReadOnly(BasePermission):
    """
    Lecture libre pour tous.
    Modification uniquement par le créateur du livre ou un admin.
    """
    message = 'Vous devez être le propriétaire pour modifier cet objet.'

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.cree_par == request.user or request.user.is_staff


class EstUtilisateurOuReadOnly(BasePermission):
    """
    Permission pour les emprunts : seul l'utilisateur concerné peut voir/modifier.
    Les admins ont accès à tout.
    """
    message = 'Vous ne pouvez accéder qu\'à vos propres emprunts.'

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return obj.utilisateur == request.user
