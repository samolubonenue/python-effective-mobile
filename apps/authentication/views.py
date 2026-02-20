from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.users.models import User
from .serializers import RegisterSerializer, LoginSerializer, RefreshTokenSerializer, UserResponseSerializer
from .tokens import generate_tokens, decode_token, generate_access_token


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            tokens = generate_tokens(user.id)
            return Response({
                'user': UserResponseSerializer(user).data,
                'tokens': tokens,
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            tokens = generate_tokens(user.id)
            return Response({
                'user': UserResponseSerializer(user).data,
                'tokens': tokens,
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    def post(self, request):
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Authentication required.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return Response({'detail': 'Successfully logged out.'}, status=status.HTTP_200_OK)


class RefreshTokenView(APIView):
    def post(self, request):
        serializer = RefreshTokenSerializer(data=request.data)
        if serializer.is_valid():
            refresh_token = serializer.validated_data['refresh_token']
            payload = decode_token(refresh_token)
            
            if not payload or payload.get('type') != 'refresh':
                return Response(
                    {'detail': 'Invalid or expired refresh token.'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            user_id = payload.get('user_id')
            try:
                user = User.objects.get(id=user_id, is_active=True)
            except User.DoesNotExist:
                return Response(
                    {'detail': 'User not found or inactive.'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            access_token = generate_access_token(user.id)
            return Response({
                'access_token': access_token,
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
