# KNN-Based Location Features Documentation

## Overview

The Food Waste Management Platform now includes advanced **Machine Learning-based location features** using **K-Nearest Neighbors (KNN)** algorithms to help recipients find nearby food donations efficiently.

---

## 🎯 Key Features

### 1. **KNN-Powered Nearby Search**
- Uses scikit-learn's `NearestNeighbors` with **Ball Tree** algorithm
- Haversine metric for accurate geospatial distance calculations
- Finds K nearest food donations sorted by distance

### 2. **Smart Recommendations with Multi-Feature KNN**
- Combines multiple features: distance, urgency, quantity, food type
- Uses Euclidean distance on standardized features
- Provides match scores for personalized recommendations

### 3. **DBSCAN Clustering**
- Identifies food donation hotspots
- Groups nearby donations into clusters
- Helps visualize distribution patterns

### 4. **Client-Side Distance Sorting**
- Real-time sorting without server calls
- Shows all food listings with nearby items first
- Color-coded distance badges (green: <5km, yellow: 5-15km, gray: >15km)

---

## 🧠 ML Algorithms Implemented

### A. K-Nearest Neighbors (KNN)
**Purpose:** Find the K nearest food donations to a user's location

**Implementation:**
```python
from sklearn.neighbors import NearestNeighbors

knn = NearestNeighbors(n_neighbors=k, metric='haversine', algorithm='ball_tree')
knn.fit(coords_radians)
distances, indices = knn.kneighbors(user_coords_radians)
```

**Benefits:**
- O(log n) search complexity with Ball Tree
- Accurate geospatial distances using Haversine formula
- Efficient for large datasets

### B. KNN with Feature Engineering
**Purpose:** Smart recommendations considering multiple factors

**Features:**
1. **Distance** (normalized 0-1): proximity to user
2. **Urgency Score**: based on expiry time
3. **Quantity Score**: amount of food available
4. **Type Match**: food type preferences

**Implementation:**
```python
features = [norm_distance, urgency_score, quantity_score, type_match]
features_scaled = StandardScaler().fit_transform(features)
knn = NearestNeighbors(n_neighbors=k, metric='euclidean')
```

### C. DBSCAN Clustering
**Purpose:** Identify food donation hotspots

**Parameters:**
- `eps`: 5km (maximum distance between cluster points)
- `min_samples`: 2 (minimum donations to form cluster)
- `metric`: Haversine for geospatial clustering

**Implementation:**
```python
from sklearn.cluster import DBSCAN

dbscan = DBSCAN(eps=eps_radians, min_samples=2, metric='haversine')
labels = dbscan.fit_predict(coords_radians)
```

### D. Haversine Distance
**Purpose:** Calculate great-circle distance between two points on Earth

**Formula:**
```
a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
c = 2 × atan2(√a, √(1−a))
distance = R × c  (where R = 6371 km)
```

---

## 📡 API Endpoints

### 1. Find Nearby Food (KNN)
**POST** `/api/nearby_food`

**Request:**
```json
{
  "latitude": 40.7128,
  "longitude": -74.0060,
  "max_distance": 50.0,
  "k": 10
}
```

**Response:**
```json
{
  "success": true,
  "count": 10,
  "foods": [
    {
      "id": 1,
      "item_name": "Fresh Vegetables",
      "distance_km": 2.3,
      "distance_display": "2.3km",
      "latitude": 40.7300,
      "longitude": -74.0100
    }
  ]
}
```

### 2. Smart Recommendations
**POST** `/api/smart_recommendations`

**Request:**
```json
{
  "latitude": 40.7128,
  "longitude": -74.0060,
  "preferences": {
    "food_type": "vegetables"
  },
  "k": 10
}
```

**Response:**
```json
{
  "success": true,
  "count": 10,
  "recommendations": [
    {
      "id": 1,
      "item_name": "Fresh Vegetables",
      "distance_km": 2.3,
      "match_score": 0.95
    }
  ]
}
```

### 3. Food Clusters
**GET** `/api/food_clusters`

**Response:**
```json
{
  "success": true,
  "clusters": {
    "clusters": [
      {
        "cluster_id": 0,
        "count": 5,
        "center_lat": 40.7300,
        "center_lon": -74.0100,
        "locations": [...]
      }
    ],
    "noise_points": [],
    "total_clusters": 3
  }
}
```

### 4. Geocode Address
**POST** `/api/geocode`

**Request:**
```json
{
  "address": "123 Main St, New York, NY"
}
```

**Response:**
```json
{
  "success": true,
  "latitude": 40.7128,
  "longitude": -74.0060
}
```

### 5. Update User Location
**POST** `/update_location`

**Request:**
```json
{
  "latitude": 40.7128,
  "longitude": -74.0060,
  "address": "123 Main St, New York, NY"
}
```

---

## 🎨 User Interface Features

### Recipient Dashboard Enhancements

#### Location Input Card
- **Address Input:** Enter full address or city
- **Use Current Location:** Browser geolocation API
- **Distance Filter:** 10km, 25km, 50km, 100km, or Show All
- **Sort Button:** Triggers KNN-based sorting
- **Reset Button:** Returns to original order

#### Distance Display
- **Green Badge (≤5km):** Very nearby - highest priority
- **Yellow Badge (5-15km):** Moderate distance
- **Gray Badge (>15km):** Far but within range
- **Secondary Badge:** No location data

#### Sorting Behavior
1. **All items remain visible** (as per requirement)
2. Items sorted by distance: **nearest first**
3. Items without location data: **shown at end**
4. Distance filter: hides items beyond selected range (optional)

---

## 🔧 Database Schema Updates

### User Table
```sql
ALTER TABLE users ADD COLUMN latitude FLOAT;
ALTER TABLE users ADD COLUMN longitude FLOAT;
ALTER TABLE users ADD COLUMN address VARCHAR(300);
```

### FoodListing Table
```sql
ALTER TABLE food_listings ADD COLUMN latitude FLOAT;
ALTER TABLE food_listings ADD COLUMN longitude FLOAT;
```

---

## 🚀 Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

**New dependencies:**
- `geopy>=2.3.0` - Geocoding (address to coordinates)
- `scikit-learn>=1.0.0` - KNN algorithms (already included)
- `numpy>=1.20.0` - Numerical operations (already included)

### 2. Database Migration

**Option A: Fresh Start (Development)**
```bash
# Delete existing database
rm food_waste_management.db

# Run application to create new tables
python app.py
```

**Option B: Manual Migration (Production)**
```sql
-- SQLite
ALTER TABLE users ADD COLUMN latitude REAL;
ALTER TABLE users ADD COLUMN longitude REAL;
ALTER TABLE users ADD COLUMN address TEXT;

ALTER TABLE food_listings ADD COLUMN latitude REAL;
ALTER TABLE food_listings ADD COLUMN longitude REAL;
```

### 3. Add Location Data

**For Donors:**
- When adding food, include latitude/longitude
- Or enter address - system auto-geocodes using geopy

**For Recipients:**
- Click "Use Current Location" button
- Or enter address manually

---

## 📊 Performance Characteristics

### KNN Algorithm Performance
- **Time Complexity:** O(log n) with Ball Tree
- **Space Complexity:** O(n)
- **Optimal for:** 100-10,000 food listings
- **Scalable:** Yes, with proper indexing

### Client-Side Sorting Performance
- **Time Complexity:** O(n log n) for sorting
- **Instant results:** No server round-trip
- **Efficient for:** Up to 1,000 items in browser

### Geocoding Performance
- **Nominatim API:** Free, rate-limited (1 req/sec)
- **Response Time:** 1-3 seconds typical
- **Caching:** Recommended for frequent addresses

---

## 🎯 Use Cases

### For Recipients
1. **Find nearest food immediately**
   - Click "Use Current Location"
   - See all food sorted by distance
   - Reserve nearby items first

2. **Plan pickup routes**
   - View clustered donation hotspots
   - Optimize multi-stop pickups
   - Minimize travel distance

3. **Filter by radius**
   - Set maximum travel distance
   - View only reachable donations
   - Save time and transportation costs

### For Platform Administrators
1. **Analyze distribution patterns**
   - Use DBSCAN clustering
   - Identify underserved areas
   - Plan donor recruitment

2. **Optimize logistics**
   - K-Means for pickup points
   - Route distance calculations
   - Delivery efficiency metrics

---

## 🔬 Technical Details

### Haversine vs. Vincenty
We use **Haversine formula** because:
- ✅ Sufficient accuracy for food donation (~0.5% error)
- ✅ Faster computation (no iterative solving)
- ✅ Works well for distances under 1000km
- ❌ Assumes spherical Earth (not ellipsoid)

For higher precision (e.g., surveying), use Vincenty formula.

### Ball Tree vs. KD-Tree
We use **Ball Tree** because:
- ✅ Efficient for high-dimensional spaces
- ✅ Better for Haversine metric
- ✅ Handles non-Euclidean metrics
- ❌ Slightly more memory than KD-Tree

### Client-Side vs. Server-Side Sorting
**Client-side chosen** for:
- ✅ Instant sorting (no latency)
- ✅ Reduces server load
- ✅ Works offline after initial load
- ✅ Better user experience

---

## 🧪 Testing

### Manual Testing
1. **Test location detection:**
   ```
   - Click "Use Current Location"
   - Verify coordinates appear
   - Check location permission prompt
   ```

2. **Test address geocoding:**
   ```
   - Enter "New York, NY"
   - Click "Sort by Distance"
   - Verify results sorted correctly
   ```

3. **Test distance filters:**
   ```
   - Select "Within 10 km"
   - Verify only nearby items shown
   - Check "Show All" displays everything
   ```

### API Testing
```python
# Test KNN nearby search
import requests

response = requests.post('http://localhost:5000/api/nearby_food', json={
    'latitude': 40.7128,
    'longitude': -74.0060,
    'k': 10,
    'max_distance': 50.0
})

print(response.json())
```

---

## 📈 Future Enhancements

### Short-term
1. **Map visualization** - Show food locations on interactive map
2. **Route optimization** - Multi-stop pickup planning
3. **Real-time tracking** - Live donor/recipient locations
4. **Push notifications** - Alerts for nearby donations

### Long-term
1. **Predictive analytics** - Forecast donation patterns
2. **Neural networks** - Deep learning for demand prediction
3. **Graph algorithms** - Optimize distribution networks
4. **Computer vision** - Identify food from photos

---

## 🐛 Troubleshooting

### Issue: "Address not found"
**Solution:** 
- Check address format (include city/state)
- Try broader location (e.g., city name only)
- Use current location instead

### Issue: Distance not showing
**Solution:**
- Ensure donors add location when posting food
- Check latitude/longitude fields in database
- Verify geocoding API is working

### Issue: Slow sorting
**Solution:**
- Reduce max_distance filter
- Limit number of items (pagination)
- Use server-side KNN for large datasets

---

## 📚 References

### Academic Papers
- **KNN Algorithm:** Cover & Hart (1967) - "Nearest neighbor pattern classification"
- **DBSCAN:** Ester et al. (1996) - "A density-based algorithm for discovering clusters"
- **Haversine Formula:** Sinnott (1984) - "Virtues of the Haversine"

### Libraries
- **scikit-learn:** https://scikit-learn.org/stable/modules/neighbors.html
- **geopy:** https://geopy.readthedocs.io/
- **NumPy:** https://numpy.org/doc/stable/

---

## 💡 Best Practices

### For Accurate Results
1. **Always add location data** when creating food listings
2. **Use specific addresses** rather than general areas
3. **Update user location** regularly if mobile
4. **Set reasonable max_distance** based on urban/rural area

### For Performance
1. **Cache geocoding results** to reduce API calls
2. **Use client-side sorting** for under 1000 items
3. **Implement pagination** for large datasets
4. **Index lat/lon columns** in production database

---

**Version:** 1.0  
**Last Updated:** October 2025  
**Status:** Production Ready  

**Made with 🧠 using Machine Learning for Social Good**
