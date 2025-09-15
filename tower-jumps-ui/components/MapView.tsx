'use client'

import React, { useEffect, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { LocationPeriod } from '@/lib/utils'

// Fix for default markers in react-leaflet
delete (L.Icon.Default.prototype as any)._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
})

// Custom icons using divIcon for better reliability
const towerJumpIcon = new L.DivIcon({
  html: `<div style="
    background-color: #dc2626;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    border: 2px solid white;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: bold;
    font-size: 12px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
  ">!</div>`,
  iconSize: [20, 20],
  iconAnchor: [10, 10],
  popupAnchor: [0, -10],
  className: 'tower-jump-marker'
})

const validLocationIcon = new L.DivIcon({
  html: `<div style="
    background-color: #16a34a;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    border: 2px solid white;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: bold;
    font-size: 10px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
  ">✓</div>`,
  iconSize: [20, 20],
  iconAnchor: [10, 10],
  popupAnchor: [0, -10],
  className: 'valid-location-marker'
})

interface MapViewProps {
  data: LocationPeriod[]
}

interface MapLocation {
  lat: number
  lng: number
  period: LocationPeriod
}

export default function MapView({ data }: MapViewProps) {
  const [locations, setLocations] = useState<MapLocation[]>([])
  const [center, setCenter] = useState<[number, number]>([41.2033, -77.1945]) // Default to Pennsylvania

  useEffect(() => {
    const validLocations: MapLocation[] = []
    let latSum = 0
    let lngSum = 0
    let validCount = 0

    data.forEach(period => {
      if (period.dominant_coordinates && period.dominant_coordinates !== "0.000000,0.000000") {
        const [lat, lng] = period.dominant_coordinates.split(',').map(Number)
        if (!isNaN(lat) && !isNaN(lng) && lat !== 0 && lng !== 0) {
          validLocations.push({
            lat,
            lng,
            period
          })
          latSum += lat
          lngSum += lng
          validCount++
        }
      }
    })

    setLocations(validLocations)
    
    // Calculate center - prioritize first state or use centroid
    if (validCount > 0) {
      // Try to use first location from primary states based on data
      const primaryStates = ['Connecticut', 'New York', 'Massachusetts', 'New Jersey', 'Pennsylvania', 'Rhode Island']
      
      // First try exact state match
      let primaryLocation = validLocations.find(loc => 
        primaryStates.some(state => 
          loc.period.state && loc.period.state.trim().toLowerCase() === state.toLowerCase()
        )
      )
      
      // If no exact match, try partial match
      if (!primaryLocation) {
        primaryLocation = validLocations.find(loc => 
          primaryStates.some(state => 
            loc.period.state && loc.period.state.toLowerCase().includes(state.toLowerCase())
          )
        )
      }
      
      // If still no match, use the first valid location
      if (!primaryLocation && validLocations.length > 0) {
        primaryLocation = validLocations[0]
      }
      
      if (primaryLocation) {
        console.log('Centering map on:', primaryLocation.period.state, primaryLocation.lat, primaryLocation.lng)
        setCenter([primaryLocation.lat, primaryLocation.lng])
      } else {
        // Fallback to centroid of all locations
        setCenter([latSum / validCount, lngSum / validCount])
      }
    }
  }, [data])

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    if (isNaN(date.getTime())) return dateString
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  if (locations.length === 0) {
    return (
      <div className="w-full h-[500px] bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center">
        <div className="text-center">
          <div className="text-gray-500 mb-2">📍</div>
          <p className="text-gray-600">No location data available to display on map</p>
        </div>
      </div>
    )
  }

  return (
    <div className="w-full h-[500px] rounded-xl overflow-hidden border border-slate-200 shadow-lg">
      <MapContainer
        center={center}
        zoom={8}
        style={{ height: '100%', width: '100%' }}
        className="z-0"
      >
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        />
        {locations.map((location, index) => (
          <Marker
            key={index}
            position={[location.lat, location.lng]}
            icon={location.period.tower_jump === 'yes' ? towerJumpIcon : validLocationIcon}
          >
            <Popup className="custom-popup">
              <div className="p-2 min-w-[200px]">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${
                    location.period.tower_jump === 'yes' 
                      ? 'bg-red-100 text-red-800' 
                      : 'bg-green-100 text-green-800'
                  }`}>
                    {location.period.tower_jump === 'yes' ? '🔴 Tower Jump' : '🟢 Valid Location'}
                  </span>
                </div>
                <div className="space-y-1 text-sm">
                  <div><strong>State:</strong> {location.period.state}</div>
                  <div><strong>Time:</strong> {formatDate(location.period.start_time)}</div>
                  <div><strong>Confidence:</strong> {location.period.confidence_percentage.toFixed(1)}%</div>
                  <div><strong>Distance:</strong> {location.period.movement_distance_km.toFixed(2)} km</div>
                  <div><strong>Coordinates:</strong> {location.lat.toFixed(6)}, {location.lng.toFixed(6)}</div>
                </div>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
      <style jsx>{`
        .custom-popup .leaflet-popup-content-wrapper {
          border-radius: 8px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        }
      `}</style>
    </div>
  )
}