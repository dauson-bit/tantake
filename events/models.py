from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class CustomUserManager(BaseUserManager):
    """Custom user manager where phone_number is the unique identifier"""
    
    def create_user(self, phone_number, password=None, **extra_fields):
        """Create and save a regular user with phone_number"""
        if not phone_number:
            raise ValueError('The phone_number field must be set')
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        """Create and save a superuser with phone_number"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(phone_number, password, **extra_fields)


class RegisterUser(AbstractBaseUser, PermissionsMixin):
    """Custom user model with phone_number as username"""
    
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    birthday = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['full_name', 'email', 'birthday', 'gender']
    
    objects = CustomUserManager()
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.full_name} ({self.phone_number})"


class Category(models.Model):
    """Event category."""
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class EventHosting(models.Model):
    """Model representing an event hosted by an organizer."""

    organizer_name = models.CharField(max_length=255)
    organizer_contacts = models.CharField(max_length=255, help_text="Phone or email for organizer contact.")
    organizer_profile = models.URLField(blank=True, null=True, help_text="Link to organizer profile or website.")

    event_name = models.CharField(max_length=255)
    event_category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="events")
    event_description = models.TextField()

    venue_name = models.CharField(max_length=255)
    venue_location = models.CharField(max_length=255)
    google_map_link = models.URLField(blank=True, null=True)

    event_date = models.DateField()
    starting_at = models.TimeField()
    ending_at = models.TimeField()

    photo_upload = models.ImageField(upload_to="event_photos/", blank=True, null=True)
    maximum_capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    is_paid = models.BooleanField(default=False)
    fixed_amount = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Required when event is paid and no ticket types are provided."
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.event_name


class TicketType(models.Model):
    """Ticket types for events (used when event is paid with multiple ticket options)."""
    event = models.ForeignKey(EventHosting, on_delete=models.CASCADE, related_name="ticket_types")
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        unique_together = ("event", "name")

    def __str__(self):
        return f"{self.name} - {self.event.event_name}"


class BookTicket(models.Model):
    """Bookings for tickets; supports fixed amount events or ticket types."""
    event = models.ForeignKey(EventHosting, on_delete=models.CASCADE, related_name="bookings")
    ticket_type = models.ForeignKey(TicketType, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    purchaser_name = models.CharField(max_length=255)
    purchaser_email = models.EmailField()
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.purchaser_name} - {self.event.event_name}"
