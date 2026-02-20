from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.authorization.permissions import IsAuthenticated
from .serializers import UserProfileSerializer, UserUpdateSerializer


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(UserProfileSerializer(request.user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request):
        user = request.user
        user.soft_delete()
        return Response(
            {'detail': 'Account has been deactivated.'},
            status=status.HTTP_200_OK
        )
