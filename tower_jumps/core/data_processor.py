"""
Data Processor Module

Handles CSV parsing, validation, and preprocessing for tower jumps analysis.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataProcessor:
    """
    Core data processing engine for carrier location data.
    
    Responsibilities:
    - CSV parsing and validation
    - Data cleaning and preprocessing
    - Coordinate standardization
    - Timestamp normalization
    """
    
    def __init__(self):
        self.raw_data: Optional[pd.DataFrame] = None
        self.processed_data: Optional[pd.DataFrame] = None
        self.data_quality_report: Dict = {}
        
    def load_csv(self, file_path: str) -> pd.DataFrame:
        """
        Load and validate CSV carrier data.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            DataFrame with validated and cleaned data
            
        Raises:
            ValueError: If file format is invalid
            FileNotFoundError: If file doesn't exist
        """
        try:
            logger.info(f"Loading CSV file: {file_path}")
            
            # Load with proper data types
            df = pd.read_csv(
                file_path,
                dtype={
                    'Page': 'Int64',
                    'Item': 'Int64', 
                    'Latitude': 'float64',
                    'Longitude': 'float64'
                },
                parse_dates=['UTCDateTime', 'LocalDateTime'],
                date_parser=self._parse_datetime
            )
            
            logger.info(f"Loaded {len(df)} records")
            
            # Validate required columns
            required_columns = [
                'Page', 'Item', 'UTCDateTime', 'LocalDateTime',
                'Latitude', 'Longitude', 'State', 'CellType'
            ]
            
            missing_columns = set(required_columns) - set(df.columns)
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            self.raw_data = df
            return self._preprocess_data(df)
            
        except Exception as e:
            logger.error(f"Error loading CSV: {str(e)}")
            raise
    
    def _parse_datetime(self, date_string: str) -> Optional[datetime]:
        """Parse datetime strings with multiple format support."""
        if pd.isna(date_string) or date_string == '':
            return None
            
        formats = [
            '%m/%d/%y %H:%M',
            '%m/%d/%Y %H:%M',
            '%Y-%m-%d %H:%M:%S',
            '%m/%d/%y %H:%M:%S'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_string, fmt)
            except ValueError:
                continue
                
        logger.warning(f"Could not parse datetime: {date_string}")
        return None
    
    def _preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess raw data for analysis.
        
        Args:
            df: Raw DataFrame
            
        Returns:
            Preprocessed DataFrame
        """
        logger.info("Preprocessing data...")
        
        processed_df = df.copy()
        
        # Generate data quality report
        self._generate_quality_report(processed_df)
        
        # Clean coordinates
        processed_df = self._clean_coordinates(processed_df)
        
        # Standardize timestamps
        processed_df = self._standardize_timestamps(processed_df)
        
        # Add derived fields
        processed_df = self._add_derived_fields(processed_df)
        
        # Sort by timestamp
        processed_df = processed_df.sort_values('UTCDateTime').reset_index(drop=True)
        
        self.processed_data = processed_df
        logger.info(f"Preprocessing complete. {len(processed_df)} records processed")
        
        return processed_df
    
    def _clean_coordinates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate coordinate data."""
        df = df.copy()
        
        # Mark invalid coordinates
        df['has_valid_coords'] = (
            (df['Latitude'] != 0) & 
            (df['Longitude'] != 0) & 
            (df['Latitude'].notna()) & 
            (df['Longitude'].notna()) &
            (df['Latitude'].abs() <= 90) &
            (df['Longitude'].abs() <= 180)
        )
        
        # Log coordinate quality
        valid_coords = df['has_valid_coords'].sum()
        total_records = len(df)
        coord_quality = valid_coords / total_records if total_records > 0 else 0
        
        logger.info(f"Coordinate quality: {valid_coords}/{total_records} ({coord_quality:.1%})")
        
        return df
    
    def _standardize_timestamps(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize timestamp formats and handle timezone issues."""
        df = df.copy()
        
        # Ensure UTC timestamps are properly handled
        df['timestamp_unix'] = df['UTCDateTime'].apply(
            lambda x: x.timestamp() if pd.notna(x) else np.nan
        )
        
        # Calculate time gaps between consecutive records
        df['time_gap_minutes'] = df['timestamp_unix'].diff() / 60.0
        
        # Mark records with reasonable time gaps (< 24 hours)
        df['reasonable_time_gap'] = (
            (df['time_gap_minutes'] <= 1440) |  # 24 hours
            (df['time_gap_minutes'].isna())     # First record
        )
        
        return df
    
    def _add_derived_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add derived fields for analysis."""
        df = df.copy()
        
        # Add record sequence number
        df['record_sequence'] = range(len(df))
        
        # Calculate distances between consecutive valid coordinates
        df['distance_from_previous_km'] = np.nan
        
        valid_coord_mask = df['has_valid_coords']
        valid_coords_df = df[valid_coord_mask].copy()
        
        if len(valid_coords_df) > 1:
            for i in range(1, len(valid_coords_df)):
                prev_idx = valid_coords_df.index[i-1]
                curr_idx = valid_coords_df.index[i]
                
                distance = self._calculate_haversine_distance(
                    valid_coords_df.loc[prev_idx, 'Latitude'],
                    valid_coords_df.loc[prev_idx, 'Longitude'],
                    valid_coords_df.loc[curr_idx, 'Latitude'],
                    valid_coords_df.loc[curr_idx, 'Longitude']
                )
                
                df.loc[curr_idx, 'distance_from_previous_km'] = distance
        
        # Flag potential rapid movements (>200 km/h)
        df['potential_rapid_movement'] = False
        mask = (
            (df['distance_from_previous_km'] > 0) &
            (df['time_gap_minutes'] > 0) &
            (df['distance_from_previous_km'] / (df['time_gap_minutes'] / 60) > 200)
        )
        df.loc[mask, 'potential_rapid_movement'] = True
        
        return df
    
    def _calculate_haversine_distance(self, lat1: float, lon1: float, 
                                     lat2: float, lon2: float) -> float:
        """
        Calculate the great circle distance between two points on Earth.
        
        Args:
            lat1, lon1: First point coordinates
            lat2, lon2: Second point coordinates
            
        Returns:
            Distance in kilometers
        """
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
        
        # Earth's radius in kilometers
        r = 6371
        
        return c * r
    
    def _generate_quality_report(self, df: pd.DataFrame) -> None:
        """Generate comprehensive data quality report."""
        total_records = len(df)
        
        self.data_quality_report = {
            'total_records': total_records,
            'date_range': {
                'start': df['UTCDateTime'].min() if 'UTCDateTime' in df else None,
                'end': df['UTCDateTime'].max() if 'UTCDateTime' in df else None
            },
            'coordinate_quality': {
                'valid_coordinates': ((df['Latitude'] != 0) & 
                                    (df['Longitude'] != 0) & 
                                    (df['Latitude'].notna()) & 
                                    (df['Longitude'].notna())).sum(),
                'missing_coordinates': ((df['Latitude'] == 0) | 
                                      (df['Longitude'] == 0) | 
                                      (df['Latitude'].isna()) | 
                                      (df['Longitude'].isna())).sum()
            },
            'state_distribution': df['State'].value_counts().to_dict() if 'State' in df else {},
            'cell_type_distribution': df['CellType'].value_counts().to_dict() if 'CellType' in df else {},
            'missing_data': {
                col: df[col].isna().sum() for col in df.columns
            }
        }
        
        logger.info(f"Data quality report generated: {total_records} records analyzed")
    
    def get_quality_summary(self) -> Dict:
        """Get data quality summary for reporting."""
        if not self.data_quality_report:
            return {}
            
        return {
            'records_processed': self.data_quality_report['total_records'],
            'coordinate_coverage': (
                self.data_quality_report['coordinate_quality']['valid_coordinates'] /
                self.data_quality_report['total_records']
            ) if self.data_quality_report['total_records'] > 0 else 0,
            'primary_states': list(self.data_quality_report['state_distribution'].keys())[:5],
            'date_span_days': (
                (self.data_quality_report['date_range']['end'] - 
                 self.data_quality_report['date_range']['start']).days
            ) if all(self.data_quality_report['date_range'].values()) else 0
        }
    
    def export_processed_data(self, output_path: str) -> None:
        """Export processed data for further analysis."""
        if self.processed_data is None:
            raise ValueError("No processed data available. Run load_csv() first.")
            
        self.processed_data.to_csv(output_path, index=False)
        logger.info(f"Processed data exported to: {output_path}")