from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import math
import uuid

app = FastAPI(title="Local Store Finder API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class Location(BaseModel):
    latitude: float
    longitude: float

class SearchRequest(BaseModel):
    location: Location
    category: str
    radius: float = 5.0  # kilometers

class Store(BaseModel):
    id: str
    name: str
    address: str
    category: str
    rating: float
    phone: Optional[str] = None
    distance: float
    image_url: str
    opening_hours: str
    description: str

# Mock store data - in real app, this would come from Google Places API
MOCK_STORES = [
    # Grocery Stores
    {
        "id": str(uuid.uuid4()),
        "name": "Fresh Market Central",
        "address": "123 Market Street, Downtown",
        "category": "groceries",
        "rating": 4.5,
        "phone": "+1-234-567-8901",
        "lat": 40.7128,
        "lng": -74.0060,
        "image_url": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sun: 6:00 AM - 10:00 PM",
        "description": "Fresh produce, organic foods, and daily essentials"
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Organic Valley Foods",
        "address": "456 Green Avenue, Midtown",
        "category": "groceries", 
        "rating": 4.8,
        "phone": "+1-234-567-8902",
        "lat": 40.7589,
        "lng": -73.9851,
        "image_url": "https://images.unsplash.com/photo-1583258292688-d0213dc5a3a8?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sun: 7:00 AM - 9:00 PM",
        "description": "Premium organic groceries and health foods"
    },
    {
        "id": str(uuid.uuid4()),
        "name": "SuperMart Plus",
        "address": "789 Commerce Blvd, Shopping District",
        "category": "groceries",
        "rating": 4.2,
        "phone": "+1-234-567-8903",
        "lat": 40.7282,
        "lng": -74.0776,
        "image_url": "https://images.unsplash.com/photo-1604719312566-8912e9227c6a?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sun: 24 Hours",
        "description": "Large supermarket with everything you need"
    },
    
    # Clothing Stores
    {
        "id": str(uuid.uuid4()),
        "name": "Fashion Forward",
        "address": "101 Style Street, Fashion District",
        "category": "clothing",
        "rating": 4.7,
        "phone": "+1-234-567-8904",
        "lat": 40.7505,
        "lng": -73.9934,
        "image_url": "https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sat: 10:00 AM - 8:00 PM, Sun: 12:00 PM - 6:00 PM",
        "description": "Trendy dresses, casual wear, and accessories"
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Elegant Dresses",
        "address": "202 Fashion Avenue, Downtown",
        "category": "clothing",
        "rating": 4.9,
        "phone": "+1-234-567-8905",
        "lat": 40.7412,
        "lng": -74.0058,
        "image_url": "https://images.unsplash.com/photo-1469334031218-e382a71b716b?w=500&h=300&fit=crop",
        "opening_hours": "Tue-Sun: 11:00 AM - 7:00 PM",
        "description": "Designer dresses for all occasions"
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Urban Apparel",
        "address": "303 Trendy Lane, Hip District",
        "category": "clothing",
        "rating": 4.4,
        "phone": "+1-234-567-8906",
        "lat": 40.7282,
        "lng": -73.9942,
        "image_url": "https://images.unsplash.com/photo-1472851294608-062f824d29cc?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sun: 10:00 AM - 9:00 PM",
        "description": "Modern streetwear and casual clothing"
    },
    
    # Electronics Stores
    {
        "id": str(uuid.uuid4()),
        "name": "TechHub Electronics",
        "address": "404 Digital Drive, Tech Center",
        "category": "electronics",
        "rating": 4.6,
        "phone": "+1-234-567-8907",
        "lat": 40.7614,
        "lng": -73.9776,
        "image_url": "https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sat: 9:00 AM - 9:00 PM, Sun: 10:00 AM - 7:00 PM",
        "description": "Latest smartphones, laptops, and gadgets"
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Digital World",
        "address": "505 Innovation Street, Business District",
        "category": "electronics",
        "rating": 4.3,
        "phone": "+1-234-567-8908",
        "lat": 40.7549,
        "lng": -73.9840,
        "image_url": "https://images.unsplash.com/photo-1498049794561-7780e7231661?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Fri: 9:00 AM - 8:00 PM, Sat-Sun: 10:00 AM - 6:00 PM",
        "description": "Computer hardware, software, and tech accessories"
    },
    
    # Healthcare/Pharmacy
    {
        "id": str(uuid.uuid4()),
        "name": "HealthCare Pharmacy",
        "address": "606 Wellness Way, Medical Center",
        "category": "healthcare",
        "rating": 4.8,
        "phone": "+1-234-567-8909",
        "lat": 40.7365,
        "lng": -74.0064,
        "image_url": "https://images.unsplash.com/photo-1576091160399-112ba8d25d1f?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sun: 8:00 AM - 10:00 PM",
        "description": "Full-service pharmacy and health products"
    },
    
    # Restaurants
    {
        "id": str(uuid.uuid4()),
        "name": "Delicious Bistro",
        "address": "707 Food Court, Dining District",
        "category": "restaurants",
        "rating": 4.5,
        "phone": "+1-234-567-8910",
        "lat": 40.7420,
        "lng": -73.9890,
        "image_url": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=500&h=300&fit=crop",
        "opening_hours": "Mon-Sun: 11:00 AM - 10:00 PM",
        "description": "Fine dining with international cuisine"
    }
]

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in kilometers using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "Local Store Finder API"}

@app.post("/api/stores/search", response_model=List[Store])
async def search_stores(request: SearchRequest):
    """Search for stores near the given location"""
    try:
        user_lat = request.location.latitude
        user_lng = request.location.longitude
        category = request.category.lower()
        radius_km = request.radius
        
        # Filter and calculate distances
        nearby_stores = []
        
        for store_data in MOCK_STORES:
            # Filter by category (if not "all")
            if category != "all" and store_data["category"] != category:
                continue
                
            # Calculate distance
            distance = calculate_distance(
                user_lat, user_lng,
                store_data["lat"], store_data["lng"]
            )
            
            # Filter by radius
            if distance <= radius_km:
                store = Store(
                    id=store_data["id"],
                    name=store_data["name"],
                    address=store_data["address"],
                    category=store_data["category"],
                    rating=store_data["rating"],
                    phone=store_data.get("phone"),
                    distance=round(distance, 2),
                    image_url=store_data["image_url"],
                    opening_hours=store_data["opening_hours"],
                    description=store_data["description"]
                )
                nearby_stores.append(store)
        
        # Sort by distance
        nearby_stores.sort(key=lambda x: x.distance)
        
        return nearby_stores[:20]  # Limit to 20 results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching stores: {str(e)}")

@app.get("/api/stores/categories")
async def get_categories():
    """Get available store categories"""
    return {
        "categories": [
            {"id": "all", "name": "All Stores", "icon": "🏪"},
            {"id": "groceries", "name": "Groceries", "icon": "🛒"},
            {"id": "clothing", "name": "Clothing & Dresses", "icon": "👗"},
            {"id": "electronics", "name": "Electronics", "icon": "📱"},
            {"id": "healthcare", "name": "Healthcare & Pharmacy", "icon": "🏥"},
            {"id": "restaurants", "name": "Restaurants", "icon": "🍽️"}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)