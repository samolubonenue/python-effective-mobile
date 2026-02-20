from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Role, BusinessElement, AccessRoleRule
from .serializers import (
    RoleSerializer, BusinessElementSerializer,
    AccessRoleRuleSerializer, AccessRoleRuleCreateUpdateSerializer,
    UserAdminSerializer
)
from .permissions import IsAdmin
from apps.users.models import User


class RoleListCreateView(APIView):
    permission_classes = [IsAdmin]
    
    def get(self, request):
        roles = Role.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = RoleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RoleDetailView(APIView):
    permission_classes = [IsAdmin]
    
    def get_object(self, pk):
        try:
            return Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return None
    
    def get(self, request, pk):
        role = self.get_object(pk)
        if not role:
            return Response({'detail': 'Role not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = RoleSerializer(role)
        return Response(serializer.data)
    
    def put(self, request, pk):
        role = self.get_object(pk)
        if not role:
            return Response({'detail': 'Role not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = RoleSerializer(role, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        role = self.get_object(pk)
        if not role:
            return Response({'detail': 'Role not found.'}, status=status.HTTP_404_NOT_FOUND)
        role.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BusinessElementListView(APIView):
    permission_classes = [IsAdmin]
    
    def get(self, request):
        elements = BusinessElement.objects.all()
        serializer = BusinessElementSerializer(elements, many=True)
        return Response(serializer.data)


class AccessRuleListCreateView(APIView):
    permission_classes = [IsAdmin]
    
    def get(self, request):
        rules = AccessRoleRule.objects.select_related('role', 'element').all()
        
        role_id = request.query_params.get('role')
        element_id = request.query_params.get('element')
        
        if role_id:
            rules = rules.filter(role_id=role_id)
        if element_id:
            rules = rules.filter(element_id=element_id)
        
        serializer = AccessRoleRuleSerializer(rules, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = AccessRoleRuleCreateUpdateSerializer(data=request.data)
        if serializer.is_valid():
            rule = serializer.save()
            return Response(
                AccessRoleRuleSerializer(rule).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AccessRuleDetailView(APIView):
    permission_classes = [IsAdmin]
    
    def get_object(self, pk):
        try:
            return AccessRoleRule.objects.select_related('role', 'element').get(pk=pk)
        except AccessRoleRule.DoesNotExist:
            return None
    
    def get(self, request, pk):
        rule = self.get_object(pk)
        if not rule:
            return Response({'detail': 'Rule not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = AccessRoleRuleSerializer(rule)
        return Response(serializer.data)
    
    def put(self, request, pk):
        rule = self.get_object(pk)
        if not rule:
            return Response({'detail': 'Rule not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = AccessRoleRuleCreateUpdateSerializer(rule, data=request.data, partial=True)
        if serializer.is_valid():
            rule = serializer.save()
            return Response(AccessRoleRuleSerializer(rule).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        rule = self.get_object(pk)
        if not rule:
            return Response({'detail': 'Rule not found.'}, status=status.HTTP_404_NOT_FOUND)
        rule.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserListView(APIView):
    permission_classes = [IsAdmin]
    
    def get(self, request):
        users = User.objects.select_related('role').all()
        
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            users = users.filter(is_active=is_active.lower() == 'true')
        
        role_id = request.query_params.get('role')
        if role_id:
            users = users.filter(role_id=role_id)
        
        serializer = UserAdminSerializer(users, many=True)
        return Response(serializer.data)
