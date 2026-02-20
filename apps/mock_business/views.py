from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.authorization.permissions import RBACPermission, check_permission


MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Laptop', 'price': 999.99, 'owner_id': 1},
    {'id': 2, 'name': 'Smartphone', 'price': 699.99, 'owner_id': 2},
    {'id': 3, 'name': 'Headphones', 'price': 199.99, 'owner_id': 1},
    {'id': 4, 'name': 'Tablet', 'price': 449.99, 'owner_id': 3},
]

MOCK_ORDERS = [
    {'id': 1, 'product_id': 1, 'quantity': 2, 'status': 'pending', 'owner_id': 2},
    {'id': 2, 'product_id': 2, 'quantity': 1, 'status': 'shipped', 'owner_id': 3},
    {'id': 3, 'product_id': 3, 'quantity': 3, 'status': 'delivered', 'owner_id': 1},
]

MOCK_SHOPS = [
    {'id': 1, 'name': 'Electronics Store', 'city': 'Moscow', 'owner_id': 1},
    {'id': 2, 'name': 'Mobile World', 'city': 'Saint Petersburg', 'owner_id': 2},
    {'id': 3, 'name': 'Gadget Hub', 'city': 'Kazan', 'owner_id': 3},
]


class MockBusinessView(APIView):
    element_code = None
    mock_data = []
    resource_name = 'items'
    
    def check_auth_and_permission(self, request, action, obj=None):
        if not request.user or not request.user.is_authenticated:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        is_owner = False
        if obj:
            is_owner = obj.get('owner_id') == request.user.id
        
        allowed, error_code = check_permission(
            request.user,
            self.element_code,
            action,
            is_owner
        )
        
        if not allowed:
            if error_code == 401:
                return Response(
                    {'detail': 'Authentication required.'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            return Response(
                {'detail': 'Access denied.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return None
    
    def filter_by_ownership(self, request, data, action):
        from apps.authorization.models import AccessRoleRule
        
        if not request.user.role:
            return []
        
        try:
            rule = AccessRoleRule.objects.get(
                role=request.user.role,
                element__code=self.element_code
            )
        except AccessRoleRule.DoesNotExist:
            return []
        
        if action == 'read':
            if rule.read_all_permission:
                return data
            if rule.read_permission:
                return [item for item in data if item.get('owner_id') == request.user.id]
        
        return []
    
    def get(self, request, pk=None):
        error_response = self.check_auth_and_permission(request, 'read')
        if error_response:
            return error_response
        
        if pk:
            item = next((item for item in self.mock_data if item['id'] == pk), None)
            if not item:
                return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
            
            error_response = self.check_auth_and_permission(request, 'read', item)
            if error_response:
                return error_response
            
            return Response(item)
        
        filtered_data = self.filter_by_ownership(request, self.mock_data, 'read')
        return Response({self.resource_name: filtered_data})
    
    def post(self, request):
        error_response = self.check_auth_and_permission(request, 'create')
        if error_response:
            return error_response
        
        new_id = max(item['id'] for item in self.mock_data) + 1 if self.mock_data else 1
        new_item = {
            'id': new_id,
            'owner_id': request.user.id,
            **request.data
        }
        
        return Response(
            {'detail': f'{self.resource_name[:-1].capitalize()} created.', 'item': new_item},
            status=status.HTTP_201_CREATED
        )
    
    def put(self, request, pk):
        item = next((item for item in self.mock_data if item['id'] == pk), None)
        if not item:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        error_response = self.check_auth_and_permission(request, 'update', item)
        if error_response:
            return error_response
        
        updated_item = {**item, **request.data}
        return Response({'detail': f'{self.resource_name[:-1].capitalize()} updated.', 'item': updated_item})
    
    def delete(self, request, pk):
        item = next((item for item in self.mock_data if item['id'] == pk), None)
        if not item:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        error_response = self.check_auth_and_permission(request, 'delete', item)
        if error_response:
            return error_response
        
        return Response({'detail': f'{self.resource_name[:-1].capitalize()} deleted.'}, status=status.HTTP_200_OK)


class ProductsView(MockBusinessView):
    element_code = 'products'
    mock_data = MOCK_PRODUCTS
    resource_name = 'products'


class OrdersView(MockBusinessView):
    element_code = 'orders'
    mock_data = MOCK_ORDERS
    resource_name = 'orders'


class ShopsView(MockBusinessView):
    element_code = 'shops'
    mock_data = MOCK_SHOPS
    resource_name = 'shops'
