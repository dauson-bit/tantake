# Frontend API Documentation - Event Management System

## Base URL
```
http://localhost:8000
```

## Authentication
The API uses JWT (JSON Web Tokens) for authentication. Include the access token in the Authorization header:
```
Authorization: Bearer <access_token>
```

---

## 📋 **NEW API ENDPOINTS**

### 1. **Categories API**

#### Get All Categories
```
GET /api/categories/
```
**Response:**
```json
[
  {
    "id": 1,
    "name": "Music"
  },
  {
    "id": 2,
    "name": "Sports"
  }
]
```

#### Create Category (Admin/Organizer)
```
POST /api/categories/
Content-Type: application/json

{
  "name": "Technology"
}
```

---

### 2. **Events API**

#### Get All Events
```
GET /api/events/
```
**Response:**
```json
[
  {
    "id": 1,
    "organizer_name": "John Doe",
    "organizer_contacts": "255123456789",
    "organizer_profile": "https://example.com/profile",
    "event_name": "Summer Music Festival",
    "event_category": 1,
    "event_description": "A great music festival...",
    "venue_name": "Central Park",
    "venue_location": "New York, NY",
    "google_map_link": "https://maps.google.com/...",
    "event_date": "2024-07-15",
    "starting_at": "10:00:00",
    "ending_at": "22:00:00",
    "photo_upload": "/media/event_photos/festival.jpg",
    "maximum_capacity": 1000,
    "is_paid": true,
    "fixed_amount": "50.00",
    "ticket_types": [
      {
        "id": 1,
        "name": "VIP",
        "price": "100.00",
        "capacity": 50
      },
      {
        "id": 2,
        "name": "General",
        "price": "50.00",
        "capacity": 950
      }
    ],
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
]
```

#### Get Single Event
```
GET /api/events/{id}/
```

#### Create Event
```
POST /api/events/
Content-Type: application/json

{
  "organizer_name": "John Doe",
  "organizer_contacts": "255123456789",
  "organizer_profile": "https://example.com/profile",
  "event_name": "Summer Music Festival",
  "event_category": 1,
  "event_description": "A great music festival...",
  "venue_name": "Central Park",
  "venue_location": "New York, NY",
  "google_map_link": "https://maps.google.com/...",
  "event_date": "2024-07-15",
  "starting_at": "10:00:00",
  "ending_at": "22:00:00",
  "photo_upload": "<file>", // FormData for file upload
  "maximum_capacity": 1000,
  "is_paid": true,
  "fixed_amount": "50.00", // Required if is_paid=true and no ticket_types
  "ticket_types": [ // Optional: use EITHER fixed_amount OR ticket_types
    {
      "name": "VIP",
      "price": "100.00",
      "capacity": 50
    }
  ]
}
```

**Important Validation Rules:**
- If `is_paid: true`:
  - Must provide **either** `fixed_amount` **OR** `ticket_types` (not both)
- If `is_paid: false`:
  - Cannot have `fixed_amount` or `ticket_types`

#### Update Event
```
PUT /api/events/{id}/
PATCH /api/events/{id}/
```

#### Delete Event
```
DELETE /api/events/{id}/
```

---

### 3. **Bookings API**

#### Get All Bookings
```
GET /api/bookings/
```
**Response:**
```json
[
  {
    "id": 1,
    "event": 1,
    "ticket_type": 1,
    "purchaser_name": "Jane Smith",
    "purchaser_email": "jane@example.com",
    "quantity": 2,
    "total_amount": "200.00",
    "created_at": "2024-01-20T14:30:00Z"
  }
]
```

#### Create Booking
```
POST /api/bookings/
Content-Type: application/json

{
  "event": 1,
  "ticket_type": 1, // Required if event has ticket_types, null if event has fixed_amount
  "purchaser_name": "Jane Smith",
  "purchaser_email": "jane@example.com",
  "quantity": 2
}
```

**Important Validation Rules:**
- For paid events with `ticket_types`: `ticket_type` is **required**
- For paid events with `fixed_amount`: `ticket_type` should be **null**
- For free events: `ticket_type` must be **null**
- `total_amount` is **automatically calculated** by the backend
- Booking will fail if:
  - Total bookings exceed event `maximum_capacity`
  - Ticket type bookings exceed ticket type `capacity`

**Response:**
```json
{
  "id": 1,
  "event": 1,
  "ticket_type": 1,
  "purchaser_name": "Jane Smith",
  "purchaser_email": "jane@example.com",
  "quantity": 2,
  "total_amount": "200.00",
  "created_at": "2024-01-20T14:30:00Z"
}
```

---

## 📊 **Data Models**

### **Category**
```typescript
interface Category {
  id: number;
  name: string;
}
```

### **TicketType**
```typescript
interface TicketType {
  id: number;
  name: string;
  price: string; // Decimal as string, e.g., "50.00"
  capacity: number;
}
```

### **EventHosting**
```typescript
interface EventHosting {
  id: number;
  organizer_name: string;
  organizer_contacts: string;
  organizer_profile?: string | null;
  event_name: string;
  event_category: number; // Category ID
  event_description: string;
  venue_name: string;
  venue_location: string;
  google_map_link?: string | null;
  event_date: string; // ISO date format: "YYYY-MM-DD"
  starting_at: string; // Time format: "HH:MM:SS"
  ending_at: string; // Time format: "HH:MM:SS"
  photo_upload?: string | null; // URL to uploaded image
  maximum_capacity: number;
  is_paid: boolean;
  fixed_amount?: string | null; // Decimal as string, e.g., "50.00"
  ticket_types?: TicketType[]; // Array of ticket types
  created_at: string; // ISO datetime
  updated_at: string; // ISO datetime
}
```

### **BookTicket**
```typescript
interface BookTicket {
  id: number;
  event: number; // Event ID
  ticket_type?: number | null; // TicketType ID (null for fixed_amount events)
  purchaser_name: string;
  purchaser_email: string;
  quantity: number;
  total_amount: string; // Automatically calculated, read-only
  created_at: string; // ISO datetime, read-only
}
```

---

## 🔄 **Frontend Implementation Examples**

### **React/TypeScript Example**

```typescript
// API Service
const API_BASE_URL = 'http://localhost:8000';

// Get all events
export const getEvents = async (): Promise<EventHosting[]> => {
  const response = await fetch(`${API_BASE_URL}/api/events/`);
  if (!response.ok) throw new Error('Failed to fetch events');
  return response.json();
};

// Get all categories
export const getCategories = async (): Promise<Category[]> => {
  const response = await fetch(`${API_BASE_URL}/api/categories/`);
  if (!response.ok) throw new Error('Failed to fetch categories');
  return response.json();
};

// Create booking
export const createBooking = async (
  bookingData: Omit<BookTicket, 'id' | 'total_amount' | 'created_at'>
): Promise<BookTicket> => {
  const response = await fetch(`${API_BASE_URL}/api/bookings/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(bookingData),
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to create booking');
  }
  
  return response.json();
};

// Create event (with file upload)
export const createEvent = async (
  eventData: FormData
): Promise<EventHosting> => {
  const response = await fetch(`${API_BASE_URL}/api/events/`, {
    method: 'POST',
    body: eventData, // FormData includes file upload
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to create event');
  }
  
  return response.json();
};
```

### **Form Handling Example (Create Event)**

```typescript
const handleCreateEvent = async (formData: {
  event_name: string;
  event_category: number;
  is_paid: boolean;
  fixed_amount?: string;
  ticket_types?: Array<{ name: string; price: string; capacity: number }>;
  photo?: File;
  // ... other fields
}) => {
  const data = new FormData();
  
  // Add text fields
  data.append('event_name', formData.event_name);
  data.append('event_category', formData.event_category.toString());
  data.append('is_paid', formData.is_paid.toString());
  
  // Conditional fields
  if (formData.is_paid) {
    if (formData.fixed_amount) {
      data.append('fixed_amount', formData.fixed_amount);
    } else if (formData.ticket_types) {
      data.append('ticket_types', JSON.stringify(formData.ticket_types));
    }
  }
  
  // Add file if present
  if (formData.photo) {
    data.append('photo_upload', formData.photo);
  }
  
  // ... add other fields
  
  try {
    const event = await createEvent(data);
    console.log('Event created:', event);
  } catch (error) {
    console.error('Error creating event:', error);
  }
};
```

---

## ⚠️ **Important Notes for Frontend Developers**

1. **File Uploads**: When creating/updating events with images, use `FormData` instead of JSON.

2. **Pricing Logic**:
   - Free events: `is_paid: false`, no `fixed_amount` or `ticket_types`
   - Paid with fixed price: `is_paid: true`, `fixed_amount` set, `ticket_types` empty/null
   - Paid with multiple ticket types: `is_paid: true`, `ticket_types` array, `fixed_amount` null

3. **Booking Validation**:
   - Check event capacity before allowing booking
   - For events with ticket types, ensure ticket type capacity is available
   - `total_amount` is calculated server-side, don't send it in requests

4. **Date/Time Formats**:
   - Dates: `"YYYY-MM-DD"` (e.g., `"2024-07-15"`)
   - Times: `"HH:MM:SS"` (e.g., `"10:00:00"`)
   - Datetimes: ISO 8601 format (e.g., `"2024-01-15T10:00:00Z"`)

5. **Error Handling**: All endpoints return standard HTTP status codes:
   - `200`: Success
   - `201`: Created
   - `400`: Bad Request (validation errors)
   - `401`: Unauthorized
   - `404`: Not Found
   - `500`: Server Error

6. **CORS**: Backend is configured to accept requests from:
   - `http://localhost:3000`
   - `http://localhost:3001`

---

## 🧪 **Testing Endpoints**

You can test these endpoints using:
- **Postman**
- **cURL**
- **Browser DevTools** (for GET requests)
- **Frontend application**

Example cURL commands:
```bash
# Get all events
curl http://localhost:8000/api/events/

# Get all categories
curl http://localhost:8000/api/categories/

# Create booking
curl -X POST http://localhost:8000/api/bookings/ \
  -H "Content-Type: application/json" \
  -d '{
    "event": 1,
    "ticket_type": 1,
    "purchaser_name": "John Doe",
    "purchaser_email": "john@example.com",
    "quantity": 2
  }'
```

---

## 📝 **Summary of Changes**

### New Endpoints Added:
- ✅ `GET /api/categories/` - List all categories
- ✅ `POST /api/categories/` - Create category
- ✅ `GET /api/events/` - List all events
- ✅ `POST /api/events/` - Create event
- ✅ `GET /api/events/{id}/` - Get single event
- ✅ `PUT /api/events/{id}/` - Update event
- ✅ `DELETE /api/events/{id}/` - Delete event
- ✅ `GET /api/bookings/` - List all bookings
- ✅ `POST /api/bookings/` - Create booking

### Key Features:
- Event management with categories
- Support for free and paid events
- Multiple ticket types per event
- Booking system with capacity management
- Image uploads for events
- Automatic price calculation for bookings

---

**Last Updated**: After admin.py configuration changes
**Backend Version**: Django REST Framework
**Authentication**: JWT Tokens


