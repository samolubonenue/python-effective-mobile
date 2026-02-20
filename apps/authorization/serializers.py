from rest_framework import serializers
from .models import Role, BusinessElement, AccessRoleRule


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'description']


class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ['id', 'code', 'name', 'description']


class AccessRoleRuleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    element_code = serializers.CharField(source='element.code', read_only=True)
    element_name = serializers.CharField(source='element.name', read_only=True)
    
    class Meta:
        model = AccessRoleRule
        fields = [
            'id', 'role', 'role_name', 'element', 'element_code', 'element_name',
            'read_permission', 'read_all_permission',
            'create_permission',
            'update_permission', 'update_all_permission',
            'delete_permission', 'delete_all_permission',
        ]


class AccessRoleRuleCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessRoleRule
        fields = [
            'role', 'element',
            'read_permission', 'read_all_permission',
            'create_permission',
            'update_permission', 'update_all_permission',
            'delete_permission', 'delete_all_permission',
        ]
    
    def validate(self, data):
        role = data.get('role') or (self.instance.role if self.instance else None)
        element = data.get('element') or (self.instance.element if self.instance else None)
        
        if not self.instance:
            if AccessRoleRule.objects.filter(role=role, element=element).exists():
                raise serializers.ValidationError('Rule for this role and element already exists.')
        
        return data


class UserAdminSerializer(serializers.Serializer):
    from apps.users.models import User
    
    id = serializers.IntegerField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    patronymic = serializers.CharField(read_only=True)
    role = RoleSerializer(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
