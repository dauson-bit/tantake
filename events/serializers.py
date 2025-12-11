from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import (
    RegisterUser,
    Category,
    EventHosting,
    TicketType,
    BookTicket,
)
import re


class RegisterUserSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = RegisterUser
        fields = ['full_name', 'phone_number', 'email', 'birthday', 'gender', 
                  'password', 'confirm_password']
        extra_kwargs = {
            'full_name': {'required': True},
            'phone_number': {'required': True},
            'email': {'required': True},
            'birthday': {'required': True},
            'gender': {'required': True},
        }
    
    def validate(self, attrs):
        """Validate that passwords match"""
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        return attrs
    
    def validate_phone_number(self, value):
        """Validate phone number format and uniqueness"""
        # Remove any spaces, dashes, or special characters for validation
        cleaned_phone = re.sub(r'[^\d]', '', value)
        
        # Check if it starts with 255
        if not cleaned_phone.startswith('255'):
            raise serializers.ValidationError(
                "Phone number must start with '255'."
            )
        
        # Check if it contains exactly 12 digits
        if len(cleaned_phone) != 12:
            raise serializers.ValidationError(
                "Phone number must contain exactly 12 digits."
            )
        
        # Check if all characters are digits
        if not cleaned_phone.isdigit():
            raise serializers.ValidationError(
                "Phone number must contain only digits."
            )
        
        # Check uniqueness
        if RegisterUser.objects.filter(phone_number=cleaned_phone).exists():
            raise serializers.ValidationError("A user with this phone number already exists.")
        
        # Return cleaned phone number
        return cleaned_phone
    
    def validate_email(self, value):
        """Validate email uniqueness"""
        if RegisterUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def create(self, validated_data):
        """Create and return a new user instance"""
        validated_data.pop('confirm_password')
        user = RegisterUser.objects.create_user(
            phone_number=validated_data['phone_number'],
            password=validated_data['password'],
            full_name=validated_data['full_name'],
            email=validated_data['email'],
            birthday=validated_data['birthday'],
            gender=validated_data['gender'],
        )
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    phone_number = serializers.CharField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        # Remove any spaces, dashes, or special characters for validation
        cleaned_phone = re.sub(r'[^\d]', '', value)
        
        # Check if it starts with 255
        if not cleaned_phone.startswith('255'):
            raise serializers.ValidationError(
                "Phone number must start with '255'."
            )
        
        # Check if it contains exactly 12 digits
        if len(cleaned_phone) != 12:
            raise serializers.ValidationError(
                "Phone number must contain exactly 12 digits."
            )
        
        # Check if all characters are digits
        if not cleaned_phone.isdigit():
            raise serializers.ValidationError(
                "Phone number must contain only digits."
            )
        
        # Return cleaned phone number
        return cleaned_phone
    
    def validate(self, attrs):
        """Validate user credentials"""
        phone_number = attrs.get('phone_number')
        password = attrs.get('password')
        
        if phone_number and password:
            # Authenticate using phone_number as username
            user = authenticate(
                request=self.context.get('request'),
                username=phone_number,
                password=password
            )
            
            if not user:
                raise serializers.ValidationError(
                    'Unable to log in with provided credentials.'
                )
            
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include "phone_number" and "password".')


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user data (without sensitive information)"""
    
    class Meta:
        model = RegisterUser
        fields = ['id', 'full_name', 'phone_number', 'email', 'birthday', 'gender', 
                  'date_joined']
        read_only_fields = ['id', 'date_joined']


class CheckPhoneSerializer(serializers.Serializer):
    """Serializer for checking phone number availability"""
    phone_number = serializers.CharField(required=True)
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        # Remove any spaces, dashes, or special characters for validation
        cleaned_phone = re.sub(r'[^\d]', '', value)
        
        # Check if it starts with 255
        if not cleaned_phone.startswith('255'):
            raise serializers.ValidationError(
                "Phone number must start with '255'."
            )
        
        # Check if it contains exactly 12 digits
        if len(cleaned_phone) != 12:
            raise serializers.ValidationError(
                "Phone number must contain exactly 12 digits."
            )
        
        # Check if all characters are digits
        if not cleaned_phone.isdigit():
            raise serializers.ValidationError(
                "Phone number must contain only digits."
            )
        
        # Return cleaned phone number
        return cleaned_phone


class CheckEmailSerializer(serializers.Serializer):
    """Serializer for checking email availability"""
    email = serializers.EmailField(required=True)


class GoogleLoginSerializer(serializers.Serializer):
    """Serializer for Google OAuth login"""
    id_token = serializers.CharField(required=True, write_only=True)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']
        read_only_fields = ['id']


class TicketTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketType
        fields = ['id', 'name', 'price', 'capacity']
        read_only_fields = ['id']


class EventHostingSerializer(serializers.ModelSerializer):
    ticket_types = TicketTypeSerializer(many=True, required=False)
    event_category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())

    class Meta:
        model = EventHosting
        fields = [
            'id',
            'organizer_name',
            'organizer_contacts',
            'organizer_profile',
            'event_name',
            'event_category',
            'event_description',
            'venue_name',
            'venue_location',
            'google_map_link',
            'event_date',
            'starting_at',
            'ending_at',
            'photo_upload',
            'maximum_capacity',
            'is_paid',
            'fixed_amount',
            'ticket_types',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        is_paid = attrs.get('is_paid', False)
        fixed_amount = attrs.get('fixed_amount')
        ticket_types = self.initial_data.get('ticket_types', None)

        if is_paid:
            has_ticket_types = bool(ticket_types)
            if not has_ticket_types and fixed_amount is None:
                raise serializers.ValidationError(
                    "For paid events, provide either a fixed_amount or at least one ticket_type."
                )
            if has_ticket_types and fixed_amount is not None:
                # allow both? Usually choose one. Here enforce either/or.
                raise serializers.ValidationError(
                    "For paid events, use either fixed_amount or ticket_types, not both."
                )
        else:
            if fixed_amount:
                raise serializers.ValidationError("Free events cannot have a fixed amount.")
            if ticket_types:
                raise serializers.ValidationError("Free events cannot have ticket types.")
        return attrs

    def create(self, validated_data):
        ticket_types_data = validated_data.pop('ticket_types', [])
        event = EventHosting.objects.create(**validated_data)

        # Create nested ticket types if provided
        for tt in ticket_types_data:
            TicketType.objects.create(event=event, **tt)

        return event

    def update(self, instance, validated_data):
        ticket_types_data = validated_data.pop('ticket_types', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if ticket_types_data is not None:
            # Replace ticket types with provided list
            instance.ticket_types.all().delete()
            for tt in ticket_types_data:
                TicketType.objects.create(event=instance, **tt)

        return instance


class BookTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookTicket
        fields = [
            'id',
            'event',
            'ticket_type',
            'purchaser_name',
            'purchaser_email',
            'quantity',
            'total_amount',
            'created_at',
        ]
        read_only_fields = ['id', 'total_amount', 'created_at']

    def validate(self, attrs):
        event: EventHosting = attrs['event']
        ticket_type: TicketType | None = attrs.get('ticket_type')
        quantity = attrs['quantity']

        if event.is_paid:
            if event.fixed_amount is None and ticket_type is None:
                raise serializers.ValidationError("Ticket type is required for events without a fixed amount.")
        else:
            if ticket_type is not None:
                raise serializers.ValidationError("Free events should not include a ticket type.")

        if ticket_type and ticket_type.event_id != event.id:
            raise serializers.ValidationError("Ticket type does not belong to this event.")

        # Capacity checks
        current_booked = event.bookings.aggregate(total=serializers.Sum('quantity'))['total'] or 0
        if current_booked + quantity > event.maximum_capacity:
            raise serializers.ValidationError("Booking exceeds event maximum capacity.")

        if ticket_type:
            ticket_booked = ticket_type.bookings.aggregate(total=serializers.Sum('quantity'))['total'] or 0
            if ticket_booked + quantity > ticket_type.capacity:
                raise serializers.ValidationError("Booking exceeds ticket type capacity.")

        return attrs

    def create(self, validated_data):
        event: EventHosting = validated_data['event']
        ticket_type: TicketType | None = validated_data.get('ticket_type')
        quantity = validated_data['quantity']

        if event.is_paid:
            if ticket_type:
                price = ticket_type.price
            else:
                price = event.fixed_amount
        else:
            price = 0

        total_amount = price * quantity
        booking = BookTicket.objects.create(total_amount=total_amount, **validated_data)
        return booking

