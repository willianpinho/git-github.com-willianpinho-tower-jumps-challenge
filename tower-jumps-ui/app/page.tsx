'use client'

import { useState } from 'react'
import dynamic from 'next/dynamic'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { LocationPeriod, calculateStats, formatDate, AnalysisStats } from '@/lib/utils'
import { Upload, MapPin, TrendingUp, Clock, AlertTriangle, CheckCircle, FileText } from 'lucide-react'
import DetailsTable from '@/components/DetailsTable'
// Dynamic import for MapView to avoid SSR issues with Leaflet
const MapView = dynamic(() => import('@/components/MapView'), { 
  ssr: false,
  loading: () => (
    <div className="w-full h-[500px] bg-gradient-to-br from-green-100 via-blue-100 to-blue-200 rounded-xl flex items-center justify-center border-2 border-dashed border-slate-300">
      <div className="text-center space-y-4">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto"></div>
        <p className="text-xl font-semibold text-slate-700">Loading Map...</p>
      </div>
    </div>
  )
})
import AnalyticsCharts from '@/components/AnalyticsCharts'

export default function Home() {
  const [data, setData] = useState<LocationPeriod[]>([])
  const [stats, setStats] = useState<AnalysisStats | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const parseCSVData = async (text: string) => {
    const lines = text.split('\n')
    const parsedData: LocationPeriod[] = []
    
    for (let i = 1; i < lines.length; i++) {
      const line = lines[i].trim()
      if (!line) continue
      
      // Handle CSV with quoted fields and commas within quotes
      const values = line.match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g) || []
      const cleanValues = values.map(val => val.replace(/^"|"$/g, '').trim())
      
      if (cleanValues.length >= 11) {
        const period: LocationPeriod = {
          start_time: cleanValues[0] || '',
          end_time: cleanValues[1] || '',
          state: cleanValues[2] || 'Unknown',
          tower_jump: (cleanValues[3] as 'yes' | 'no') || 'no',
          confidence_percentage: parseFloat(cleanValues[4]) || 0,
          original_records_count: parseInt(cleanValues[5]) || 0,
          dominant_coordinates: cleanValues[6] || '0.000000,0.000000',
          movement_distance_km: parseFloat(cleanValues[7]) || 0,
          time_gap_minutes: parseFloat(cleanValues[8]) || 0,
          signal_diversity: parseFloat(cleanValues[9]) || 0,
          coordinate_consistency: parseFloat(cleanValues[10]) || 0
        }
        parsedData.push(period)
      }
    }

    setData(parsedData)
    const calculatedStats = calculateStats(parsedData)
    setStats(calculatedStats)
  }

  const loadTestData = async (fileName: string) => {
    setIsLoading(true)
    setError(null)

    try {
      const response = await fetch(`/${fileName}`)
      if (!response.ok) throw new Error('Failed to load test data')
      
      const text = await response.text()
      await parseCSVData(text)
    } catch (err) {
      setError('Error loading test data: ' + (err as Error).message)
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    setIsLoading(true)
    setError(null)

    try {
      const text = await file.text()
      await parseCSVData(text)
    } catch (err) {
      setError('Error parsing CSV file: ' + (err as Error).message)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        {/* Header */}
        <div className="text-center mb-8 space-y-4">
          <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            Tower Jumps Analysis
          </h1>
          <p className="text-lg text-slate-600 max-w-2xl mx-auto">
            Analyze cellular tower location data to detect anomalous movements and validate location accuracy
          </p>
        </div>

        {/* File Upload Card */}
        <Card className="mb-8 shadow-lg border-0 bg-white/70 backdrop-blur-sm">
          <CardHeader className="text-center">
            <CardTitle className="flex items-center justify-center gap-2 text-xl">
              <Upload className="h-5 w-5 text-blue-600" />
              Data Upload Center
            </CardTitle>
            <CardDescription className="text-slate-600">
              Upload your CSV file or use sample data to start analyzing tower jumps
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Test Data Buttons */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Button 
                onClick={() => loadTestData('john_doe_tower_jumps_analysis.csv')}
                variant="outline" 
                className="h-16 flex flex-col items-center gap-2 border-2 border-dashed border-blue-200 hover:border-blue-400 hover:bg-blue-50 transition-all"
                disabled={isLoading}
              >
                <div className="flex items-center gap-2">
                  <MapPin className="h-4 w-4 text-blue-600" />
                  <span className="font-medium">John Doe Analysis</span>
                </div>
                <span className="text-xs text-slate-500">82 pre-analyzed records</span>
              </Button>
              <Button 
                onClick={() => loadTestData('carrier_data.csv')}
                variant="outline" 
                className="h-16 flex flex-col items-center gap-2 border-2 border-dashed border-green-200 hover:border-green-400 hover:bg-green-50 transition-all"
                disabled={isLoading}
              >
                <div className="flex items-center gap-2">
                  <TrendingUp className="h-4 w-4 text-green-600" />
                  <span className="font-medium">Raw Carrier Data</span>
                </div>
                <span className="text-xs text-slate-500">96K raw records</span>
              </Button>
            </div>
            
            {/* Upload Area */}
            <div className="relative">
              <input
                type="file"
                accept=".csv"
                onChange={handleFileUpload}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                id="file-upload"
                disabled={isLoading}
              />
              <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:border-blue-400 hover:bg-blue-50/50 transition-all">
                <Upload className="h-8 w-8 text-slate-400 mx-auto mb-4" />
                <p className="text-lg font-medium text-slate-700 mb-2">
                  Drop your CSV file here or click to browse
                </p>
                <p className="text-sm text-slate-500">
                  Supports CSV files up to 100MB
                </p>
              </div>
            </div>
            
            {/* Status Messages */}
            {isLoading && (
              <div className="flex items-center justify-center gap-3 p-4 bg-blue-50 rounded-lg border border-blue-200">
                <div className="animate-spin rounded-full h-5 w-5 border-2 border-blue-600 border-t-transparent"></div>
                <span className="text-blue-700 font-medium">Processing data...</span>
              </div>
            )}
            
            {error && (
              <div className="flex items-center gap-3 p-4 bg-red-50 rounded-lg border border-red-200">
                <AlertTriangle className="h-5 w-5 text-red-600 flex-shrink-0" />
                <p className="text-red-700">{error}</p>
              </div>
            )}

            {data.length > 0 && (
              <div className="flex items-center gap-3 p-4 bg-green-50 rounded-lg border border-green-200">
                <CheckCircle className="h-5 w-5 text-green-600 flex-shrink-0" />
                <span className="text-green-700 font-medium">
                  ✅ Successfully loaded {data.length.toLocaleString()} records
                </span>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Results Dashboard */}
        {data.length > 0 && stats && (
          <Tabs defaultValue="overview" className="w-full">
            <TabsList className="grid w-full grid-cols-4 mb-8 bg-white/70 backdrop-blur-sm p-1 rounded-xl">
              <TabsTrigger value="overview" className="flex items-center gap-2 data-[state=active]:bg-white data-[state=active]:shadow-sm">
                <FileText className="h-4 w-4" />
                Overview
              </TabsTrigger>
              <TabsTrigger value="map" className="flex items-center gap-2 data-[state=active]:bg-white data-[state=active]:shadow-sm">
                <MapPin className="h-4 w-4" />
                Map View
              </TabsTrigger>
              <TabsTrigger value="analytics" className="flex items-center gap-2 data-[state=active]:bg-white data-[state=active]:shadow-sm">
                <TrendingUp className="h-4 w-4" />
                Analytics
              </TabsTrigger>
              <TabsTrigger value="details" className="flex items-center gap-2 data-[state=active]:bg-white data-[state=active]:shadow-sm">
                <Clock className="h-4 w-4" />
                Details
              </TabsTrigger>
            </TabsList>

            <TabsContent value="overview" className="space-y-6">
              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200 shadow-lg">
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium text-blue-700">Total Periods</CardTitle>
                    <Clock className="h-4 w-4 text-blue-600" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-blue-900">{stats.totalPeriods.toLocaleString()}</div>
                    <p className="text-xs text-blue-600 mt-1">Time periods analyzed</p>
                  </CardContent>
                </Card>

                <Card className="bg-gradient-to-br from-red-50 to-red-100 border-red-200 shadow-lg">
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium text-red-700">Tower Jumps</CardTitle>
                    <AlertTriangle className="h-4 w-4 text-red-600" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-red-900">{stats.towerJumps.toLocaleString()}</div>
                    <p className="text-xs text-red-600 mt-1">
                      {stats.towerJumpRate.toFixed(1)}% of periods
                    </p>
                  </CardContent>
                </Card>

                <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200 shadow-lg">
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium text-green-700">Avg Confidence</CardTitle>
                    <TrendingUp className="h-4 w-4 text-green-600" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-green-900">{stats.avgConfidence.toFixed(1)}%</div>
                    <p className="text-xs text-green-600 mt-1">Detection accuracy</p>
                  </CardContent>
                </Card>

                <Card className="bg-gradient-to-br from-purple-50 to-purple-100 border-purple-200 shadow-lg">
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium text-purple-700">States</CardTitle>
                    <MapPin className="h-4 w-4 text-purple-600" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-3xl font-bold text-purple-900">{stats.states.length}</div>
                    <p className="text-xs text-purple-600 mt-1 truncate" title={stats.states.join(', ')}>
                      {stats.states.slice(0, 2).join(', ')}
                      {stats.states.length > 2 && '...'}
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Summary Card */}
              <Card className="shadow-lg border-0 bg-white/80 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <FileText className="h-5 w-5 text-slate-600" />
                    Analysis Summary
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-3">
                      <div className="flex justify-between">
                        <span className="font-medium text-slate-700">Time Span:</span>
                        <span className="text-slate-900">{stats.timeSpan}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="font-medium text-slate-700">Tower Jump Rate:</span>
                        <span className="text-red-600 font-semibold">{stats.towerJumpRate.toFixed(1)}%</span>
                      </div>
                    </div>
                    <div className="space-y-3">
                      <div className="flex justify-between">
                        <span className="font-medium text-slate-700">Primary States:</span>
                        <span className="text-slate-900">{stats.states.slice(0, 3).join(', ')}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="font-medium text-slate-700">Average Confidence:</span>
                        <span className="text-green-600 font-semibold">{stats.avgConfidence.toFixed(1)}%</span>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="map" className="space-y-6">
              <Card className="shadow-lg border-0 bg-white/80 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <MapPin className="h-5 w-5 text-slate-600" />
                    Geographic Distribution
                  </CardTitle>
                  <CardDescription>
                    Interactive map showing location markers for tower jumps and normal periods
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <MapView data={data} />
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="analytics" className="space-y-6">
              <AnalyticsCharts data={data} />
            </TabsContent>

            <TabsContent value="details" className="space-y-6">
              <Card className="shadow-lg border-0 bg-white/80 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Clock className="h-5 w-5 text-slate-600" />
                    Detailed Analysis Results
                  </CardTitle>
                  <CardDescription>
                    Complete breakdown of all analyzed periods ({data.length.toLocaleString()} total records)
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <DetailsTable data={data} />
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        )}
      </div>
    </div>
  )
}