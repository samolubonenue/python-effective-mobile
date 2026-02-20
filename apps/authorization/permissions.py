from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied, NotAuthenticated
from .models import AccessRoleRule, BusinessElement


class IsAuthenticated(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated('Authentication required.')
        return True


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated('Authentication required.')
        if not request.user.role or request.user.role.name != 'admin':
            raise PermissionDenied('Admin access required.')
        return True


class RBACPermission(permissions.BasePermission):
    element_code = None
    
    def get_action(self, request):
        method_action_map = {
            'GET': 'read',
            'HEAD': 'read',
            'OPTIONS': 'read',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        return method_action_map.get(request.method, 'read')
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated('Authentication required.')
        
        if not request.user.role:
            raise PermissionDenied('No role assigned to user.')
        
        element_code = getattr(view, 'element_code', None) or self.element_code
        if not element_code:
            raise PermissionDenied('Resource not configured.')
        
        action = self.get_action(request)
        
        try:
            rule = AccessRoleRule.objects.select_related('role', 'element').get(
                role=request.user.role,
                element__code=element_code
            )
        except AccessRoleRule.DoesNotExist:
            raise PermissionDenied('Access denied.')
        
        if action == 'read':
            if rule.read_all_permission or rule.read_permission:
                return True
        elif action == 'create':
            if rule.create_permission:
                return True
        elif action == 'update':
            if rule.update_all_permission or rule.update_permission:
                return True
        elif action == 'delete':
            if rule.delete_all_permission or rule.delete_permission:
                return True
        
        raise PermissionDenied('Access denied.')
    
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated('Authentication required.')
        
        if not request.user.role:
            raise PermissionDenied('No role assigned to user.')
        
        element_code = getattr(view, 'element_code', None) or self.element_code
        action = self.get_action(request)
        
        try:
            rule = AccessRoleRule.objects.get(
                role=request.user.role,
                element__code=element_code
            )
        except AccessRoleRule.DoesNotExist:
            raise PermissionDenied('Access denied.')
        
        is_owner = hasattr(obj, 'owner_id') and obj.owner_id == request.user.id
        
        if action == 'read':
            if rule.read_all_permission:
                return True
            if rule.read_permission and is_owner:
                return True
        elif action == 'update':
            if rule.update_all_permission:
                return True
            if rule.update_permission and is_owner:
                return True
        elif action == 'delete':
            if rule.delete_all_permission:
                return True
            if rule.delete_permission and is_owner:
                return True
        
        raise PermissionDenied('Access denied to this object.')


def check_permission(user, element_code, action, is_owner=False):
    if not user or not user.is_authenticated:
        return False, 401
    
    if not user.role:
        return False, 403
    
    try:
        rule = AccessRoleRule.objects.get(
            role=user.role,
            element__code=element_code
        )
    except AccessRoleRule.DoesNotExist:
        return False, 403
    
    if rule.has_permission(action, is_owner):
        return True, 200
    
    return False, 403
