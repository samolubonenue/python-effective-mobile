from django.http import JsonResponse
from apps.users.models import User
from .tokens import decode_token


class AnonymousUser:
    id = None
    is_authenticated = False
    is_anonymous = True
    role = None
    
    def __str__(self):
        return 'AnonymousUser'


class JWTAuthenticationMiddleware:
    PUBLIC_PATHS = [
        '/api/auth/register/',
        '/api/auth/login/',
        '/api/auth/refresh/',
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        request.user = AnonymousUser()
        
        auth_header = request.headers.get('Authorization', '')
        
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            payload = decode_token(token)
            
            if payload and payload.get('type') == 'access':
                user_id = payload.get('user_id')
                try:
                    user = User.objects.select_related('role').get(id=user_id, is_active=True)
                    request.user = user
                except User.DoesNotExist:
                    pass
        
        response = self.get_response(request)
        return response
