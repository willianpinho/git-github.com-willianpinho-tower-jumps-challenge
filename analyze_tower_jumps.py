#!/usr/bin/env python3
"""
Command-line interface for Tower Jumps Analysis

Quick analysis script for command-line usage without GUI.
"""

import sys
import os
from pathlib import Path
import argparse
import logging
import time

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from tower_jumps.core.data_processor import DataProcessor
from tower_jumps.core.tower_jump_detector import TowerJumpDetector

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Tower Jumps Detection System - Command Line Interface'
    )
    
    parser.add_argument(
        'input_file',
        help='Path to input CSV file with carrier data'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output CSV file path (default: results_TIMESTAMP.csv)',
        default=None
    )
    
    parser.add_argument(
        '--max-speed',
        type=float,
        default=200,
        help='Maximum realistic speed in km/h (default: 200)'
    )
    
    parser.add_argument(
        '--confidence-threshold',
        type=float,
        default=0.7,
        help='Confidence threshold for tower jump detection (default: 0.7)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Validate input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        sys.exit(1)
    
    if not input_path.suffix.lower() == '.csv':
        logger.error(f"Input file must be a CSV file: {input_path}")
        sys.exit(1)
    
    # Generate output path if not specified
    if args.output is None:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        output_path = f"tower_jumps_results_{timestamp}.csv"
    else:
        output_path = args.output
    
    logger.info("Starting Tower Jumps Analysis")
    logger.info(f"Input file: {input_path}")
    logger.info(f"Output file: {output_path}")
    logger.info(f"Max speed: {args.max_speed} km/h")
    logger.info(f"Confidence threshold: {args.confidence_threshold}")
    
    try:
        # Initialize processors
        config = {
            'max_realistic_speed_kmh': args.max_speed,
            'confidence_threshold': args.confidence_threshold
        }
        
        data_processor = DataProcessor()
        tower_detector = TowerJumpDetector(config)
        
        # Process data
        logger.info("Loading and preprocessing data...")
        processed_data = data_processor.load_csv(str(input_path))
        
        # Run analysis
        logger.info("Performing tower jump analysis...")
        analysis_results = tower_detector.analyze_dataset(processed_data)
        
        # Export results
        logger.info("Exporting results...")
        tower_detector.export_results_to_csv(analysis_results, output_path)
        
        # Print summary
        summary = analysis_results.summary_stats
        metadata = analysis_results.processing_metadata
        
        print("\n" + "="*50)
        print("TOWER JUMPS ANALYSIS COMPLETED")
        print("="*50)
        print(f"Records Processed: {metadata['records_processed']:,}")
        print(f"Processing Time: {metadata['processing_time_seconds']:.2f} seconds")
        print(f"Total Periods: {summary['total_periods']:,}")
        print(f"Tower Jumps Detected: {summary['tower_jumps_detected']:,}")
        print(f"Tower Jump Rate: {summary['tower_jump_rate']:.1%}")
        print(f"Average Confidence: {summary['average_confidence']:.1%}")
        print(f"\nResults exported to: {output_path}")
        
        # Data quality summary
        quality = data_processor.get_quality_summary()
        print(f"\nData Quality:")
        print(f"Coordinate Coverage: {quality.get('coordinate_coverage', 0):.1%}")
        print(f"Date Span: {quality.get('date_span_days', 0)} days")
        print(f"Primary States: {', '.join(quality.get('primary_states', []))}")
        
        logger.info("Analysis completed successfully")
        
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()