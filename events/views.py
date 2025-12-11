from rest_framework import status, generics, viewsets, mixins
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
import requests
import random
from datetime import date
from .serializers import (
    RegisterUserSerializer,
    LoginSerializer,
    UserSerializer,
    CheckPhoneSerializer,
    CheckEmailSerializer,
    GoogleLoginSerializer,
    CategorySerializer,
    EventHostingSerializer,
    BookTicketSerializer,
)
from .models import RegisterUser, Category, EventHosting, BookTicket


class RegisterUserView(generics.CreateAPIView):
    """View for user registration"""
    queryset = RegisterUser.objects.all()
    serializer_class = RegisterUserSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'User registered successfully',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """View for user login"""
    serializer = LoginSerializer(data=request.data, context={'request': request})
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Login successful',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def check_phone_view(request):
    """View to check if phone number already exists"""
    serializer = CheckPhoneSerializer(data=request.data)
    
    if serializer.is_valid():
        phone_number = serializer.validated_data['phone_number']
        exists = RegisterUser.objects.filter(phone_number=phone_number).exists()
        
        return Response({
            'phone_number': phone_number,
            'available': not exists,
            'exists': exists,
            'message': 'Phone number is already taken.' if exists else 'Phone number is available.'
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def check_email_view(request):
    """View to check if email already exists"""
    serializer = CheckEmailSerializer(data=request.data)
    
    if serializer.is_valid():
        email = serializer.validated_data['email']
        exists = RegisterUser.objects.filter(email=email).exists()
        
        return Response({
            'email': email,
            'available': not exists,
            'exists': exists,
            'message': 'Email is already taken.' if exists else 'Email is available.'
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


def _verify_google_id_token(id_token: str):
    """
    Verify Google ID token using Google's tokeninfo endpoint.
    Returns payload dict if valid, otherwise raises ValueError.
    """
    resp = requests.get('https://oauth2.googleapis.com/tokeninfo', params={'id_token': id_token}, timeout=10)
    if resp.status_code != 200:
        raise ValueError('Invalid Google token')
    payload = resp.json()
    client_id = getattr(settings, 'GOOGLE_CLIENT_ID', None)
    if client_id and payload.get('aud') != client_id:
        raise ValueError('Token audience mismatch')
    return payload


def _generate_unique_phone_number():
    """Generate a pseudo phone number starting with 255 and 12 digits total."""
    while True:
        suffix = ''.join(str(random.randint(0, 9)) for _ in range(9))
        phone = f'255{suffix}'
        if not RegisterUser.objects.filter(phone_number=phone).exists():
            return phone


@api_view(['POST'])
@permission_classes([AllowAny])
def google_login_view(request):
    """
    Verify Google ID token, create user if not existing, and return JWT tokens.
    """
    serializer = GoogleLoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    id_token = serializer.validated_data['id_token']

    try:
        payload = _verify_google_id_token(id_token)
    except ValueError as exc:
        return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        return Response({'detail': 'Failed to verify Google token'}, status=status.HTTP_400_BAD_REQUEST)

    email = payload.get('email')
    name = payload.get('name') or payload.get('given_name') or payload.get('family_name') or ''

    if not email:
        return Response({'detail': 'Email not provided by Google account'}, status=status.HTTP_400_BAD_REQUEST)

    user, created = RegisterUser.objects.get_or_create(
        email=email,
        defaults={
            'phone_number': _generate_unique_phone_number(),
            'full_name': name or email,
            'birthday': date(1970, 1, 1),  # placeholder; user can update later
            'gender': 'O',  # default to 'Other'
        }
    )

    if created:
        user.set_unusable_password()
        user.save()

    refresh = RefreshToken.for_user(user)

    return Response({
        'message': 'Login successful',
        'user': UserSerializer(user).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        },
        'is_new_user': created,
        'email_verified': payload.get('email_verified') in ['true', 'True', True],
    }, status=status.HTTP_200_OK)


class CategoryViewSet(mixins.ListModelMixin,
                      mixins.CreateModelMixin,
                      viewsets.GenericViewSet):
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class EventHostingViewSet(viewsets.ModelViewSet):
    queryset = EventHosting.objects.prefetch_related('ticket_types').all().order_by('-created_at')
    serializer_class = EventHostingSerializer
    permission_classes = [AllowAny]


class BookTicketViewSet(mixins.CreateModelMixin,
                        mixins.ListModelMixin,
                        viewsets.GenericViewSet):
    queryset = BookTicket.objects.select_related('event', 'ticket_type').all().order_by('-created_at')
    serializer_class = BookTicketSerializer
    permission_classes = [AllowAny]
