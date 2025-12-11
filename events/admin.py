from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import RegisterUser, Category, EventHosting, TicketType, BookTicket


@admin.register(RegisterUser)
class RegisterUserAdmin(BaseUserAdmin):
    """Admin configuration for custom user model"""
    list_display = ['phone_number', 'full_name', 'email', 'gender', 'birthday', 
                    'is_active', 'is_staff', 'date_joined']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'gender', 'date_joined']
    search_fields = ['phone_number', 'email', 'full_name']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'email', 'birthday', 'gender')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    readonly_fields = ('date_joined', 'last_login')
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'password1', 'password2', 'full_name', 
                      'email', 'birthday', 'gender', 'is_staff', 'is_superuser'),
        }),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Category model"""
    list_display = ['name']
    search_fields = ['name']
    ordering = ['name']


@admin.register(EventHosting)
class EventHostingAdmin(admin.ModelAdmin):
    """Admin configuration for EventHosting model"""
    list_display = ['event_name', 'organizer_name', 'event_category', 'event_date', 
                    'starting_at', 'venue_name', 'is_paid', 'maximum_capacity', 'created_at']
    list_filter = ['event_category', 'is_paid', 'event_date', 'created_at']
    search_fields = ['event_name', 'organizer_name', 'venue_name', 'venue_location']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Organizer Information', {
            'fields': ('organizer_name', 'organizer_contacts', 'organizer_profile')
        }),
        ('Event Details', {
            'fields': ('event_name', 'event_category', 'event_description', 'photo_upload')
        }),
        ('Venue Information', {
            'fields': ('venue_name', 'venue_location', 'google_map_link')
        }),
        ('Schedule', {
            'fields': ('event_date', 'starting_at', 'ending_at')
        }),
        ('Capacity & Pricing', {
            'fields': ('maximum_capacity', 'is_paid', 'fixed_amount')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    """Admin configuration for TicketType model"""
    list_display = ['name', 'event', 'price', 'capacity']
    list_filter = ['event', 'event__event_category']
    search_fields = ['name', 'event__event_name']
    ordering = ['event', 'name']
    raw_id_fields = ['event']


@admin.register(BookTicket)
class BookTicketAdmin(admin.ModelAdmin):
    """Admin configuration for BookTicket model"""
    list_display = ['purchaser_name', 'event', 'ticket_type', 'quantity', 
                    'total_amount', 'created_at']
    list_filter = ['event', 'event__event_category', 'created_at']
    search_fields = ['purchaser_name', 'purchaser_email', 'event__event_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
    raw_id_fields = ['event', 'ticket_type']
    
    fieldsets = (
        ('Booking Information', {
            'fields': ('event', 'ticket_type', 'quantity', 'total_amount')
        }),
        ('Purchaser Details', {
            'fields': ('purchaser_name', 'purchaser_email')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
