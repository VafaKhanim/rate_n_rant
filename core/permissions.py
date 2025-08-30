from rest_framework.permissions import BasePermission, SAFE_METHODS



class IsAdmin(BasePermission):
    """
    Yalnız 'admin' roluna sahib istifadəçilərə icazə verir.
    """
    def has_permission(self, request, view):
        # İstifadəçi qeydiyyatdan keçib və rolu 'admin' olmalıdır
        return request.user and request.user.is_authenticated and getattr(request.user, 'role', '') == 'admin'

    def has_object_permission(self, request, view, obj):
        # Obyekt səviyyəsində də eyni yoxlama
        return self.has_permission(request, view)


class IsCuratorOrReadOnly(BasePermission):
    """
    Yalnız 'curator' rolu olan istifadəçilər create/update/delete edə bilər.
    Digərləri ancaq baxa bilər.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and getattr(request.user, 'role', '') == 'curator'


class IsOwnerOrModerator(BasePermission):
    """
    Obyektin sahibi, 'moderator' və ya 'admin' roluna sahib olan istifadəçilərə icazə verir.
    """
    def has_object_permission(self, request, view, obj):
        # Oxuma icazələri (GET, HEAD, OPTIONS) həmişə verilir
        if request.method in permissions.SAFE_METHODS:
            return True

        # Obyektin sahibi olmalıdır
        if hasattr(obj, 'user') and obj.user == request.user:
            return True

        # Və ya moderator/admin roluna sahib olmalıdır
        return request.user and request.user.is_authenticated and getattr(request.user, 'role', '') in ['moderator', 'admin']


class IsModerator(BasePermission):
    """
    Yalnız 'moderator' və ya 'admin' roluna sahib olan istifadəçilərə icazə verir.
    """
    def has_permission(self, request, view):
        # İstifadəçi qeydiyyatdan keçib və rolu 'moderator' və ya 'admin' olmalıdır
        return request.user and request.user.is_authenticated and getattr(request.user, 'role', '') in ['moderator', 'admin']

    def has_object_permission(self, request, view, obj):
        # Obyekt səviyyəsində də eyni yoxlama
        return self.has_permission(request, view)


class IsOwnerOrAdminUser(BasePermission):
    """
    Obyektin sahibi və ya 'admin' roluna sahib olan istifadəçilərə icazə verir.
    Bu, CustomUser modeli üçün nəzərdə tutulub, burada 'obj' bir CustomUser instansiyasıdır.
    """
    def has_object_permission(self, request, view, obj):
        # Oxuma icazələri həmişə verilir
        if request.method in permissions.SAFE_METHODS:
            return True

        # Obyektin sahibi olmalıdır (obj burada CustomUser instansiyasıdır)
        if obj == request.user:
            return True

        # Və ya 'admin' roluna sahib olmalıdır
        return request.user and request.user.is_authenticated and getattr(request.user, 'role', '') == 'admin'


class IsOwner(BasePermission):
    """
    Yalnız obyektin sahibi olan istifadəçilərə icazə verir.
    """
    def has_object_permission(self, request, view, obj):
        # Oxuma icazələri həmişə verilir
        if request.method in permissions.SAFE_METHODS:
            return True

        # Obyektin sahibi olmalıdır
        return request.user and request.user.is_authenticated and hasattr(obj, 'user') and obj.user == request.user
