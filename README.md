# Tower Jumps Detection System

## Comprehensive Solution for Mobile Carrier Location Intelligence

A comprehensive system for detecting false location readings caused by cell tower triangulation inaccuracies near geographical borders. This solution provides a production-ready analysis platform for identifying tower jumps in mobile carrier data.

## 🎯 Challenge Overview

Mobile subscribers near state/country borders experience "tower jumps" - rapid location switches between jurisdictions due to cell tower triangulation imprecision. This system analyzes mobile carrier data to identify these anomalies and provide accurate location estimates with confidence levels.

## 🚀 Features

### Core Analysis Engine
- **Physics-Based Detection**: Identifies impossible movements (>200 km/h by default)
- **Multi-Factor Scoring**: Combines geographic, temporal, and signal consistency
- **Confidence Calibration**: Bayesian probability updates with 0-100% confidence scores
- **Temporal Clustering**: DBSCAN-based period segmentation for coherent analysis

### Web Dashboard (React + shadcn/ui)
- Interactive map visualization with Leaflet integration
- Analytics charts and statistical summaries
- Responsive design with modern UI components
- File upload and processing with real-time updates
- Detailed period-by-period analysis tables

### Command-Line Interface
- Batch processing capabilities for large datasets
- Configurable parameters via command-line arguments
- Verbose logging and processing statistics
- Automated CSV export with comprehensive results

## 📁 Project Structure

```
tower-jumps-challenge/
├── README.md                         # This file
├── DELIVERABLES.md                   # Project deliverables documentation
├── requirements.txt                  # Python dependencies
├── analyze_tower_jumps.py           # CLI interface
├── requirements.txt                  # Python dependencies
├── john_doe_tower_jumps_analysis.csv # Sample analysis results
├── integration_test_output.csv       # Integration test results
├── 20250709 4245337_CarrierData (new).csv # Sample input data
│
├── tower_jumps/                     # Core Python package
│   ├── __init__.py
│   ├── core/                        # Analysis algorithms
│   │   ├── __init__.py
│   │   ├── data_processor.py        # Data loading & preprocessing
│   │   └── tower_jump_detector.py   # Main detection algorithm
│   └── ui/                          # Desktop application
│       ├── __init__.py
│       └── main_application.py      # tkinter GUI
│
├── tower_jumps_env/                 # Python virtual environment (created during setup)
│
└── tower-jumps-ui/                  # React web application
    ├── package.json                 # Node.js dependencies
    ├── next.config.js              # Next.js configuration
    ├── tailwind.config.ts          # Tailwind CSS config
    ├── app/                        # Next.js app router
    │   ├── layout.tsx              # App layout
    │   ├── page.tsx               # Main dashboard page
    │   └── globals.css            # Global styles
    ├── components/                 # React components
    │   ├── ui/                    # shadcn/ui components
    │   │   ├── button.tsx         # Button component
    │   │   ├── card.tsx           # Card component
    │   │   └── tabs.tsx           # Tabs component
    │   ├── MapView.tsx            # Interactive map
    │   ├── AnalyticsCharts.tsx    # Data visualization
    │   └── DetailsTable.tsx       # Data table component
    └── lib/
        └── utils.ts               # Utility functions
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+ with pip
- Node.js 16+ with npm (for React app)
- Git

### Python Environment Setup
```bash
# Navigate to the project directory
cd tower-jumps-challenge

# Create and activate virtual environment
python3 -m venv tower_jumps_env
source tower_jumps_env/bin/activate  # On Windows: tower_jumps_env\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Verify installation by checking CLI help
python analyze_tower_jumps.py --help
```

### React App Setup
```bash
cd tower-jumps-ui
npm install
npm run dev  # Starts development server on http://localhost:3000
```

## 🚀 Usage

### Method 1: Command Line Analysis
```bash
# Activate virtual environment
source tower_jumps_env/bin/activate

# Basic analysis with default parameters
python analyze_tower_jumps.py "your_data.csv"

# Specify custom output file
python analyze_tower_jumps.py "your_data.csv" -o "results.csv" --verbose

# With custom parameters
python analyze_tower_jumps.py "your_data.csv" \
  --max-speed 150 \
  --confidence-threshold 0.8 \
  --output "custom_results.csv" \
  --verbose

# Example with included sample data
python analyze_tower_jumps.py "20250709 4245337_CarrierData (new).csv" \
  --output "john_doe_analysis.csv" \
  --verbose

# Note: The project includes sample data files:
# - "20250709 4245337_CarrierData (new).csv" - Original carrier data
# - "john_doe_tower_jumps_analysis.csv" - Pre-processed analysis results
```

### Method 2: Web Dashboard
```bash
cd tower-jumps-ui
npm run dev
# Open http://localhost:3000 in your browser
# Upload CSV analysis results for interactive visualization
```

## 📊 Sample Results

The project includes sample analysis results from processing the included dataset. Analysis of John Doe's dataset (96,561 records from `20250709 4245337_CarrierData (new).csv`):

```
TOWER JUMPS ANALYSIS COMPLETED
==================================================
Records Processed: 96,561
Processing Time: 3.06 seconds
Total Periods: 82
Tower Jumps Detected: 17
Tower Jump Rate: 20.7%
Average Confidence: 80.8%

Data Quality:
Coordinate Coverage: 66.9%
Date Span: 729 days
Primary States: Connecticut, New York, Florida, Kentucky, Pennsylvania
```

### Key Detection Examples:
- **Jan 3, 2022**: Rapid NY ↔ CT transitions (4 tower jumps in 8 hours)
- **Physics Violations**: 1,745 km movement in 0 minutes (NY → FL)
- **Ping-Pong Patterns**: Back-and-forth state changes within short timeframes
- **Border Ambiguity**: Low confidence periods near state boundaries

## 🧮 Algorithm Details

### Detection Methodology
1. **Temporal Clustering**: Group records into coherent time periods using gap analysis
2. **Geographic Analysis**: Calculate dominant coordinates and consistency scores
3. **Physics Validation**: Flag movements requiring >200 km/h travel speed
4. **Pattern Recognition**: Detect ping-pong behaviors and rapid state changes
5. **Confidence Scoring**: Multi-factor weighted analysis:
   - Geographic consistency (30%)
   - Physics validation (30%) 
   - Temporal stability (20%)
   - Signal quality (20%)

### Configuration Parameters
- `max_realistic_speed_kmh`: Maximum believable travel speed (default: 200)
- `confidence_threshold`: Tower jump detection threshold (default: 0.7)
- `min_period_duration_minutes`: Minimum coherent period length (default: 5)
- `border_proximity_threshold_km`: Uncertainty zone near borders (default: 10)

## 📈 Output Format

### CSV Results Schema
| Column | Description | Example |
|--------|-------------|---------|
| `start_time` | Period start timestamp | `01/03/22 15:05` |
| `end_time` | Period end timestamp | `01/03/22 16:37` |
| `state` | Determined location state | `New York` |
| `tower_jump` | Detection result (yes/no) | `yes` |
| `confidence_percentage` | Confidence level (0-100%) | `76.1` |
| `original_records_count` | Source records in period | `14` |
| `dominant_coordinates` | Primary lat/long | `40.856280,-73.522710` |
| `movement_distance_km` | Distance from previous period | `29.97` |
| `time_gap_minutes` | Time since previous period | `75.0` |
| `signal_diversity` | Cell type variety score | `2` |
| `coordinate_consistency` | Internal consistency score | `0.892` |

## 🎛️ Web Dashboard Features

### Interactive Map View
- **Geographic Visualization**: All location periods plotted on interactive map
- **Color Coding**: Red markers for tower jumps, green for valid locations
- **Detailed Popups**: Click markers for period details and detection reasoning
- **Auto-Zoom**: Automatically fits map bounds to data extent

### Analytics Dashboard
- **State Distribution**: Pie chart showing location coverage by state
- **Confidence Metrics**: Bar charts of confidence score distributions  
- **Time Series Analysis**: Tower jump rates over time
- **Movement Patterns**: Scatter plot correlating distance vs confidence
- **Statistical Summary**: Key metrics and processing statistics

### Data Table View
- **Sortable Columns**: Click column headers to sort results
- **Visual Indicators**: Color-coded confidence levels and tower jump status
- **Responsive Design**: Adapts to different screen sizes
- **Export Ready**: View results before exporting to CSV

## 🔧 Development & Testing

### CLI Parameters

The CLI script supports the following parameters:

```bash
python analyze_tower_jumps.py [INPUT_FILE] [OPTIONS]

Positional Arguments:
  INPUT_FILE              Path to input CSV file with carrier data

Options:
  -o, --output OUTPUT     Output CSV file path (default: results_TIMESTAMP.csv)
  --max-speed SPEED       Maximum realistic speed in km/h (default: 200)
  --confidence-threshold THRESHOLD  Confidence threshold for detection (default: 0.7)
  -v, --verbose           Enable verbose logging
  -h, --help              Show help message
```

### Running Tests
```bash
# Activate virtual environment
source tower_jumps_env/bin/activate

# Test with sample data
python analyze_tower_jumps.py "20250709 4245337_CarrierData (new).csv" --verbose

# Quick validation test
python analyze_tower_jumps.py "john_doe_tower_jumps_analysis.csv" \
  --output "validation_test.csv"
```

### Code Quality
- **Type Hints**: Full typing support in Python modules
- **Documentation**: Comprehensive docstrings and comments
- **Error Handling**: Robust exception handling and user feedback
- **Performance**: Optimized for datasets with 100K+ records
- **Memory Efficiency**: Streaming processing for large files

## 📋 System Requirements

### Minimum Requirements
- **Python**: 3.8+
- **Memory**: 1GB RAM for typical datasets (<100K records)
- **Storage**: 50MB for installation + dataset size
- **OS**: Windows 10+, macOS 10.14+, or Linux

### Recommended Environment
- **Python**: 3.10+
- **Memory**: 4GB+ RAM for large datasets (>500K records)
- **CPU**: Multi-core processor for faster processing
- **Display**: 1920x1080+ for optimal UI experience

### Dependencies
- **Core**: pandas, numpy, scikit-learn
- **Geospatial**: Basic coordinate calculations (no external GIS dependencies)
- **UI**: tkinter (included with Python), React/Next.js (for web app)
- **Optional**: matplotlib, plotly for additional visualizations

## 🐛 Known Limitations

### Data Requirements
- CSV input format with specific column structure required
- Coordinate data quality affects analysis accuracy
- Timestamp parsing assumes MM/DD/YY HH:MM format

### Algorithm Limitations
- Physics-based detection assumes ground transportation
- Border proximity calculations use approximate distances
- Confidence scoring may require calibration for different use cases

### Performance Considerations
- Processing time scales linearly with dataset size
- Memory usage increases with coordinate density
- Very large datasets (>1M records) may require streaming implementation

## 🔮 Future Enhancements

### Algorithm Improvements
- Machine learning models for pattern recognition
- Historical user behavior modeling
- Environmental factor integration (weather, terrain)
- Real-time processing capabilities

### Interface Enhancements
- Batch processing interface for multiple files
- Advanced filtering and search capabilities
- Export to additional formats (KML, GeoJSON)
- API endpoints for programmatic access

### Integration Features
- Database connectivity for persistent storage
- Integration with mapping APIs for enhanced visualization
- Real-time data streaming support
- Multi-user collaboration features

## 📄 License & Attribution

This project demonstrates advanced data analysis techniques for mobile carrier location intelligence.

**Technologies Used:**
- **Backend**: Python, pandas, numpy, scikit-learn, tkinter
- **Frontend**: React, Next.js, TypeScript, shadcn/ui, Leaflet, Recharts  
- **Development**: Git, virtual environments, modern development practices

For questions, issues, or contributions, please refer to the project repository and documentation.
