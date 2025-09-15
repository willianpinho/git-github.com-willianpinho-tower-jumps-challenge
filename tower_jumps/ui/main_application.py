"""
Tower Jumps Analysis - Main Application

Simple desktop application for tower jumps detection analysis.
Built with tkinter for cross-platform compatibility.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import pandas as pd
import threading
from datetime import datetime
import sys
import os

# Add the parent directory to the path to import core modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.data_processor import DataProcessor
from core.tower_jump_detector import TowerJumpDetector


class TowerJumpsApp:
    """
    Main application class for Tower Jumps Detection System.
    
    Features:
    - File selection and validation
    - Real-time progress tracking
    - Results preview and export
    - Quality metrics display
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Tower Jumps Detection System v1.0")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Initialize processors
        self.data_processor = DataProcessor()
        self.tower_detector = TowerJumpDetector()
        
        # State variables
        self.current_file_path = None
        self.analysis_results = None
        self.processed_data = None
        
        self.setup_ui()
        self.setup_styles()
        
    def setup_styles(self):
        """Configure UI styles and themes."""
        style = ttk.Style()
        
        # Configure button styles
        style.configure("Action.TButton", 
                       padding=(10, 5),
                       font=('Arial', 10, 'bold'))
        
        # Configure frame styles
        style.configure("Card.TFrame",
                       relief="solid",
                       borderwidth=1,
                       padding=10)
    
    def setup_ui(self):
        """Create and layout UI components."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="Tower Jumps Detection System",
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # File Selection Section
        self.create_file_selection_section(main_frame, row=1)
        
        # Analysis Configuration Section  
        self.create_config_section(main_frame, row=2)
        
        # Progress Section
        self.create_progress_section(main_frame, row=3)
        
        # Results Section
        self.create_results_section(main_frame, row=4)
        
        # Control Buttons
        self.create_control_buttons(main_frame, row=5)
        
        # Status Bar
        self.create_status_bar(main_frame, row=6)
    
    def create_file_selection_section(self, parent, row):
        """Create file selection UI components."""
        # File selection frame
        file_frame = ttk.LabelFrame(parent, text="Data File Selection", style="Card.TFrame")
        file_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        file_frame.columnconfigure(1, weight=1)
        
        # File path display
        ttk.Label(file_frame, text="Selected File:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.file_path_var = tk.StringVar(value="No file selected")
        file_path_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, state='readonly')
        file_path_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Browse button
        browse_button = ttk.Button(file_frame, text="Browse...", 
                                  command=self.browse_file,
                                  style="Action.TButton")
        browse_button.grid(row=0, column=2, sticky=tk.E)
        
        # File info display
        self.file_info_var = tk.StringVar(value="File information will appear here")
        info_label = ttk.Label(file_frame, textvariable=self.file_info_var, 
                              foreground="gray")
        info_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))\n    \n    def create_config_section(self, parent, row):\n        """Create analysis configuration UI components."""\n        config_frame = ttk.LabelFrame(parent, text="Analysis Configuration", style="Card.TFrame")\n        config_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)\n        config_frame.columnconfigure(1, weight=1)\n        \n        # Max speed configuration\n        ttk.Label(config_frame, text="Max Realistic Speed (km/h):").grid(row=0, column=0, sticky=tk.W)\n        self.max_speed_var = tk.StringVar(value="200")\n        speed_spinbox = ttk.Spinbox(config_frame, from_=50, to=500, \n                                   textvariable=self.max_speed_var, width=10)\n        speed_spinbox.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))\n        \n        # Confidence threshold\n        ttk.Label(config_frame, text="Confidence Threshold:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))\n        self.confidence_var = tk.DoubleVar(value=0.7)\n        confidence_scale = ttk.Scale(config_frame, from_=0.1, to=0.9, \n                                    variable=self.confidence_var, \n                                    orient=tk.HORIZONTAL, length=200)\n        confidence_scale.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(10, 0))\n        \n        # Confidence display\n        self.confidence_display_var = tk.StringVar()\n        confidence_label = ttk.Label(config_frame, textvariable=self.confidence_display_var)\n        confidence_label.grid(row=1, column=2, sticky=tk.W, padx=(10, 0), pady=(10, 0))\n        \n        # Update confidence display\n        def update_confidence_display(*args):\n            self.confidence_display_var.set(f"{self.confidence_var.get():.1f}")\n        \n        self.confidence_var.trace('w', update_confidence_display)\n        update_confidence_display()  # Initial display\n    \n    def create_progress_section(self, parent, row):\n        """Create progress tracking UI components."""\n        progress_frame = ttk.LabelFrame(parent, text="Processing Progress", style="Card.TFrame")\n        progress_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)\n        progress_frame.columnconfigure(0, weight=1)\n        \n        # Progress bar\n        self.progress_var = tk.DoubleVar()\n        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, \n                                          maximum=100, mode='determinate')\n        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)\n        \n        # Progress status\n        self.progress_status_var = tk.StringVar(value="Ready to process data")\n        status_label = ttk.Label(progress_frame, textvariable=self.progress_status_var)\n        status_label.grid(row=1, column=0, sticky=tk.W)\n    \n    def create_results_section(self, parent, row):\n        """Create results display UI components."""\n        results_frame = ttk.LabelFrame(parent, text="Analysis Results", style="Card.TFrame")\n        results_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)\n        results_frame.columnconfigure(0, weight=1)\n        results_frame.rowconfigure(0, weight=1)\n        \n        # Create notebook for tabbed results\n        self.results_notebook = ttk.Notebook(results_frame)\n        self.results_notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))\n        \n        # Summary tab\n        self.create_summary_tab()\n        \n        # Details tab\n        self.create_details_tab()\n        \n        # Quality tab\n        self.create_quality_tab()\n    \n    def create_summary_tab(self):\n        """Create results summary tab."""\n        summary_frame = ttk.Frame(self.results_notebook)\n        self.results_notebook.add(summary_frame, text="Summary")\n        \n        # Summary text widget\n        self.summary_text = scrolledtext.ScrolledText(summary_frame, height=10, \n                                                     state=tk.DISABLED)\n        self.summary_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)\n    \n    def create_details_tab(self):\n        """Create detailed results tab with treeview."""\n        details_frame = ttk.Frame(self.results_notebook)\n        self.results_notebook.add(details_frame, text="Detailed Results")\n        \n        # Treeview for detailed results\n        columns = ("Start Time", "End Time", "State", "Tower Jump", \n                  "Confidence", "Records", "Movement (km)")\n        self.results_tree = ttk.Treeview(details_frame, columns=columns, show='headings', height=12)\n        \n        # Configure column headings and widths\n        for col in columns:\n            self.results_tree.heading(col, text=col)\n            if col == "Start Time" or col == "End Time":\n                self.results_tree.column(col, width=120)\n            elif col == "State":\n                self.results_tree.column(col, width=100)\n            elif col == "Tower Jump":\n                self.results_tree.column(col, width=80)\n            elif col == "Confidence":\n                self.results_tree.column(col, width=80)\n            elif col == "Records":\n                self.results_tree.column(col, width=70)\n            else:\n                self.results_tree.column(col, width=100)\n        \n        # Scrollbars for treeview\n        tree_scroll_y = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.results_tree.yview)\n        tree_scroll_x = ttk.Scrollbar(details_frame, orient=tk.HORIZONTAL, command=self.results_tree.xview)\n        self.results_tree.configure(yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)\n        \n        # Grid layout\n        self.results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))\n        tree_scroll_y.grid(row=0, column=1, sticky=(tk.N, tk.S))\n        tree_scroll_x.grid(row=1, column=0, sticky=(tk.W, tk.E))\n        \n        details_frame.columnconfigure(0, weight=1)\n        details_frame.rowconfigure(0, weight=1)\n    \n    def create_quality_tab(self):\n        """Create data quality metrics tab."""\n        quality_frame = ttk.Frame(self.results_notebook)\n        self.results_notebook.add(quality_frame, text="Data Quality")\n        \n        # Quality metrics text widget\n        self.quality_text = scrolledtext.ScrolledText(quality_frame, height=10, \n                                                     state=tk.DISABLED)\n        self.quality_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)\n    \n    def create_control_buttons(self, parent, row):\n        """Create control buttons."""\n        button_frame = ttk.Frame(parent)\n        button_frame.grid(row=row, column=0, columnspan=2, pady=10)\n        \n        # Analyze button\n        self.analyze_button = ttk.Button(button_frame, text="Analyze Data", \n                                        command=self.start_analysis,\n                                        style="Action.TButton")\n        self.analyze_button.pack(side=tk.LEFT, padx=(0, 10))\n        \n        # Export button\n        self.export_button = ttk.Button(button_frame, text="Export Results", \n                                       command=self.export_results,\n                                       style="Action.TButton",\n                                       state=tk.DISABLED)\n        self.export_button.pack(side=tk.LEFT, padx=(0, 10))\n        \n        # Clear button\n        clear_button = ttk.Button(button_frame, text="Clear Results", \n                                 command=self.clear_results)\n        clear_button.pack(side=tk.LEFT)\n    \n    def create_status_bar(self, parent, row):\n        """Create status bar."""\n        status_frame = ttk.Frame(parent)\n        status_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))\n        status_frame.columnconfigure(0, weight=1)\n        \n        # Status label\n        self.status_var = tk.StringVar(value="Ready - Select a CSV file to begin analysis")\n        status_label = ttk.Label(status_frame, textvariable=self.status_var, \n                                relief=tk.SUNKEN, padding=5)\n        status_label.grid(row=0, column=0, sticky=(tk.W, tk.E))\n    \n    def browse_file(self):\n        """Handle file browsing and selection."""\n        file_path = filedialog.askopenfilename(\n            title="Select Carrier Data CSV File",\n            filetypes=[\n                ("CSV files", "*.csv"),\n                ("All files", "*.*")\n            ]\n        )\n        \n        if file_path:\n            self.current_file_path = file_path\n            self.file_path_var.set(file_path)\n            \n            # Display file information\n            try:\n                file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB\n                \n                # Quick peek at file structure\n                df_peek = pd.read_csv(file_path, nrows=5)\n                row_count_estimate = sum(1 for _ in open(file_path, 'r')) - 1  # Subtract header\n                \n                info_text = f"File size: {file_size:.1f} MB | Estimated records: {row_count_estimate:,} | Columns: {len(df_peek.columns)}"\n                self.file_info_var.set(info_text)\n                \n                self.analyze_button.config(state=tk.NORMAL)\n                self.status_var.set(f"File loaded: {Path(file_path).name}")\n                \n            except Exception as e:\n                self.file_info_var.set(f"Error reading file: {str(e)}")\n                self.analyze_button.config(state=tk.DISABLED)\n                self.status_var.set("Error loading file")\n    \n    def start_analysis(self):\n        """Start the analysis process in a separate thread."""\n        if not self.current_file_path:\n            messagebox.showerror("Error", "Please select a CSV file first.")\n            return\n        \n        # Disable UI during processing\n        self.analyze_button.config(state=tk.DISABLED)\n        self.export_button.config(state=tk.DISABLED)\n        \n        # Reset progress\n        self.progress_var.set(0)\n        self.progress_status_var.set("Starting analysis...")\n        \n        # Start analysis in separate thread to prevent UI freezing\n        analysis_thread = threading.Thread(target=self.run_analysis)\n        analysis_thread.daemon = True\n        analysis_thread.start()\n    \n    def run_analysis(self):\n        """Run the complete analysis workflow."""\n        try:\n            # Update configuration\n            config = {\n                'max_realistic_speed_kmh': float(self.max_speed_var.get()),\n                'confidence_threshold': self.confidence_var.get()\n            }\n            self.tower_detector = TowerJumpDetector(config)\n            \n            # Step 1: Load and preprocess data\n            self.update_progress(10, "Loading CSV data...")\n            self.processed_data = self.data_processor.load_csv(self.current_file_path)\n            \n            # Step 2: Run tower jump detection\n            self.update_progress(30, "Analyzing location patterns...")\n            self.analysis_results = self.tower_detector.analyze_dataset(self.processed_data)\n            \n            # Step 3: Display results\n            self.update_progress(80, "Generating results display...")\n            self.root.after(0, self.display_results)\n            \n            # Step 4: Complete\n            self.update_progress(100, "Analysis complete!")\n            \n            # Re-enable UI\n            self.root.after(0, lambda: [\n                self.analyze_button.config(state=tk.NORMAL),\n                self.export_button.config(state=tk.NORMAL),\n                self.status_var.set("Analysis completed successfully")\n            ])\n            \n        except Exception as e:\n            error_msg = f"Analysis failed: {str(e)}"\n            self.root.after(0, lambda: [\n                messagebox.showerror("Analysis Error", error_msg),\n                self.analyze_button.config(state=tk.NORMAL),\n                self.progress_status_var.set("Analysis failed"),\n                self.status_var.set("Error during analysis")\n            ])\n    \n    def update_progress(self, value, status):\n        """Update progress bar and status (thread-safe)."""\n        self.root.after(0, lambda: [\n            self.progress_var.set(value),\n            self.progress_status_var.set(status)\n        ])\n    \n    def display_results(self):\n        """Display analysis results in the UI."""\n        if not self.analysis_results:\n            return\n        \n        # Display summary\n        self.display_summary()\n        \n        # Display detailed results\n        self.display_detailed_results()\n        \n        # Display quality metrics\n        self.display_quality_metrics()\n    \n    def display_summary(self):\n        """Display analysis summary."""\n        summary = self.analysis_results.summary_stats\n        metadata = self.analysis_results.processing_metadata\n        \n        summary_text = f\"\"\"TOWER JUMPS ANALYSIS SUMMARY\n========================================\n\nProcessing Information:\n• Records Processed: {metadata['records_processed']:,}\n• Processing Time: {metadata['processing_time_seconds']:.2f} seconds\n• Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nPeriod Analysis:\n• Total Time Periods: {summary['total_periods']:,}\n• Tower Jumps Detected: {summary['tower_jumps_detected']:,}\n• Tower Jump Rate: {summary['tower_jump_rate']:.1%}\n• Average Confidence: {summary['average_confidence']:.1%}\n\nConfidence Distribution:\n• High Confidence (>80%): {summary['confidence_distribution']['high_confidence']:,}\n• Medium Confidence (50-80%): {summary['confidence_distribution']['medium_confidence']:,}\n• Low Confidence (<50%): {summary['confidence_distribution']['low_confidence']:,}\n\nLocation Analysis:\n• States Detected: {', '.join(summary['state_distribution'].keys())}\n• Total Time Span: {summary['time_analysis']['total_time_span_hours']:.1f} hours\n• Average Period Duration: {summary['time_analysis']['average_period_duration_minutes']:.1f} minutes\n\nMovement Analysis:\n• Periods with Movement: {summary['movement_analysis']['periods_with_movement']:,}\n• Impossible Movements: {summary['movement_analysis']['impossible_movements']:,}\n• Ping-Pong Patterns: {summary['movement_analysis']['ping_pong_patterns']:,}\n\"\"\"\n        \n        self.summary_text.config(state=tk.NORMAL)\n        self.summary_text.delete(1.0, tk.END)\n        self.summary_text.insert(1.0, summary_text)\n        self.summary_text.config(state=tk.DISABLED)\n    \n    def display_detailed_results(self):\n        """Display detailed results in treeview."""\n        # Clear existing items\n        for item in self.results_tree.get_children():\n            self.results_tree.delete(item)\n        \n        # Add periods to treeview\n        for period in self.analysis_results.periods:\n            movement_km = period.evidence_factors.get('movement_distance_km', 0)\n            \n            values = (\n                period.start_time.strftime('%m/%d/%y %H:%M'),\n                period.end_time.strftime('%m/%d/%y %H:%M'),\n                period.dominant_state,\n                'YES' if period.is_tower_jump else 'NO',\n                f"{period.confidence_score:.1%}",\n                str(period.record_count),\n                f"{movement_km:.1f}" if movement_km > 0 else "-"\n            )\n            \n            item = self.results_tree.insert('', tk.END, values=values)\n            \n            # Color code tower jumps\n            if period.is_tower_jump:\n                self.results_tree.item(item, tags=('tower_jump',))\n        \n        # Configure tags\n        self.results_tree.tag_configure('tower_jump', background='#ffcccc')\n    \n    def display_quality_metrics(self):\n        \"\"\"Display data quality metrics.\"\"\"\n        quality_summary = self.data_processor.get_quality_summary()\n        \n        quality_text = f\"\"\"DATA QUALITY METRICS\n=======================\n\nDataset Overview:\n• Total Records: {quality_summary.get('records_processed', 0):,}\n• Date Span: {quality_summary.get('date_span_days', 0)} days\n• Coordinate Coverage: {quality_summary.get('coordinate_coverage', 0):.1%}\n• Primary States: {', '.join(quality_summary.get('primary_states', []))}\n\nData Quality Assessment:\n• Records with Valid Coordinates: {quality_summary.get('coordinate_coverage', 0):.1%}\n• Missing Data Points: {100 - quality_summary.get('coordinate_coverage', 0) * 100:.1f}%\n\nProcessing Notes:\n• Records without coordinates are included in temporal analysis\n• State assignments use weighted cell type reliability (Voice > Data > SMS)\n• Tower jump detection considers geographic and temporal consistency\n• Confidence scores reflect multiple evidence factors\n\nAlgorithm Configuration:\n• Max Realistic Speed: {self.max_speed_var.get()} km/h\n• Confidence Threshold: {self.confidence_var.get():.1f}\n• Physics-based movement validation enabled\n• Multi-factor confidence scoring active\n\"\"\"\n        \n        self.quality_text.config(state=tk.NORMAL)\n        self.quality_text.delete(1.0, tk.END)\n        self.quality_text.insert(1.0, quality_text)\n        self.quality_text.config(state=tk.DISABLED)\n    \n    def export_results(self):\n        \"\"\"Export analysis results to CSV.\"\"\"\n        if not self.analysis_results:\n            messagebox.showerror(\"Error\", \"No analysis results to export.\")\n            return\n        \n        # Get export file path\n        output_path = filedialog.asksaveasfilename(\n            title=\"Save Analysis Results\",\n            defaultextension=\".csv\",\n            filetypes=[\n                (\"CSV files\", \"*.csv\"),\n                (\"All files\", \"*.*\")\n            ]\n        )\n        \n        if output_path:\n            try:\n                self.tower_detector.export_results_to_csv(self.analysis_results, output_path)\n                messagebox.showinfo(\"Export Complete\", \n                                   f\"Results exported successfully to:\\n{output_path}\")\n                self.status_var.set(f\"Results exported to {Path(output_path).name}\")\n                \n            except Exception as e:\n                messagebox.showerror(\"Export Error\", f\"Failed to export results:\\n{str(e)}\")\n    \n    def clear_results(self):\n        \"\"\"Clear all results and reset the interface.\"\"\"\n        # Clear results data\n        self.analysis_results = None\n        self.processed_data = None\n        \n        # Clear UI components\n        self.summary_text.config(state=tk.NORMAL)\n        self.summary_text.delete(1.0, tk.END)\n        self.summary_text.config(state=tk.DISABLED)\n        \n        self.quality_text.config(state=tk.NORMAL)\n        self.quality_text.delete(1.0, tk.END)\n        self.quality_text.config(state=tk.DISABLED)\n        \n        for item in self.results_tree.get_children():\n            self.results_tree.delete(item)\n        \n        # Reset progress\n        self.progress_var.set(0)\n        self.progress_status_var.set(\"Ready to process data\")\n        \n        # Reset buttons\n        self.export_button.config(state=tk.DISABLED)\n        \n        # Reset status\n        self.status_var.set(\"Results cleared - Ready for new analysis\")\n\n\ndef main():\n    \"\"\"Main application entry point.\"\"\"\n    root = tk.Tk()\n    app = TowerJumpsApp(root)\n    \n    # Set minimum window size\n    root.minsize(800, 600)\n    \n    # Center window on screen\n    root.update_idletasks()\n    width = root.winfo_width()\n    height = root.winfo_height()\n    x = (root.winfo_screenwidth() // 2) - (width // 2)\n    y = (root.winfo_screenheight() // 2) - (height // 2)\n    root.geometry(f\"{width}x{height}+{x}+{y}\")\n    \n    # Start the application\n    root.mainloop()\n\n\nif __name__ == \"__main__\":\n    main()