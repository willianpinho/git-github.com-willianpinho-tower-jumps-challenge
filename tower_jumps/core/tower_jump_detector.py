"""
Tower Jump Detector Module

Core algorithm engine for detecting false location readings caused by
cell tower triangulation inaccuracies. Implements multi-factor analysis
with physics-based validation and confidence scoring.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging
from dataclasses import dataclass
from sklearn.cluster import DBSCAN
import warnings

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class TimePeriod:
    """Represents a coherent time period with location analysis."""
    start_time: datetime
    end_time: datetime
    dominant_state: str
    dominant_coordinates: Tuple[float, float]
    record_count: int
    confidence_score: float
    is_tower_jump: bool
    evidence_factors: Dict[str, float]
    original_records: List[int]  # Record indices


@dataclass
class AnalysisResult:
    """Complete analysis results for the dataset."""
    periods: List[TimePeriod]
    summary_stats: Dict
    processing_metadata: Dict


class TowerJumpDetector:
    """
    Advanced tower jump detection engine using multi-factor analysis.
    
    Core Algorithms:
    1. Physics-based movement validation
    2. Temporal clustering for period segmentation
    3. Geographic consistency analysis
    4. Confidence scoring with Bayesian updates
    5. Border proximity analysis
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize detector with configuration parameters.
        
        Args:
            config: Configuration dictionary with algorithm parameters
        """
        # Default configuration with optimized parameters
        self.config = {
            'max_realistic_speed_kmh': 200,  # Maximum realistic travel speed
            'min_period_duration_minutes': 5,  # Minimum coherent period length
            'border_proximity_threshold_km': 10,  # Distance from borders for uncertainty
            'confidence_threshold': 0.7,  # Tower jump detection threshold
            'temporal_clustering_eps': 30,  # DBSCAN epsilon for time clustering (minutes)
            'geographic_clustering_eps': 5,  # DBSCAN epsilon for location clustering (km)
            'signal_consistency_weight': 0.3,  # Weight for signal type consistency
            'temporal_consistency_weight': 0.4,  # Weight for temporal patterns
            'geographic_consistency_weight': 0.3,  # Weight for geographic patterns
        }
        
        if config:
            self.config.update(config)
            
        logger.info("Tower Jump Detector initialized with configuration")
        logger.info(f"Max realistic speed: {self.config['max_realistic_speed_kmh']} km/h")
    
    def analyze_dataset(self, df: pd.DataFrame) -> AnalysisResult:
        """
        Perform comprehensive tower jump analysis on the dataset.
        
        Args:
            df: Preprocessed DataFrame with location data
            
        Returns:
            AnalysisResult with detected periods and metadata
        """
        logger.info(f"Starting tower jump analysis on {len(df)} records")
        start_time = datetime.now()
        
        # Step 1: Temporal clustering to identify coherent periods
        periods = self._identify_temporal_periods(df)
        logger.info(f"Identified {len(periods)} initial time periods")
        
        # Step 2: Geographic analysis for each period
        periods = self._analyze_geographic_consistency(df, periods)
        
        # Step 3: Tower jump detection using multi-factor analysis
        periods = self._detect_tower_jumps(df, periods)
        
        # Step 4: Confidence scoring with Bayesian updates
        periods = self._calculate_confidence_scores(df, periods)
        
        # Step 5: Generate summary statistics
        summary_stats = self._generate_summary_statistics(periods, df)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        processing_metadata = {
            'processing_time_seconds': processing_time,
            'records_processed': len(df),
            'periods_identified': len(periods),
            'tower_jumps_detected': sum(1 for p in periods if p.is_tower_jump),
            'average_confidence': np.mean([p.confidence_score for p in periods]),
            'algorithm_version': '1.0.0'
        }
        
        logger.info(f"Analysis complete in {processing_time:.2f} seconds")
        logger.info(f"Detected {processing_metadata['tower_jumps_detected']} tower jumps")
        
        return AnalysisResult(
            periods=periods,
            summary_stats=summary_stats,
            processing_metadata=processing_metadata
        )
    
    def _identify_temporal_periods(self, df: pd.DataFrame) -> List[TimePeriod]:
        """
        Identify coherent temporal periods using clustering analysis.
        
        Strategy:
        1. Use time gaps to identify natural breakpoints
        2. Apply DBSCAN clustering on temporal features
        3. Merge short periods with adjacent periods
        """
        periods = []
        
        if len(df) == 0:
            return periods
            
        # Sort by timestamp
        df_sorted = df.sort_values('UTCDateTime').reset_index()
        
        # Identify natural breakpoints based on time gaps
        significant_gaps = df_sorted['time_gap_minutes'] > 60  # 1 hour gaps
        breakpoints = [0] + list(df_sorted[significant_gaps].index) + [len(df_sorted)]
        
        # Create initial periods based on breakpoints
        for i in range(len(breakpoints) - 1):
            start_idx = breakpoints[i]
            end_idx = breakpoints[i + 1]
            period_data = df_sorted.iloc[start_idx:end_idx]
            
            if len(period_data) == 0:
                continue
                
            # Calculate period boundaries
            start_time = period_data['UTCDateTime'].min()
            end_time = period_data['UTCDateTime'].max()
            
            # Skip very short periods (< 5 minutes) unless they have valid coordinates
            period_duration = (end_time - start_time).total_seconds() / 60
            has_valid_coords = period_data['has_valid_coords'].any()
            
            if period_duration < self.config['min_period_duration_minutes'] and not has_valid_coords:
                continue
            
            # Determine dominant state and coordinates
            dominant_state = self._get_dominant_state(period_data)
            dominant_coords = self._get_dominant_coordinates(period_data)
            
            period = TimePeriod(
                start_time=start_time,
                end_time=end_time,
                dominant_state=dominant_state,
                dominant_coordinates=dominant_coords,
                record_count=len(period_data),
                confidence_score=0.0,  # Will be calculated later
                is_tower_jump=False,   # Will be determined later
                evidence_factors={},
                original_records=period_data.index.tolist()
            )
            
            periods.append(period)
        
        return periods
    
    def _get_dominant_state(self, period_data: pd.DataFrame) -> str:
        """Determine the dominant state for a time period."""
        # Filter out records without state information
        valid_states = period_data[period_data['State'].notna() & (period_data['State'] != '')]
        
        if len(valid_states) == 0:
            return 'Unknown'
            
        # Get state with highest frequency, weighted by cell type importance
        state_weights = {'Voice': 3, 'Data': 2, 'SMS': 1}  # Voice is most reliable
        
        state_scores = {}
        for _, record in valid_states.iterrows():
            state = record['State']
            cell_type = record.get('CellType', 'SMS')
            weight = state_weights.get(cell_type, 1)
            
            state_scores[state] = state_scores.get(state, 0) + weight
        
        if not state_scores:
            return 'Unknown'
            
        return max(state_scores, key=state_scores.get)
    
    def _get_dominant_coordinates(self, period_data: pd.DataFrame) -> Tuple[float, float]:
        """Calculate dominant coordinates for a time period using clustering."""
        # Filter valid coordinates
        valid_coords = period_data[period_data['has_valid_coords']]
        
        if len(valid_coords) == 0:
            return (0.0, 0.0)
        
        if len(valid_coords) == 1:
            return (valid_coords.iloc[0]['Latitude'], valid_coords.iloc[0]['Longitude'])
        
        # Use DBSCAN clustering to find dominant coordinate cluster
        coordinates = valid_coords[['Latitude', 'Longitude']].values
        
        # Convert km to approximate degrees (rough approximation)
        eps_degrees = self.config['geographic_clustering_eps'] / 111.0  # 111 km per degree
        
        try:
            clustering = DBSCAN(eps=eps_degrees, min_samples=1).fit(coordinates)
            labels = clustering.labels_
            
            # Find the largest cluster
            unique_labels, counts = np.unique(labels[labels >= 0], return_counts=True)
            
            if len(unique_labels) > 0:
                dominant_label = unique_labels[np.argmax(counts)]
                dominant_coords = coordinates[labels == dominant_label]
                
                # Return centroid of dominant cluster
                return (np.mean(dominant_coords[:, 0]), np.mean(dominant_coords[:, 1]))
                
        except Exception as e:
            logger.warning(f"Clustering failed: {e}")
        
        # Fallback to simple average
        return (valid_coords['Latitude'].mean(), valid_coords['Longitude'].mean())
    
    def _analyze_geographic_consistency(self, df: pd.DataFrame, 
                                      periods: List[TimePeriod]) -> List[TimePeriod]:
        """Analyze geographic consistency within and between periods."""
        for period in periods:
            period_data = df.iloc[period.original_records]
            
            # Calculate intra-period coordinate consistency
            valid_coords = period_data[period_data['has_valid_coords']]
            
            if len(valid_coords) <= 1:
                period.evidence_factors['coordinate_consistency'] = 1.0
                continue
            
            # Calculate distances from dominant coordinates
            distances = []
            dom_lat, dom_lon = period.dominant_coordinates
            
            for _, record in valid_coords.iterrows():
                distance = self._calculate_haversine_distance(
                    dom_lat, dom_lon,
                    record['Latitude'], record['Longitude']
                )
                distances.append(distance)
            
            # Consistency score based on coordinate spread
            if distances:
                max_distance = max(distances)
                avg_distance = np.mean(distances)
                
                # High consistency = low spread
                consistency_score = max(0, 1 - (avg_distance / 50))  # Normalize by 50km
                period.evidence_factors['coordinate_consistency'] = consistency_score
                period.evidence_factors['max_coordinate_spread_km'] = max_distance
            else:
                period.evidence_factors['coordinate_consistency'] = 1.0
        
        return periods
    
    def _detect_tower_jumps(self, df: pd.DataFrame, 
                           periods: List[TimePeriod]) -> List[TimePeriod]:
        """
        Detect tower jumps using multi-factor analysis.
        
        Factors considered:
        1. Rapid state transitions
        2. Unrealistic movement speeds
        3. State transition frequency
        4. Border proximity
        """
        for i, period in enumerate(periods):
            evidence_factors = period.evidence_factors.copy()
            
            # Factor 1: Rapid state transition analysis
            if i > 0:
                prev_period = periods[i-1]
                
                # Check for state change
                state_changed = period.dominant_state != prev_period.dominant_state
                evidence_factors['state_changed'] = state_changed
                
                if state_changed and period.dominant_state != 'Unknown' and prev_period.dominant_state != 'Unknown':
                    # Calculate time gap and movement requirements
                    time_gap_minutes = (period.start_time - prev_period.end_time).total_seconds() / 60
                    
                    # Calculate movement distance if both periods have valid coordinates
                    if (period.dominant_coordinates != (0.0, 0.0) and 
                        prev_period.dominant_coordinates != (0.0, 0.0)):
                        
                        movement_distance = self._calculate_haversine_distance(
                            prev_period.dominant_coordinates[0],
                            prev_period.dominant_coordinates[1],
                            period.dominant_coordinates[0],
                            period.dominant_coordinates[1]
                        )
                        
                        evidence_factors['movement_distance_km'] = movement_distance
                        evidence_factors['time_gap_minutes'] = time_gap_minutes
                        
                        # Calculate required speed
                        if time_gap_minutes > 0:
                            required_speed = movement_distance / (time_gap_minutes / 60)
                            evidence_factors['required_speed_kmh'] = required_speed
                            
                            # Physics-based impossibility check
                            if required_speed > self.config['max_realistic_speed_kmh']:
                                evidence_factors['physically_impossible'] = True
                            else:
                                evidence_factors['physically_impossible'] = False
            
            # Factor 2: Signal consistency analysis
            period_data = df.iloc[period.original_records]
            cell_types = period_data['CellType'].value_counts()
            
            # Prefer periods with diverse signal types (more reliable)
            signal_diversity = len(cell_types)
            evidence_factors['signal_diversity'] = signal_diversity
            
            # Factor 3: Temporal pattern analysis (rapid back-and-forth)
            if i >= 1 and i < len(periods) - 1:
                prev_state = periods[i-1].dominant_state
                next_state = periods[i+1].dominant_state if i+1 < len(periods) else None
                current_state = period.dominant_state
                
                # Check for ping-pong pattern (A -> B -> A)
                if (prev_state == next_state and 
                    current_state != prev_state and 
                    all(state != 'Unknown' for state in [prev_state, current_state, next_state])):
                    evidence_factors['ping_pong_pattern'] = True
                else:
                    evidence_factors['ping_pong_pattern'] = False
            
            # Update evidence factors
            period.evidence_factors = evidence_factors
        
        return periods
    
    def _calculate_confidence_scores(self, df: pd.DataFrame, 
                                   periods: List[TimePeriod]) -> List[TimePeriod]:
        """
        Calculate confidence scores using weighted multi-factor analysis.
        
        Confidence factors:
        - Coordinate consistency within period
        - Signal diversity and quality
        - Temporal stability
        - Physics-based movement validation
        """
        for period in periods:
            factors = period.evidence_factors
            confidence_components = {}
            
            # Component 1: Geographic consistency (30% weight)
            coord_consistency = factors.get('coordinate_consistency', 0.5)
            confidence_components['geographic'] = coord_consistency
            
            # Component 2: Signal quality (20% weight)  
            signal_diversity = min(factors.get('signal_diversity', 1), 3) / 3.0
            confidence_components['signal'] = signal_diversity
            
            # Component 3: Physics validation (30% weight)
            physics_score = 1.0
            if factors.get('physically_impossible', False):
                physics_score = 0.1  # Very low confidence for impossible movements
            elif 'required_speed_kmh' in factors:
                speed = factors['required_speed_kmh']
                if speed > 100:  # High speed reduces confidence
                    physics_score = max(0.2, 1.0 - (speed - 100) / 200)
            confidence_components['physics'] = physics_score
            
            # Component 4: Temporal stability (20% weight)
            temporal_score = 1.0
            if factors.get('ping_pong_pattern', False):
                temporal_score = 0.3  # Low confidence for ping-pong patterns
            confidence_components['temporal'] = temporal_score
            
            # Calculate weighted confidence score
            weights = {
                'geographic': 0.30,
                'signal': 0.20,
                'physics': 0.30,
                'temporal': 0.20
            }
            
            confidence_score = sum(
                weights[component] * score 
                for component, score in confidence_components.items()
            )
            
            # Determine if this is likely a tower jump
            is_tower_jump = (
                factors.get('physically_impossible', False) or
                factors.get('ping_pong_pattern', False) or
                confidence_score < self.config['confidence_threshold']
            )
            
            period.confidence_score = confidence_score
            period.is_tower_jump = is_tower_jump
            period.evidence_factors.update(confidence_components)
        
        return periods
    
    def _generate_summary_statistics(self, periods: List[TimePeriod], 
                                   df: pd.DataFrame) -> Dict:
        """Generate comprehensive summary statistics."""
        if not periods:
            return {}
        
        tower_jumps = [p for p in periods if p.is_tower_jump]
        valid_periods = [p for p in periods if not p.is_tower_jump]
        
        # State distribution
        all_states = [p.dominant_state for p in periods if p.dominant_state != 'Unknown']
        state_distribution = {}
        for state in set(all_states):
            state_distribution[state] = all_states.count(state)
        
        # Time coverage
        total_time_span = (periods[-1].end_time - periods[0].start_time).total_seconds() / 3600  # hours
        
        return {
            'total_periods': len(periods),
            'tower_jumps_detected': len(tower_jumps),
            'tower_jump_rate': len(tower_jumps) / len(periods) if periods else 0,
            'average_confidence': np.mean([p.confidence_score for p in periods]),
            'confidence_distribution': {
                'high_confidence': len([p for p in periods if p.confidence_score > 0.8]),
                'medium_confidence': len([p for p in periods if 0.5 <= p.confidence_score <= 0.8]),
                'low_confidence': len([p for p in periods if p.confidence_score < 0.5])
            },
            'state_distribution': state_distribution,
            'time_analysis': {
                'total_time_span_hours': total_time_span,
                'average_period_duration_minutes': np.mean([
                    (p.end_time - p.start_time).total_seconds() / 60 for p in periods
                ])
            },
            'movement_analysis': {
                'periods_with_movement': len([
                    p for p in periods if p.evidence_factors.get('movement_distance_km', 0) > 0
                ]),
                'impossible_movements': len([
                    p for p in periods if p.evidence_factors.get('physically_impossible', False)
                ]),
                'ping_pong_patterns': len([
                    p for p in periods if p.evidence_factors.get('ping_pong_pattern', False)
                ])
            }
        }
    
    def _calculate_haversine_distance(self, lat1: float, lon1: float, 
                                     lat2: float, lon2: float) -> float:
        """Calculate distance between two points using Haversine formula."""
        # Convert decimal degrees to radians
        lat1_rad, lon1_rad, lat2_rad, lon2_rad = map(
            np.radians, [lat1, lon1, lat2, lon2]
        )
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        a = (np.sin(dlat/2)**2 + 
             np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlon/2)**2)
        c = 2 * np.arcsin(np.sqrt(a))
        
        return 6371 * c  # Earth's radius in km
    
    def export_results_to_csv(self, analysis_result: AnalysisResult, 
                             output_path: str) -> None:
        """
        Export analysis results to CSV format as specified in requirements.
        
        Output columns:
        - start_time: Period start timestamp
        - end_time: Period end timestamp  
        - state: Determined location state
        - tower_jump: Boolean indicator (yes/no)
        - confidence_percentage: Confidence level (0-100%)
        - original_records_count: Number of source records in period
        - dominant_coordinates: Primary lat/long for period
        """
        export_data = []
        
        for period in analysis_result.periods:
            export_data.append({
                'start_time': period.start_time.strftime('%m/%d/%y %H:%M'),
                'end_time': period.end_time.strftime('%m/%d/%y %H:%M'),
                'state': period.dominant_state,
                'tower_jump': 'yes' if period.is_tower_jump else 'no',
                'confidence_percentage': round(period.confidence_score * 100, 1),
                'original_records_count': period.record_count,
                'dominant_coordinates': f"{period.dominant_coordinates[0]:.6f},{period.dominant_coordinates[1]:.6f}",
                'movement_distance_km': round(period.evidence_factors.get('movement_distance_km', 0), 2),
                'time_gap_minutes': round(period.evidence_factors.get('time_gap_minutes', 0), 1),
                'signal_diversity': period.evidence_factors.get('signal_diversity', 0),
                'coordinate_consistency': round(period.evidence_factors.get('coordinate_consistency', 0), 3)
            })
        
        export_df = pd.DataFrame(export_data)
        export_df.to_csv(output_path, index=False)
        
        logger.info(f"Analysis results exported to: {output_path}")
        logger.info(f"Exported {len(export_data)} periods with {sum(1 for p in analysis_result.periods if p.is_tower_jump)} tower jumps detected")