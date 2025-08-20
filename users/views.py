from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from .serializers import (
    UserRegistrationSerializer, 
    ProfileV1Serializer, 
    ProfileV2Serializer, 
    UserUpdateSerializer
)
from .models import CustomUser

class MyRateThrottle(UserRateThrottle):
    rate = '5/min'

class UserRegistrationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({'token': token.key})
        return Response({'error': 'Invalid Credentials'}, status=status.HTTP_400_BAD_REQUEST)

class ProfileV1View(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [MyRateThrottle]

    def get(self, request):
        serializer = ProfileV1Serializer(request.user)
        return Response(serializer.data)

class ProfileV2View(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [MyRateThrottle]

    def get(self, request):
        serializer = ProfileV2Serializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        request.user.delete()
        return Response({'message': 'Profile deleted'}, status=status.HTTP_204_NO_CONTENT)