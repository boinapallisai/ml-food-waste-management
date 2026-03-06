"""
Location-based ML Module for Food Waste Management
Implements geospatial algorithms for finding nearby food donations
"""

import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors, KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from math import radians, sin, cos, sqrt, atan2
from typing import List, Dict, Tuple, Optional
import json


class LocationFinder:
    """ML-based location finder using geospatial algorithms"""
    
    def __init__(self):
        self.EARTH_RADIUS_KM = 6371.0  # Earth's radius in kilometers
        self.knn_model = None
        self.location_data = None
        
    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the great circle distance between two points on Earth using Haversine formula
        
        Args:
            lat1, lon1: Latitude and longitude of first point
            lat2, lon2: Latitude and longitude of second point
            
        Returns:
            Distance in kilometers
        """
        # Convert to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        distance = self.EARTH_RADIUS_KM * c
        return distance
    
    def find_nearby_locations(self, 
                             user_lat: float, 
                             user_lon: float, 
                             locations: List[Dict], 
                             max_distance_km: float = 50.0,
                             limit: int = 20) -> List[Dict]:
        """
        Find nearby locations using K-Nearest Neighbors approach
        
        Args:
            user_lat, user_lon: User's current location
            locations: List of food listings with lat/lon
            max_distance_km: Maximum distance to search (default 50km)
            limit: Maximum number of results
            
        Returns:
            List of locations sorted by distance with distance information added
        """
        results = []
        
        for location in locations:
            if 'latitude' not in location or 'longitude' not in location:
                continue
                
            if location['latitude'] is None or location['longitude'] is None:
                continue
            
            # Calculate distance
            distance = self.haversine_distance(
                user_lat, user_lon,
                float(location['latitude']), float(location['longitude'])
            )
            
            # Filter by max distance
            if distance <= max_distance_km:
                location_with_distance = location.copy()
                location_with_distance['distance_km'] = round(distance, 2)
                location_with_distance['distance_display'] = self._format_distance(distance)
                results.append(location_with_distance)
        
        # Sort by distance (nearest first)
        results.sort(key=lambda x: x['distance_km'])
        
        # Return limited results
        return results[:limit]
    
    def knn_find_nearby(self, 
                       user_lat: float, 
                       user_lon: float, 
                       locations: List[Dict],
                       k: int = 10,
                       max_distance_km: float = 50.0) -> List[Dict]:
        """
        Find K nearest neighbors using scikit-learn's KNN algorithm
        More efficient for large datasets with proper ML implementation
        
        Args:
            user_lat, user_lon: User's current location
            locations: List of food listings with lat/lon
            k: Number of nearest neighbors to find
            max_distance_km: Maximum distance threshold
            
        Returns:
            List of k nearest locations with distances
        """
        # Extract valid coordinates
        coords = []
        valid_locations = []
        
        for location in locations:
            if 'latitude' in location and 'longitude' in location:
                if location['latitude'] is not None and location['longitude'] is not None:
                    coords.append([float(location['latitude']), float(location['longitude'])])
                    valid_locations.append(location)
        
        if len(coords) == 0:
            return []
        
        # Adjust k if fewer locations available
        k = min(k, len(coords))
        
        # Convert to numpy array and radians for haversine metric
        coords_array = np.array(coords)
        coords_radians = np.radians(coords_array)
        user_coords_radians = np.radians([[user_lat, user_lon]])
        
        # Create and fit KNN model with haversine metric
        knn = NearestNeighbors(n_neighbors=k, metric='haversine', algorithm='ball_tree')
        knn.fit(coords_radians)
        
        # Find k nearest neighbors
        distances, indices = knn.kneighbors(user_coords_radians)
        
        # Convert distances from radians to kilometers
        distances_km = distances[0] * self.EARTH_RADIUS_KM
        
        # Build results with distance information
        results = []
        for idx, distance_km in zip(indices[0], distances_km):
            if distance_km <= max_distance_km:
                location = valid_locations[idx].copy()
                location['distance_km'] = round(distance_km, 2)
                location['distance_display'] = self._format_distance(distance_km)
                results.append(location)
        
        return results
    
    def knn_with_features(self,
                         user_lat: float,
                         user_lon: float,
                         user_preferences: Dict,
                         locations: List[Dict],
                         k: int = 10) -> List[Dict]:
        """
        Advanced KNN with multiple features (location + preferences)
        Combines distance with food type preferences, expiry time, quantity
        
        Args:
            user_lat, user_lon: User's location
            user_preferences: Dict with preferences like food_type, urgency
            locations: List of food listings
            k: Number of recommendations
            
        Returns:
            List of recommended locations based on distance and preferences
        """
        # Extract valid data with features
        coords = []
        features_list = []
        valid_locations = []
        
        for location in locations:
            if 'latitude' not in location or 'longitude' not in location:
                continue
            if location['latitude'] is None or location['longitude'] is None:
                continue
            
            # Calculate distance feature
            distance = self.haversine_distance(
                user_lat, user_lon,
                float(location['latitude']), float(location['longitude'])
            )
            
            # Normalize distance (0-1 scale, assuming max 100km)
            norm_distance = min(distance / 100.0, 1.0)
            
            # Extract other features
            # Urgency based on expiry (mock feature - could be enhanced)
            urgency_score = location.get('urgency_score', 0.5)
            
            # Quantity score (more quantity = higher score)
            quantity_score = location.get('quantity_score', 0.5)
            
            # Food type match (if preferences specified)
            type_match = 1.0 if user_preferences.get('food_type') == location.get('food_type') else 0.5
            
            # Combine features into feature vector
            feature_vector = [
                norm_distance,
                urgency_score,
                quantity_score,
                type_match
            ]
            
            coords.append([float(location['latitude']), float(location['longitude'])])
            features_list.append(feature_vector)
            valid_locations.append(location)
        
        if len(features_list) == 0:
            return []
        
        k = min(k, len(features_list))
        
        # Standardize features
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(np.array(features_list))
        
        # User preference vector (prioritize distance)
        user_vector = scaler.transform([[0.0, 0.5, 0.5, 1.0]])
        
        # Use KNN to find similar items
        knn = NearestNeighbors(n_neighbors=k, metric='euclidean')
        knn.fit(features_scaled)
        
        distances, indices = knn.kneighbors(user_vector)
        
        # Build results
        results = []
        for idx, score in zip(indices[0], distances[0]):
            location = valid_locations[idx].copy()
            
            # Calculate actual distance
            actual_distance = self.haversine_distance(
                user_lat, user_lon,
                float(location['latitude']), float(location['longitude'])
            )
            
            location['distance_km'] = round(actual_distance, 2)
            location['distance_display'] = self._format_distance(actual_distance)
            location['match_score'] = round(1.0 / (1.0 + score), 3)  # Convert distance to similarity
            results.append(location)
        
        return results
    
    def cluster_locations(self, locations: List[Dict], eps_km: float = 5.0, min_samples: int = 2) -> Dict:
        """
        Cluster food donation locations using DBSCAN algorithm
        Helps identify food distribution hotspots
        
        Args:
            locations: List of food listings with lat/lon
            eps_km: Maximum distance between samples in a cluster (default 5km)
            min_samples: Minimum samples in a cluster
            
        Returns:
            Dictionary with cluster information
        """
        if len(locations) < min_samples:
            return {"clusters": [], "noise_points": locations}
        
        # Extract coordinates
        coords = []
        valid_locations = []
        
        for loc in locations:
            if 'latitude' in loc and 'longitude' in loc:
                if loc['latitude'] is not None and loc['longitude'] is not None:
                    coords.append([float(loc['latitude']), float(loc['longitude'])])
                    valid_locations.append(loc)
        
        if len(coords) < min_samples:
            return {"clusters": [], "noise_points": valid_locations}
        
        # Convert coordinates to numpy array
        coords_array = np.array(coords)
        
        # Convert eps from km to radians (approximate)
        eps_radians = eps_km / self.EARTH_RADIUS_KM
        
        # Perform DBSCAN clustering
        clustering = DBSCAN(eps=eps_radians, min_samples=min_samples, metric='haversine')
        labels = clustering.fit_predict(np.radians(coords_array))
        
        # Organize results by cluster
        clusters = {}
        noise_points = []
        
        for idx, label in enumerate(labels):
            if label == -1:
                noise_points.append(valid_locations[idx])
            else:
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append(valid_locations[idx])
        
        # Calculate cluster centers
        cluster_info = []
        for cluster_id, cluster_locations in clusters.items():
            lats = [float(loc['latitude']) for loc in cluster_locations]
            lons = [float(loc['longitude']) for loc in cluster_locations]
            
            center_lat = sum(lats) / len(lats)
            center_lon = sum(lons) / len(lons)
            
            cluster_info.append({
                'cluster_id': int(cluster_id),
                'count': len(cluster_locations),
                'center_lat': round(center_lat, 6),
                'center_lon': round(center_lon, 6),
                'locations': cluster_locations
            })
        
        return {
            "clusters": cluster_info,
            "noise_points": noise_points,
            "total_clusters": len(cluster_info)
        }
    
    def find_optimal_pickup_points(self, locations: List[Dict], num_points: int = 5) -> List[Dict]:
        """
        Find optimal pickup points using K-Means clustering
        Useful for recipients to identify central pickup locations
        
        Args:
            locations: List of food listings with lat/lon
            num_points: Number of optimal pickup points to find
            
        Returns:
            List of optimal pickup point coordinates
        """
        from sklearn.cluster import KMeans
        
        if len(locations) < num_points:
            num_points = len(locations)
        
        if num_points == 0:
            return []
        
        # Extract coordinates
        coords = []
        for loc in locations:
            if 'latitude' in loc and 'longitude' in loc:
                if loc['latitude'] is not None and loc['longitude'] is not None:
                    coords.append([float(loc['latitude']), float(loc['longitude'])])
        
        if len(coords) == 0:
            return []
        
        coords_array = np.array(coords)
        
        # Perform K-Means clustering
        kmeans = KMeans(n_clusters=num_points, random_state=42, n_init=10)
        kmeans.fit(coords_array)
        
        # Get cluster centers
        centers = kmeans.cluster_centers_
        
        optimal_points = []
        for idx, center in enumerate(centers):
            optimal_points.append({
                'point_id': idx + 1,
                'latitude': round(float(center[0]), 6),
                'longitude': round(float(center[1]), 6),
                'nearby_donations': int(np.sum(kmeans.labels_ == idx))
            })
        
        return optimal_points
    
    def get_radius_search(self, 
                         user_lat: float, 
                         user_lon: float, 
                         locations: List[Dict],
                         radius_km: float = 10.0) -> List[Dict]:
        """
        Find all locations within a specific radius
        
        Args:
            user_lat, user_lon: User's location
            locations: List of food listings
            radius_km: Search radius in kilometers
            
        Returns:
            List of locations within radius
        """
        return self.find_nearby_locations(
            user_lat, user_lon, locations, 
            max_distance_km=radius_km, 
            limit=1000
        )
    
    def calculate_route_distance(self, waypoints: List[Tuple[float, float]]) -> float:
        """
        Calculate total distance for a route through multiple waypoints
        Useful for delivery route optimization
        
        Args:
            waypoints: List of (lat, lon) tuples
            
        Returns:
            Total distance in kilometers
        """
        if len(waypoints) < 2:
            return 0.0
        
        total_distance = 0.0
        for i in range(len(waypoints) - 1):
            lat1, lon1 = waypoints[i]
            lat2, lon2 = waypoints[i + 1]
            total_distance += self.haversine_distance(lat1, lon1, lat2, lon2)
        
        return round(total_distance, 2)
    
    def _format_distance(self, distance_km: float) -> str:
        """Format distance for display"""
        if distance_km < 1:
            return f"{int(distance_km * 1000)}m"
        else:
            return f"{distance_km:.1f}km"
    
    def geocode_address(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Convert address to coordinates (requires geopy)
        
        Args:
            address: Address string
            
        Returns:
            Tuple of (latitude, longitude) or None if failed
        """
        try:
            from geopy.geocoders import Nominatim
            from geopy.exc import GeocoderTimedOut, GeocoderServiceError
            
            geolocator = Nominatim(user_agent="food_waste_management")
            location = geolocator.geocode(address, timeout=10)
            
            if location:
                return (location.latitude, location.longitude)
            return None
        except (GeocoderTimedOut, GeocoderServiceError, ImportError):
            return None
    
    def reverse_geocode(self, lat: float, lon: float) -> Optional[str]:
        """
        Convert coordinates to address (requires geopy)
        
        Args:
            lat, lon: Coordinates
            
        Returns:
            Address string or None if failed
        """
        try:
            from geopy.geocoders import Nominatim
            from geopy.exc import GeocoderTimedOut, GeocoderServiceError
            
            geolocator = Nominatim(user_agent="food_waste_management")
            location = geolocator.reverse(f"{lat}, {lon}", timeout=10)
            
            if location:
                return location.address
            return None
        except (GeocoderTimedOut, GeocoderServiceError, ImportError):
            return None


# Helper functions for easy integration
def find_nearby_food(user_lat: float, user_lon: float, food_listings: List[Dict], 
                     max_distance: float = 50.0) -> List[Dict]:
    """Convenience function to find nearby food listings"""
    finder = LocationFinder()
    return finder.find_nearby_locations(user_lat, user_lon, food_listings, max_distance)


def knn_find_food(user_lat: float, user_lon: float, food_listings: List[Dict],
                 k: int = 10, max_distance: float = 50.0) -> List[Dict]:
    """Convenience function to find K nearest food listings using KNN"""
    finder = LocationFinder()
    return finder.knn_find_nearby(user_lat, user_lon, food_listings, k, max_distance)


def smart_food_recommendations(user_lat: float, user_lon: float, 
                              user_preferences: Dict,
                              food_listings: List[Dict],
                              k: int = 10) -> List[Dict]:
    """Convenience function for smart recommendations with KNN and preferences"""
    finder = LocationFinder()
    return finder.knn_with_features(user_lat, user_lon, user_preferences, food_listings, k)


def cluster_food_donations(food_listings: List[Dict]) -> Dict:
    """Convenience function to cluster food donation locations"""
    finder = LocationFinder()
    return finder.cluster_locations(food_listings)
