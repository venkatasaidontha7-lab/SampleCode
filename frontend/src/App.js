import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { MapPin, Search, Star, Phone, Clock, Navigation, Filter } from 'lucide-react';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Card } from './components/ui/card';
import { Badge } from './components/ui/badge';
import { Alert, AlertDescription } from './components/ui/alert';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

function App() {
  const [location, setLocation] = useState({ latitude: null, longitude: null });
  const [address, setAddress] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [radius, setRadius] = useState(5);
  const [stores, setStores] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [locationPermission, setLocationPermission] = useState(null);

  useEffect(() => {
    fetchCategories();
    checkGeolocationSupport();
  }, []);

  const checkGeolocationSupport = () => {
    if ('geolocation' in navigator) {
      setLocationPermission('supported');
    } else {
      setLocationPermission('not_supported');
    }
  };

  const fetchCategories = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/stores/categories`);
      setCategories(response.data.categories);
    } catch (err) {
      console.error('Error fetching categories:', err);
    }
  };

  const getCurrentLocation = () => {
    setLoading(true);
    setError('');
    
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords;
        setLocation({ latitude, longitude });
        setAddress(`${latitude.toFixed(4)}, ${longitude.toFixed(4)}`);
        searchStores(latitude, longitude);
      },
      (error) => {
        setLoading(false);
        let errorMessage = 'Unable to get your location. ';
        switch (error.code) {
          case error.PERMISSION_DENIED:
            errorMessage += 'Please allow location access.';
            break;
          case error.POSITION_UNAVAILABLE:
            errorMessage += 'Location information unavailable.';
            break;
          case error.TIMEOUT:
            errorMessage += 'Location request timed out.';
            break;
          default:
            errorMessage += 'Unknown error occurred.';
        }
        setError(errorMessage);
      },
      { timeout: 10000, maximumAge: 60000 }
    );
  };

  const searchStores = async (lat, lng, category = selectedCategory, searchRadius = radius) => {
    if (!lat || !lng) {
      setError('Please provide a valid location');
      setLoading(false);
      return;
    }

    try {
      setLoading(true);
      setError('');
      
      const response = await axios.post(`${API_BASE_URL}/api/stores/search`, {
        location: { latitude: lat, longitude: lng },
        category: category,
        radius: searchRadius
      });
      
      setStores(response.data);
      
      if (response.data.length === 0) {
        setError('No stores found in your area. Try increasing the search radius.');
      }
    } catch (err) {
      setError('Error searching for stores. Please try again.');
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCategoryChange = (categoryId) => {
    setSelectedCategory(categoryId);
    if (location.latitude && location.longitude) {
      searchStores(location.latitude, location.longitude, categoryId, radius);
    }
  };

  const handleRadiusChange = (newRadius) => {
    setRadius(newRadius);
    if (location.latitude && location.longitude) {
      searchStores(location.latitude, location.longitude, selectedCategory, newRadius);
    }
  };

  const handleManualSearch = (e) => {
    e.preventDefault();
    // For demo purposes, we'll use a default location for manual address
    // In a real app, you'd geocode the address first
    if (address.trim()) {
      // Using New York coordinates as demo
      const demoLat = 40.7128;
      const demoLng = -74.0060;
      setLocation({ latitude: demoLat, longitude: demoLng });
      searchStores(demoLat, demoLng);
    }
  };

  const getCategoryIcon = (categoryId) => {
    const category = categories.find(cat => cat.id === categoryId);
    return category ? category.icon : '🏪';
  };

  const getStoreIcon = (category) => {
    const icons = {
      groceries: '🛒',
      clothing: '👗',
      electronics: '📱',
      healthcare: '🏥',
      restaurants: '🍽️'
    };
    return icons[category] || '🏪';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            🏪 Local Store Finder
          </h1>
          <p className="text-gray-600 text-lg">
            Find nearby stores for groceries, clothing, electronics and more
          </p>
        </div>

        {/* Location Input Section */}
        <Card className="p-6 mb-6 shadow-lg">
          <h2 className="text-xl font-semibold mb-4 flex items-center">
            <MapPin className="mr-2 text-blue-600" size={24} />
            Your Location
          </h2>
          
          <div className="space-y-4">
            {/* GPS Location Button */}
            <div className="flex flex-col sm:flex-row gap-4">
              <Button
                onClick={getCurrentLocation}
                disabled={loading || locationPermission === 'not_supported'}
                className="flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700"
              >
                <Navigation size={18} />
                {loading ? 'Getting Location...' : 'Use My Location'}
              </Button>
              
              {/* Manual Address Input */}
              <form onSubmit={handleManualSearch} className="flex flex-1 gap-2">
                <Input
                  type="text"
                  placeholder="Or enter your address..."
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  className="flex-1"
                />
                <Button type="submit" variant="outline" className="px-4">
                  <Search size={18} />
                </Button>
              </form>
            </div>

            {locationPermission === 'not_supported' && (
              <Alert>
                <AlertDescription>
                  Location services are not supported by your browser. Please enter your address manually.
                </AlertDescription>
              </Alert>
            )}
          </div>
        </Card>

        {/* Search Filters */}
        <Card className="p-6 mb-6 shadow-lg">
          <h2 className="text-xl font-semibold mb-4 flex items-center">
            <Filter className="mr-2 text-green-600" size={24} />
            Search Filters
          </h2>
          
          {/* Categories */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Store Category
            </label>
            <div className="flex flex-wrap gap-2">
              {categories.map((category) => (
                <button
                  key={category.id}
                  onClick={() => handleCategoryChange(category.id)}
                  className={`px-4 py-2 rounded-full text-sm font-medium transition-all ${
                    selectedCategory === category.id
                      ? 'bg-blue-600 text-white shadow-lg'
                      : 'bg-white text-gray-700 hover:bg-gray-100 border'
                  }`}
                >
                  <span className="mr-1">{category.icon}</span>
                  {category.name}
                </button>
              ))}
            </div>
          </div>

          {/* Radius Slider */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search Radius: {radius} km
            </label>
            <input
              type="range"
              min="1"
              max="20"
              value={radius}
              onChange={(e) => handleRadiusChange(parseInt(e.target.value))}
              className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer slider"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>1 km</span>
              <span>20 km</span>
            </div>
          </div>
        </Card>

        {/* Error Message */}
        {error && (
          <Alert className="mb-6 border-red-200 bg-red-50">
            <AlertDescription className="text-red-700">{error}</AlertDescription>
          </Alert>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-8">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            <p className="mt-2 text-gray-600">Searching for stores...</p>
          </div>
        )}

        {/* Store Results */}
        {stores.length > 0 && (
          <div>
            <h2 className="text-2xl font-semibold mb-4 text-gray-800">
              Found {stores.length} store{stores.length !== 1 ? 's' : ''} near you
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {stores.map((store) => (
                <Card key={store.id} className="overflow-hidden shadow-lg hover:shadow-xl transition-shadow">
                  <div className="relative">
                    <img
                      src={store.image_url}
                      alt={store.name}
                      className="w-full h-48 object-cover"
                      onError={(e) => {
                        e.target.src = `https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=500&h=300&fit=crop`;
                      }}
                    />
                    <div className="absolute top-2 left-2">
                      <Badge className="bg-white text-gray-800">
                        {getStoreIcon(store.category)} {store.category}
                      </Badge>
                    </div>
                    <div className="absolute top-2 right-2">
                      <Badge className="bg-blue-600 text-white">
                        {store.distance} km
                      </Badge>
                    </div>
                  </div>
                  
                  <div className="p-4">
                    <h3 className="text-lg font-semibold text-gray-800 mb-2">
                      {store.name}
                    </h3>
                    
                    <p className="text-gray-600 text-sm mb-3">{store.description}</p>
                    
                    <div className="space-y-2 mb-4">
                      <div className="flex items-center text-sm text-gray-600">
                        <MapPin size={14} className="mr-1" />
                        {store.address}
                      </div>
                      
                      {store.phone && (
                        <div className="flex items-center text-sm text-gray-600">
                          <Phone size={14} className="mr-1" />
                          {store.phone}
                        </div>
                      )}
                      
                      <div className="flex items-center text-sm text-gray-600">
                        <Clock size={14} className="mr-1" />
                        {store.opening_hours}
                      </div>
                      
                      <div className="flex items-center">
                        <div className="flex items-center">
                          <Star size={14} className="text-yellow-400 fill-current" />
                          <span className="ml-1 text-sm font-medium">{store.rating}</span>
                        </div>
                      </div>
                    </div>
                    
                    <Button 
                      className="w-full bg-green-600 hover:bg-green-700"
                      onClick={() => {
                        if (store.phone) {
                          window.open(`tel:${store.phone}`, '_self');
                        }
                      }}
                    >
                      <Phone size={16} className="mr-2" />
                      Call Store
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* No results and no loading */}
        {!loading && stores.length === 0 && location.latitude && (
          <div className="text-center py-8">
            <div className="text-6xl mb-4">🔍</div>
            <h3 className="text-xl font-medium text-gray-700 mb-2">No stores found</h3>
            <p className="text-gray-500">Try adjusting your search radius or category filter</p>
          </div>
        )}

        {/* Welcome State */}
        {!loading && stores.length === 0 && !location.latitude && (
          <div className="text-center py-12">
            <div className="text-8xl mb-6">📍</div>
            <h3 className="text-2xl font-medium text-gray-700 mb-4">Welcome to Local Store Finder!</h3>
            <p className="text-gray-500 text-lg mb-6">
              Get started by allowing location access or entering your address to find stores near you.
            </p>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 max-w-2xl mx-auto">
              {categories.map((category) => (
                <div key={category.id} className="text-center p-4 bg-white rounded-lg shadow">
                  <div className="text-3xl mb-2">{category.icon}</div>
                  <div className="text-sm font-medium text-gray-700">{category.name}</div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;