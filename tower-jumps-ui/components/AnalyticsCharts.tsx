'use client'

import { LocationPeriod, formatDate } from '@/lib/utils'
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  ComposedChart
} from 'recharts'

interface AnalyticsChartsProps {
  data: LocationPeriod[]
}

export default function AnalyticsCharts({ data }: AnalyticsChartsProps) {
  // State distribution data
  const stateDistribution = data.reduce((acc, period) => {
    if (period.state && period.state !== 'Unknown') {
      acc[period.state] = (acc[period.state] || 0) + 1
    }
    return acc
  }, {} as Record<string, number>)

  const stateData = Object.entries(stateDistribution).map(([state, count]) => ({
    name: state,
    value: count,
    percentage: ((count / data.length) * 100).toFixed(1)
  }))

  // Tower jump vs valid periods
  const towerJumpData = [
    {
      name: 'Valid Periods',
      count: data.filter(d => d.tower_jump === 'no').length,
      fill: '#16a34a'
    },
    {
      name: 'Tower Jumps',
      count: data.filter(d => d.tower_jump === 'yes').length,
      fill: '#dc2626'
    }
  ]

  // Confidence distribution
  const confidenceRanges = [
    { range: '90-100%', min: 90, max: 100, fill: '#16a34a' },
    { range: '80-89%', min: 80, max: 89, fill: '#65a30d' },
    { range: '70-79%', min: 70, max: 79, fill: '#ca8a04' },
    { range: '60-69%', min: 60, max: 69, fill: '#ea580c' },
    { range: '0-59%', min: 0, max: 59, fill: '#dc2626' }
  ]

  const confidenceData = confidenceRanges.map(range => ({
    name: range.range,
    count: data.filter(d => 
      d.confidence_percentage >= range.min && d.confidence_percentage <= range.max
    ).length,
    fill: range.fill
  }))

  // Time series data (by month)
  const timeSeriesData = data.reduce((acc, period) => {
    try {
      const date = new Date(period.start_time)
      if (isNaN(date.getTime())) return acc
      
      const monthKey = date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'short' 
      })
      
      if (!acc[monthKey]) {
        acc[monthKey] = { month: monthKey, total: 0, towerJumps: 0, date: date }
      }
      
      acc[monthKey].total += 1
      if (period.tower_jump === 'yes') {
        acc[monthKey].towerJumps += 1
      }
      
      return acc
    } catch {
      return acc
    }
  }, {} as Record<string, { month: string, total: number, towerJumps: number, date: Date }>)

  const sortedTimeSeriesData = Object.values(timeSeriesData)
    .sort((a, b) => a.date.getTime() - b.date.getTime())
    .map(({ month, total, towerJumps }) => ({
      month,
      total,
      towerJumps,
      towerJumpRate: total > 0 ? (towerJumps / total) * 100 : 0
    }))

  const COLORS = ['#16a34a', '#dc2626', '#2563eb', '#ca8a04', '#7c3aed']

  return (
    <div className="space-y-8">
      {/* State Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-card p-6 rounded-lg border shadow-sm">
          <h3 className="text-lg font-semibold mb-4">Location Distribution by State</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={stateData}
                cx="50%"
                cy="50%"
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
                label={({ name, percentage }) => `${name}: ${percentage}%`}
              >
                {stateData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-card p-6 rounded-lg border shadow-sm">
          <h3 className="text-lg font-semibold mb-4">Tower Jumps vs Valid Periods</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={towerJumpData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count">
                {towerJumpData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.fill} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Confidence Distribution */}
      <div className="bg-card p-6 rounded-lg border shadow-sm">
        <h3 className="text-lg font-semibold mb-4">Confidence Score Distribution</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={confidenceData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip 
              formatter={(value: number) => [`${value} periods`, 'Count']}
            />
            <Bar dataKey="count">
              {confidenceData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.fill} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Time Series Analysis */}
      {sortedTimeSeriesData.length > 1 && (
        <div className="bg-card p-6 rounded-lg border shadow-sm">
          <h3 className="text-lg font-semibold mb-4">Tower Jump Rate Over Time</h3>
          <ResponsiveContainer width="100%" height={300}>
            <ComposedChart data={sortedTimeSeriesData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis yAxisId="left" orientation="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip 
                formatter={(value: number, name: string) => {
                  if (name === 'towerJumpRate') {
                    return [`${value.toFixed(1)}%`, 'Tower Jump Rate']
                  }
                  return [value, name === 'total' ? 'Total Periods' : 'Tower Jumps']
                }}
              />
              <Bar yAxisId="left" dataKey="total" fill="#3b82f6" name="total" />
              <Bar yAxisId="left" dataKey="towerJumps" fill="#dc2626" name="towerJumps" />
              <Line 
                yAxisId="right" 
                type="monotone" 
                dataKey="towerJumpRate" 
                stroke="#ca8a04" 
                strokeWidth={3}
                dot={{ r: 4 }}
                name="towerJumpRate"
              />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Summary Statistics */}
      <div className="bg-muted/50 p-6 rounded-lg border">
        <h3 className="text-lg font-semibold mb-4">Statistical Summary</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div className="text-center p-4 bg-card rounded-lg">
            <div className="font-medium text-muted-foreground">Avg Confidence</div>
            <div className="text-2xl font-bold text-primary">
              {(data.reduce((sum, d) => sum + d.confidence_percentage, 0) / data.length).toFixed(1)}%
            </div>
          </div>
          <div className="text-center p-4 bg-card rounded-lg">
            <div className="font-medium text-muted-foreground">Avg Movement</div>
            <div className="text-2xl font-bold text-primary">
              {(data.filter(d => d.movement_distance_km > 0)
                .reduce((sum, d) => sum + d.movement_distance_km, 0) / 
                data.filter(d => d.movement_distance_km > 0).length || 0).toFixed(1)} km
            </div>
          </div>
          <div className="text-center p-4 bg-card rounded-lg">
            <div className="font-medium text-muted-foreground">Periods with Coords</div>
            <div className="text-2xl font-bold text-primary">
              {data.filter(d => d.dominant_coordinates !== '0.000000,0.000000').length}
            </div>
          </div>
          <div className="text-center p-4 bg-card rounded-lg">
            <div className="font-medium text-muted-foreground">Avg Records/Period</div>
            <div className="text-2xl font-bold text-primary">
              {(data.reduce((sum, d) => sum + d.original_records_count, 0) / data.length).toFixed(1)}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}