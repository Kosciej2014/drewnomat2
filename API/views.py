from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import User
from .serializers import UserSerializer, UserCreateSerializer, LoginSerializer, PasswordChangeSerializer


@api_view(['POST'])
def register(request):

    serializer = UserCreateSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login(request):

    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    try:
        user = User.objects.get(email=email)
        if user.check_password(password):
            if not user.is_active:
                return Response(
                    {'error': 'Konto nieaktywne'},
                    status=status.HTTP_403_FORBIDDEN
                )
            return Response({
                'message': 'Zalogowano pomyślnie',
                'user': UserSerializer(user).data
            })
        else:
            return Response(
                {'error': 'Nieprawidłowe dane logowania'},
                status=status.HTTP_401_UNAUTHORIZED
            )
    except User.DoesNotExist:
        return Response(
            {'error': 'Nieprawidłowe dane logowania'},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['GET'])
def user_list(request):

    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def user_detail(request, pk):

    try:
        user = User.objects.get(pk=pk)
        serializer = UserSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response(
            {'error': 'Użytkownik nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['PUT', 'PATCH'])
def user_update(request, pk):

    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response(
            {'error': 'Użytkownik nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = UserSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def user_delete(request, pk):

    try:
        user = User.objects.get(pk=pk)
        user.delete()
        return Response(
            {'message': 'Użytkownik usunięty'},
            status=status.HTTP_204_NO_CONTENT
        )
    except User.DoesNotExist:
        return Response(
            {'error': 'Użytkownik nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
def change_password(request, pk):

    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response(
            {'error': 'Użytkownik nie znaleziony'},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = PasswordChangeSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if not user.check_password(serializer.validated_data['old_password']):
        return Response(
            {'error': 'Nieprawidłowe stare hasło'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user.set_password(serializer.validated_data['new_password'])
    user.save()

    return Response({'message': 'Hasło zmienione pomyślnie'})