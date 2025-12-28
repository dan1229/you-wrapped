"""
Digital Life Wrapped - Main Application
A privacy-first personal analytics tool that generates beautiful year-in-review reports
"""

import os
import json
import argparse
import webbrowser
from pathlib import Path
from typing import Dict, List, Union, Optional, Any
from datetime import datetime

import sys
from src.utils.logging_utils import TeeLogger

from src.parsers.photo_parser import PhotoParser
from src.parsers.message_parser import MessageParser
from src.parsers.location_parser import LocationParser

from src.analyzers.photo_analyzer import PhotoAnalyzer
from src.analyzers.text_analyzer import TextAnalyzer
from src.analyzers.document_analyzer import DocumentAnalyzer
from src.analyzers.location_analyzer import LocationAnalyzer
from src.analyzers.sentiment_analyzer import SentimentAnalyzer

# New specialized analyzers
from src.analyzers.content_categorizer import ContentCategorizer
from src.analyzers.workout_analyzer import WorkoutAnalyzer
from src.analyzers.journal_analyzer import JournalAnalyzer
from src.analyzers.task_analyzer import TaskAnalyzer
from src.analyzers.project_analyzer import ProjectAnalyzer
from src.analyzers.daily_insights_analyzer import DailyInsightsAnalyzer

from src.insights.pattern_detector import PatternDetector
from src.insights.trend_analyzer import TrendAnalyzer

from src.report.report_generator import ReportGenerator

from src.data_sources.data_source_manager import DataSourceManager
from src.data_sources.standardized_data import CrossAnalyzerDataManager

from src.data_sources.context_ingestion import create_context_efficient_ingestion
from src.data_sources.context_formatter import ContextOutputManager, get_llm_context


class DigitalLifeWrapped:
    """Main application class for Digital Life Wrapped."""

    def __init__(self, config_path: str = None):
        self.parsers = {
            "photos": PhotoParser(),
            "messages": MessageParser(),
            "locations": LocationParser(),
        }

        self.analyzers = {
            "photos": PhotoAnalyzer(),
            "messages": TextAnalyzer(),
            "documents": DocumentAnalyzer(),
            "locations": LocationAnalyzer(),
            "sentiment": SentimentAnalyzer(),
        }

        # New specialized analyzers
        self.specialized_analyzers = {
            "content_categorizer": ContentCategorizer(),
            "workout": WorkoutAnalyzer(),
            "journal": JournalAnalyzer(),
            "tasks": TaskAnalyzer(),
            "projects": ProjectAnalyzer(),
            "daily_insights": DailyInsightsAnalyzer(),
        }

        self.pattern_detector = PatternDetector()
        self.trend_analyzer = TrendAnalyzer()
        self.report_generator = ReportGenerator()

        self.data_cache = {}
        self.insights_cache = {}

        # Initialize data source manager and cross-analyzer manager
        self.data_source_manager = DataSourceManager(config_path)
        self.cross_analyzer_manager = CrossAnalyzerDataManager()

    def _determine_year_from_data(
        self, parsed_data: Dict[str, Union[str, int, List, Dict]]
    ) -> int:
        """Determine the primary year from the parsed data."""
        years = []

        # Check all data sources for timestamps
        for data_type, data in parsed_data.items():
            if isinstance(data, list) and data:
                for item in data:
                    if isinstance(item, dict) and "timestamp" in item:
                        try:
                            timestamp = item["timestamp"]
                            if isinstance(timestamp, str):
                                year = datetime.fromisoformat(
                                    timestamp.replace("Z", "+00:00")
                                ).year
                            else:
                                year = timestamp.year
                            years.append(year)
                        except Exception as e:
                            print(f"EXCEPTION ({type(e)}) - {e}")

        # Return the most common year, or current year if no data
        if years:
            return max(set(years), key=years.count)
        return datetime.now().year

    def _filter_data_by_year(
        self, parsed_data: Dict[str, Union[str, int, List, Dict]], target_year: int
    ) -> Dict[str, Union[str, int, List, Dict]]:
        """Filter parsed data to only include items from the target year."""
        filtered_data = {}

        for data_type, data in parsed_data.items():
            if isinstance(data, list) and data:
                filtered_items = []
                for item in data:
                    if isinstance(item, dict) and "timestamp" in item:
                        try:
                            timestamp = item["timestamp"]
                            if isinstance(timestamp, str):
                                year = datetime.fromisoformat(
                                    timestamp.replace("Z", "+00:00")
                                ).year
                            else:
                                year = timestamp.year

                            # Only include items from target year
                            if year == target_year:
                                filtered_items.append(item)
                        except Exception:
                            # Include items without valid timestamps
                            filtered_items.append(item)
                    else:
                        # Include items without timestamps
                        filtered_items.append(item)

                filtered_data[data_type] = filtered_items
                print(
                    f"   📅 {data_type}: filtered from {len(data)} to {len(filtered_items)} items for {target_year}"
                )
            else:
                # Non-list data, keep as-is
                filtered_data[data_type] = data

        return filtered_data

    def process_data_sources(
        self,
        data_sources: Dict[str, str] = None,
        output_dir: str = None,
        auto_open_browser: bool = True,
    ) -> Dict[str, Union[str, int, List, Dict]]:
        """Process all provided data sources and generate insights."""

        if output_dir is None:
            output_dir = f"output/wrapped_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        os.makedirs(output_dir, exist_ok=True)

        # Set up logging to capture all console output
        log_path = Path(output_dir) / "analysis.log"

        # Save original stdout/stderr
        original_stdout = sys.stdout
        original_stderr = sys.stderr

        # Set up tee logger
        tee_logger = TeeLogger(log_path)
        sys.stdout = tee_logger
        sys.stderr = tee_logger

        # Write header
        print("=== Digital Life Wrapped Analysis Log ===")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"Command: {' '.join(sys.argv)}")
        print(f"Output Directory: {output_dir}")
        print(f"{'='*50}\n")

        # If no data sources provided, use the data source manager
        if data_sources is None:
            data_sources = self.data_source_manager.get_legacy_data_sources_dict()

        # Validate data sources from manager if available
        if self.data_source_manager.data_sources:
            print("📋 Validating configured data sources...")
            errors = self.data_source_manager.validate_sources()
            if errors:
                print("⚠️  Data source validation issues:")
                for source_name, source_errors in errors.items():
                    print(f"   • {source_name}: {', '.join(source_errors)}")
            else:
                print("✅ All data sources validated successfully")

        print(
            f"🎯 Digital Life Wrapped {datetime.now().year} - Processing your data..."
        )
        print("=" * 60)

        # Step 1: Parse all data sources
        print("\n📥 Step 1: Parsing data sources...")
        parsed_data = self._parse_data_sources(data_sources, output_dir)

        # Validate that we actually found some data
        total_items = sum(
            len(data) if isinstance(data, list) else (1 if data else 0)
            for data in parsed_data.values()
        )

        if total_items == 0:
            print("\n❌ No data found in any configured sources!")
            print("💡 Please check that:")
            print("   • File paths in your configuration exist")
            print(
                "   • Directories contain supported file types (.md, .txt, .pdf, .docx)"
            )
            print("   • File permissions allow reading")

            # Show which sources were attempted
            enabled_sources = self.data_source_manager.get_enabled_sources()
            if enabled_sources:
                print(f"\n📁 Checked {len(enabled_sources)} enabled source(s):")
                for source in enabled_sources:
                    path = source.config.get("path", "Unknown")
                    path_str = str(path)
                    exists = (
                        "✅" if os.path.exists(os.path.expanduser(path_str)) else "❌"
                    )
                    print(f"   {exists} {source.name}: {path}")

            config_file = getattr(
                self.data_source_manager, "config_path", "your_config.yaml"
            )
            print(f"\n📋 Run: python main.py --config {config_file} --list-sources")
            print("   to verify your data source configuration")
            raise SystemExit("No data sources contain usable content")

        print(f"📊 Found {total_items} total items across all data sources")

        # Determine the year from the data
        data_year = self._determine_year_from_data(parsed_data)
        print(f"📅 Detected year: {data_year}")

        # Filter data to only include the detected year
        print(f"\n📅 Filtering data to {data_year} only...")
        parsed_data = self._filter_data_by_year(parsed_data, data_year)

        # Step 2: Analyze each data type
        print("\n🔍 Step 2: Analyzing patterns and insights...")
        analyzed_data = self._analyze_data(parsed_data, output_dir)

        # Step 2.5: Smart content analysis with specialized analyzers
        print(
            "\n🧠 Step 2.5: Running smart content categorization and specialized analysis..."
        )
        smart_analysis = self._run_smart_analysis(parsed_data, output_dir)

        # Step 3: Detect cross-data patterns
        print("\n🧠 Step 3: Detecting patterns and trends...")
        patterns = self.pattern_detector.detect_all_patterns(parsed_data)
        trends = self.trend_analyzer.analyze_all_trends(parsed_data)

        # Step 4: Generate comprehensive insights
        print("\n📊 Step 4: Compiling insights...")

        # Check for key conflicts between analyzed_data and smart_analysis
        conflicting_keys = set(analyzed_data.keys()) & set(smart_analysis.keys())
        if conflicting_keys:
            print(f"   ⚠️  Warning: Key conflicts detected: {conflicting_keys}")
            # Prefix smart analysis keys to prevent conflicts
            prefixed_smart_analysis = {
                f"smart_{k}" if k in conflicting_keys else k: v
                for k, v in smart_analysis.items()
            }
            smart_analysis = prefixed_smart_analysis

        all_insights = {
            **analyzed_data,
            **smart_analysis,
            "patterns": patterns,
            "trends": trends,
            "year": data_year,  # Add the dynamic year to insights
        }

        # Step 5: Generate report
        print(
            f"\n🎨 Step 5: Generating your Digital Life Wrapped {data_year} report..."
        )
        report_path = self.report_generator.generate_complete_report(
            all_insights,
            os.path.join(output_dir, f"digital_life_wrapped_{data_year}.html"),
        )

        # Step 6: Save insights as JSON
        insights_path = os.path.join(output_dir, "insights.json")
        with open(insights_path, "w") as f:
            # Clean data for JSON serialization compatibility
            cleaned_insights = self._clean_for_json_serialization(all_insights)
            json.dump(cleaned_insights, f, indent=2, default=str)

        print(f"\n✨ Digital Life Wrapped {data_year} Complete!")
        print("=" * 60)
        print(f"📄 Report: {report_path}")
        print(f"📋 Insights: {insights_path}")
        print(f"📂 Output directory: {output_dir}")

        # Auto-open the HTML report in the default browser (if enabled)
        if auto_open_browser:
            try:
                print(
                    f"\n🌐 Opening your Digital Life Wrapped {data_year} in your browser..."
                )
                webbrowser.open(f"file://{os.path.abspath(report_path)}")
                print("✅ Report opened in browser!")
            except Exception as e:
                print(f"⚠️  Could not auto-open browser: {e}")
                print(f"💡 Manually open: {os.path.abspath(report_path)}")
        else:
            print(f"\n💡 To view your report, open: {os.path.abspath(report_path)}")

        # Write footer and restore stdout/stderr
        print(f"\n{'='*50}")
        print(f"Analysis completed at: {datetime.now().isoformat()}")
        print("Exit code: 0 (success)")

        # Close logger and restore original stdout/stderr
        tee_logger.close()
        sys.stdout = original_stdout
        sys.stderr = original_stderr

        return {
            "insights": all_insights,
            "report_path": report_path,
            "insights_path": insights_path,
            "output_dir": output_dir,
        }

    def _parse_data_sources(
        self, data_sources: Dict[str, str], output_dir: str
    ) -> Dict[str, List]:
        """Parse all provided data sources."""
        parsed_data = {}

        for data_type, file_path in data_sources.items():
            # Expand user path (~ to home directory)
            expanded_path = os.path.expanduser(file_path)

            if not os.path.exists(expanded_path):
                print(f"⚠️  Warning: {file_path} not found, skipping {data_type}")
                continue

            # Use expanded path for all subsequent operations
            file_path = expanded_path

            print(f"   📂 Processing {data_type}: {os.path.basename(file_path)}")

            try:
                if data_type == "photos":
                    # For photos, file_path should be a directory
                    if os.path.isdir(file_path):
                        parsed_data[data_type] = self.parsers["photos"].parse_directory(
                            file_path
                        )
                    else:
                        print("\t⚠️  Photos path should be a directory, skipping")
                        continue

                elif data_type == "messages":
                    parsed_data[data_type] = self.parsers["messages"].parse_messages(
                        file_path
                    )

                elif data_type == "locations":
                    parsed_data[data_type] = self.parsers[
                        "locations"
                    ].parse_location_data(file_path)

                elif data_type == "documents":
                    # For documents, file_path should be a directory or list of files
                    if os.path.isdir(file_path):
                        doc_files = []
                        for root, dirs, files in os.walk(file_path):
                            for file in files:
                                if any(
                                    file.lower().endswith(ext)
                                    for ext in [".pdf", ".docx", ".txt", ".md"]
                                ):
                                    doc_files.append(os.path.join(root, file))

                        # Process documents and get both raw data and analysis
                        doc_analyzer = self.analyzers["documents"]
                        doc_analyzer.analyze_documents(doc_files)

                        # Extract raw document data for pattern detection and smart analysis
                        if (
                            hasattr(doc_analyzer, "documents_data")
                            and doc_analyzer.documents_data
                        ):
                            parsed_data[data_type] = doc_analyzer.documents_data
                        else:
                            # Fallback: create simple document objects from file paths
                            parsed_data[data_type] = [
                                {
                                    "id": f"doc_{i}",
                                    "file_path": doc_path,
                                    "filename": os.path.basename(doc_path),
                                    "text": "",  # Will be populated if needed
                                    "content": "",
                                    "file_extension": os.path.splitext(doc_path)[
                                        1
                                    ].lower(),
                                    "created_date": None,
                                    "modified_date": None,
                                }
                                for i, doc_path in enumerate(doc_files)
                            ]
                    else:
                        # Single file
                        doc_analyzer = self.analyzers["documents"]
                        doc_analyzer.analyze_documents([file_path])

                        # Extract raw document data for pattern detection and smart analysis
                        if (
                            hasattr(doc_analyzer, "documents_data")
                            and doc_analyzer.documents_data
                        ):
                            parsed_data[data_type] = doc_analyzer.documents_data
                        else:
                            # Fallback: create simple document objects from file paths
                            parsed_data[data_type] = [
                                {
                                    "id": "doc_0",
                                    "file_path": file_path,
                                    "filename": os.path.basename(file_path),
                                    "text": "",  # Will be populated if needed
                                    "content": "",
                                    "file_extension": os.path.splitext(file_path)[
                                        1
                                    ].lower(),
                                    "created_date": None,
                                    "modified_date": None,
                                }
                            ]

                print(
                    f"   ✅ {data_type}: {len(parsed_data.get(data_type, []))} items processed"
                )

                # Save parsed data
                output_file = os.path.join(output_dir, f"parsed_{data_type}.json")
                with open(output_file, "w") as f:
                    json.dump(parsed_data[data_type], f, indent=2, default=str)

            except Exception as e:
                print(f"   ❌ Error processing {data_type}: {str(e)}")
                parsed_data[data_type] = []

        return parsed_data

    def _analyze_data(
        self, parsed_data: Dict[str, List], output_dir: str
    ) -> Dict[str, Union[str, int, List, Dict]]:
        """Analyze all parsed data."""
        analyzed_data = {}

        for data_type, data_list in parsed_data.items():
            if not data_list:
                print(f"   ⚠️  No data for {data_type}, skipping analysis")
                continue

            print(f"   🔍 Analyzing {data_type}...")

            try:
                if data_type == "photos":
                    analyzed_data[data_type] = self.analyzers["photos"].analyze_photos(
                        data_list
                    )

                elif data_type == "messages":
                    analyzed_data[data_type] = self.analyzers[
                        "messages"
                    ].analyze_messages(data_list)

                    # Also run sentiment analysis on messages
                    print("\t💭 Running sentiment analysis on messages...")
                    analyzed_data["sentiment"] = self.analyzers[
                        "sentiment"
                    ].analyze_sentiment_comprehensive(data_list)

                elif data_type == "locations":
                    analyzed_data[data_type] = self.analyzers[
                        "locations"
                    ].analyze_locations(data_list)

                elif data_type == "documents":
                    # Run proper document analysis using the document analyzer
                    # Extract file paths from the document objects
                    doc_paths = [
                        doc.get("file_path")
                        for doc in data_list
                        if doc.get("file_path")
                    ]
                    if doc_paths:
                        analyzed_data[data_type] = self.analyzers[
                            "documents"
                        ].analyze_documents(doc_paths)
                    else:
                        analyzed_data[data_type] = {}

                print(f"   ✅ {data_type}: Analysis complete")

                # Save analysis results
                output_file = os.path.join(output_dir, f"analysis_{data_type}.json")
                with open(output_file, "w") as f:
                    json.dump(analyzed_data[data_type], f, indent=2, default=str)

            except Exception as e:
                print(f"   ❌ Error analyzing {data_type}: {str(e)}")
                analyzed_data[data_type] = {}

        return analyzed_data

    def _run_smart_analysis(
        self, parsed_data: Dict[str, List], output_dir: str
    ) -> Dict[str, Union[str, int, List, Dict]]:
        """Run smart content categorization and specialized analysis."""
        # Input validation
        if not isinstance(parsed_data, dict):
            print("   ❌ Invalid parsed_data format for smart analysis")
            return {}

        if not isinstance(output_dir, str) or not output_dir.strip():
            print("   ❌ Invalid output directory for smart analysis")
            return {}

        smart_insights = {}

        # Step 1: Extract text entries
        all_text_entries = self._extract_text_entries(parsed_data)

        if not all_text_entries:
            print("   ⚠️  No text-based data found for smart analysis")
            return {}

        try:
            # Step 2: Categorize content
            categorization = self._categorize_content(all_text_entries, output_dir)
            smart_insights["content_categorization"] = categorization

            # Step 3: Prepare standardized data
            self._prepare_standardized_data(all_text_entries)

            # Step 4: Run specialized analyzers
            content_types = categorization.get("content_types", {})
            recommended_analyzers = categorization.get("recommended_analyzers", [])

            print(
                f"   🔧 Running {len(recommended_analyzers)} recommended analyzers..."
            )

            analyzer_results = self._run_specialized_analyzers(
                content_types, all_text_entries, smart_insights
            )
            smart_insights.update(analyzer_results)

            # Step 5: Generate cross-analysis insights
            cross_insights = self._generate_cross_insights()
            if cross_insights:
                smart_insights["cross_analysis"] = cross_insights

            # Step 6: Save results
            self._save_smart_analysis(smart_insights, output_dir)

            print(
                f"   ✅ Smart analysis complete: {len(smart_insights)} insight categories generated"
            )

        except ValueError as e:
            print(f"   ❌ Data validation error: {str(e)}")
            import traceback

            traceback.print_exc()
        except IOError as e:
            print(f"   ❌ File I/O error: {str(e)}")
        except Exception as e:
            print(f"   ❌ Unexpected error in smart analysis: {str(e)}")
            import traceback

            traceback.print_exc()

        return smart_insights

    def _extract_text_entries(self, parsed_data: Dict[str, List]) -> List[Dict]:
        """Extract text entries from parsed data."""
        all_text_entries = []

        for data_type in ["documents", "messages"]:
            if data_type in parsed_data and parsed_data[data_type]:
                if not isinstance(parsed_data[data_type], list):
                    print(f"   ⚠️  {data_type} data is not a list, skipping")
                    continue

                for item in parsed_data[data_type]:
                    if isinstance(item, dict):
                        # Ensure we have some text content
                        text_content = item.get("text", item.get("content", ""))
                        if not text_content or not isinstance(text_content, str):
                            continue

                        # Validate text content is not empty after stripping
                        if not text_content.strip():
                            continue

                        entry = {
                            "id": item.get(
                                "id", f"{data_type}_{len(all_text_entries)}"
                            ),
                            "text": text_content,
                            "timestamp": item.get("timestamp"),
                            "source_type": data_type,
                            "metadata": item,
                        }
                        all_text_entries.append(entry)

        return all_text_entries

    def _categorize_content(
        self, all_text_entries: List[Dict], output_dir: str
    ) -> Dict:
        """Categorize content to determine what analyzers to run."""
        print("   🏷️  Running content categorization...")
        categorization = self.specialized_analyzers[
            "content_categorizer"
        ].categorize_content(all_text_entries)

        # Save categorization results
        categorization_file = os.path.join(output_dir, "content_categorization.json")
        try:
            with open(categorization_file, "w") as f:
                import json

                json.dump(categorization, f, indent=2, default=str)
        except IOError as e:
            print(f"   ⚠️  Failed to save categorization results: {e}")

        return categorization

    def _prepare_standardized_data(self, all_text_entries: List[Dict]) -> Dict:
        """Prepare data in standardized format for cross-analyzer use."""
        print("   📊 Loading data into cross-analyzer format...")
        data_sources = {}

        if all_text_entries:
            # Group entries by source type
            grouped_entries = {}
            for entry in all_text_entries:
                source_type = entry.get("source_type", "notes")
                if source_type not in grouped_entries:
                    grouped_entries[source_type] = []
                grouped_entries[source_type].append(entry)

            data_sources.update(grouped_entries)

        return self.cross_analyzer_manager.load_and_standardize(data_sources)

    def _run_specialized_analyzers(
        self, content_types: Dict, all_text_entries: List[Dict], smart_insights: Dict
    ) -> Dict[str, Any]:
        """Run specialized analyzers based on detected content types."""
        analyzer_results = {}

        # Define analyzer configurations
        analyzer_configs = [
            ("workout", "💪", "workout pattern analysis"),
            ("journal", "📔", "journal pattern analysis"),
            ("todo", "✅", "task pattern analysis", "tasks"),
            ("project", "🚀", "project tracking analysis", "projects"),
        ]

        for config in analyzer_configs:
            content_type = config[0]
            icon = config[1]
            description = config[2]
            analyzer_key = config[3] if len(config) > 3 else content_type

            if content_type in content_types:
                result = self._run_single_analyzer(
                    analyzer_key, content_type, icon, description
                )
                if result:
                    analyzer_results[f"{content_type}_analysis"] = result

        # Always run daily insights if we have timestamped data
        timestamped_entries = [
            entry for entry in all_text_entries if entry.get("timestamp")
        ]
        if timestamped_entries:
            daily_result = self._run_daily_insights_analyzer(timestamped_entries)
            if daily_result:
                analyzer_results["daily_insights"] = daily_result

        return analyzer_results

    def _run_single_analyzer(
        self, analyzer_key: str, content_type: str, icon: str, description: str
    ) -> Optional[Dict]:
        """Run a single specialized analyzer."""
        try:
            print(f"      {icon} Running {description}...")

            # Get entries for this content type
            entries = self.cross_analyzer_manager.get_entries_by_content_type(
                content_type
            )
            if not entries:
                entries = self.cross_analyzer_manager.get_all_entries()

            # Convert entries to expected format
            formatted_entries = [
                {
                    "id": entry.id,
                    "text": entry.text,
                    "timestamp": entry.timestamp,
                    "source_type": entry.source_type,
                    "metadata": entry.metadata,
                }
                for entry in entries
            ]

            # Validate we have sufficient data
            if not formatted_entries:
                print(f"      ⚠️  No data available for {content_type} analysis")
                return None

            # Filter out entries with empty text
            valid_entries = [
                entry for entry in formatted_entries if entry.get("text", "").strip()
            ]
            if not valid_entries:
                print(
                    f"      ⚠️  No entries with valid text for {content_type} analysis"
                )
                return None

            print(f"      📊 Analyzing {len(valid_entries)} {content_type} entries...")

            # Get the appropriate analyzer method
            analyzer = self.specialized_analyzers.get(analyzer_key)
            if not analyzer:
                print(f"      ⚠️  Analyzer '{analyzer_key}' not found")
                return None

            # Determine the correct method name and run with error handling
            try:
                if analyzer_key == "workout":
                    return analyzer.analyze_workouts(valid_entries)
                elif analyzer_key == "journal":
                    return analyzer.analyze_journal_entries(valid_entries)
                elif analyzer_key == "tasks":
                    return analyzer.analyze_tasks(valid_entries)
                elif analyzer_key == "projects":
                    return analyzer.analyze_projects(valid_entries)
            except Exception as analysis_error:
                # Detailed error handling for specific analyzer issues
                if "empty sequence" in str(analysis_error) or "argmax" in str(
                    analysis_error
                ):
                    print(
                        f"      ⚠️  {content_type.title()} analysis skipped: insufficient data for pattern detection"
                    )
                    return {
                        "error": "insufficient_data",
                        "message": f"Not enough {content_type} data for analysis",
                    }
                else:
                    print(
                        f"      ⚠️  {content_type.title()} analysis error: {str(analysis_error)}"
                    )
                    return {"error": "analysis_failed", "message": str(analysis_error)}

        except AttributeError as e:
            print(f"      ⚠️  {content_type.title()} analyzer method error: {str(e)}")
        except ValueError as e:
            print(f"      ⚠️  {content_type.title()} data validation error: {str(e)}")
        except Exception as e:
            print(
                f"      ⚠️  {content_type.title()} analysis unexpected error: {str(e)}"
            )

        return None

    def _run_daily_insights_analyzer(
        self, timestamped_entries: List[Dict]
    ) -> Optional[Dict]:
        """Run daily insights analyzer for timestamped data."""
        try:
            print("      📅 Running daily activity insights analysis...")
            return self.specialized_analyzers["daily_insights"].analyze_daily_patterns(
                timestamped_entries
            )
        except ValueError as e:
            print(f"      ⚠️  Daily insights data error: {str(e)}")
        except Exception as e:
            print(f"      ⚠️  Daily insights unexpected error: {str(e)}")
        return None

    def _generate_cross_insights(self) -> Optional[Dict]:
        """Generate cross-analysis insights."""
        try:
            print("   🔗 Generating cross-analysis insights...")
            return self.cross_analyzer_manager.generate_cross_analysis_insights()
        except Exception as e:
            print(f"   ⚠️  Cross-analysis error: {str(e)}")
        return None

    def _save_smart_analysis(self, smart_insights: Dict, output_dir: str):
        """Save smart analysis results to file."""
        smart_analysis_file = os.path.join(output_dir, "smart_analysis.json")
        try:
            # Clean data to ensure JSON serialization compatibility
            cleaned_insights = self._clean_for_json_serialization(smart_insights)

            with open(smart_analysis_file, "w") as f:
                import json

                json.dump(cleaned_insights, f, indent=2, default=str)
        except TypeError as e:
            print(f"   ⚠️  JSON serialization error: {e}")
            # Try saving as pickle as fallback
            try:
                import pickle

                pickle_file = os.path.join(output_dir, "smart_analysis.pkl")
                with open(pickle_file, "wb") as f:
                    pickle.dump(smart_insights, f)
                print(f"   ✅ Saved analysis results as pickle: {pickle_file}")
            except Exception as pickle_e:
                print(f"   ❌ Failed to save results: {pickle_e}")
        except IOError as e:
            print(f"   ⚠️  Failed to save smart analysis results: {e}")

    def _clean_for_json_serialization(self, obj):
        """Recursively clean an object to ensure JSON compatibility."""
        if isinstance(obj, dict):
            cleaned = {}
            for k, v in obj.items():
                # Convert tuple keys to strings
                if isinstance(k, tuple):
                    k = str(k)
                elif not isinstance(k, (str, int, float, bool, type(None))):
                    k = str(k)
                cleaned[k] = self._clean_for_json_serialization(v)
            return cleaned
        elif isinstance(obj, (list, tuple)):
            return [self._clean_for_json_serialization(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            # Convert other types to string
            return str(obj)

    def generate_quick_insights(
        self, insights: Dict[str, Union[str, int, List, Dict]]
    ) -> List[str]:
        """Generate quick shareable insights from all data."""
        all_insights = []

        # Collect insights from each analyzer
        for data_type, data_insights in insights.items():
            if data_type == "patterns":
                pattern_insights = self.pattern_detector.generate_pattern_insights(
                    data_insights
                )
                all_insights.extend(pattern_insights)

            elif data_type == "trends":
                trend_insights = self.trend_analyzer.generate_shareable_insights(
                    data_insights
                )
                all_insights.extend(trend_insights)

            elif data_type in [
                "photos",
                "messages",
                "documents",
                "locations",
                "sentiment",
            ]:
                # Try to get shareable insights if the analyzer supports it
                if hasattr(
                    self.analyzers.get(data_type), "generate_shareable_insights"
                ):
                    analyzer_insights = self.analyzers[
                        data_type
                    ].generate_shareable_insights(data_insights)
                    all_insights.extend(analyzer_insights)

        return all_insights[:10]  # Top 10 insights

    def print_summary(self, insights: Dict[str, Union[str, int, List, Dict]]):
        """Print a summary of insights to console."""
        year = insights.get("year", datetime.now().year)
        print(f"\n🌟 Your {year} Digital Life Summary")
        print("=" * 50)

        # Photos summary
        photos = insights.get("photos", {})
        if photos:
            total_photos = photos.get("total_photos", 0)
            print(f"📸 Photos: {total_photos:,} captured")

            temporal = photos.get("temporal_insights", {})
            if "most_active_month" in temporal:
                month = temporal["most_active_month"]["month"]
                print(f"   📅 Peak month: {month}")

        # Messages summary
        messages = insights.get("messages", {})
        if messages:
            total_messages = messages.get("total_messages", 0)
            vocab = messages.get("vocabulary_insights", {})
            unique_words = vocab.get("unique_words", 0)
            print(f"💬 Messages: {total_messages:,} sent")
            if unique_words:
                print(f"   📝 Vocabulary: {unique_words:,} unique words")

        # Documents summary
        documents = insights.get("documents", {})
        if documents:
            total_docs = documents.get("total_documents", 0)
            content = documents.get("content_insights", {}).get("overview", {})
            total_words = content.get("total_words", 0)
            print(f"📄 Documents: {total_docs:,} created")
            if total_words:
                print(f"   ✍️ Words written: {total_words:,}")

        # Location summary
        locations = insights.get("locations", {})
        if locations:
            travel = locations.get("travel_insights", {})
            distance = travel.get("distance_metrics", {}).get("total_distance_km", 0)
            if distance:
                print(f"🌍 Travel: {distance:,.0f} km")

        # Sentiment summary
        sentiment = insights.get("sentiment", {})
        if sentiment:
            overall = sentiment.get("overall_sentiment", {})
            mood = overall.get("overall_mood", {})
            classification = mood.get("classification", "")
            if classification:
                print(f"😊 Overall mood: {classification}")

        # Smart analysis summary
        daily_insights = insights.get("daily_insights", {})
        if daily_insights and "busiest_days" in daily_insights:
            busiest = daily_insights["busiest_days"].get("top_busiest_days", [])
            if busiest:
                activities = busiest[0]["total_activities"]
                date = busiest[0]["date"]

                # Get document count for context
                doc_count = busiest[0].get("document_count", 0)

                # Provide clearer explanation based on scale
                if activities > 100 and doc_count > 0:
                    print(
                        f"📈 Busiest day: {date} ({doc_count} documents, {activities} total entries)"
                    )
                elif doc_count > 0:
                    print(f"📈 Busiest day: {date} ({doc_count} documents created)")
                else:
                    print(f"📈 Busiest day: {date} ({activities} activity entries)")

        if daily_insights and "chillest_days" in daily_insights:
            chillest = daily_insights["chillest_days"].get("top_chillest_days", [])
            if chillest and "total_activities" in chillest[0]:
                activities = chillest[0].get("total_activities", 0)
                print(
                    f"😌 Chillest day: {chillest[0]['date']} ({activities} documents)"
                )
            elif chillest:
                print(f"😌 Chillest day: {chillest[0]['date']} (minimal activity)")

        # Content categorization summary with better labels
        content_cat = insights.get("content_categorization", {})
        if content_cat and "content_types" in content_cat:
            types = content_cat["content_types"]
            if types:
                top_type = max(types.keys(), key=lambda x: types[x].get("count", 0))

                # Make content type labels much more specific and meaningful
                friendly_labels = {
                    "recurring_task": "Daily Planning & Task Management",
                    "journal": "Personal Reflection & Journaling",
                    "todo": "Task Lists & Action Items",
                    "project": "Project Development & Work",
                    "workout": "Fitness Tracking & Health",
                    "notes": "Knowledge & Documentation",
                    "meeting": "Meetings & Collaboration",
                    "learning": "Learning & Study Notes",
                    "creative": "Creative Work & Ideas",
                    "planning": "Strategic Planning & Goals",
                }

                friendly_name = friendly_labels.get(
                    top_type, top_type.title().replace("_", " ")
                )
                percentage = types[top_type].get("percentage", 0)

                print(f"📝 Primary content focus: {friendly_name} ({percentage}%)")

                # Show breakdown of content types
                print("\n📊 Content Breakdown:")
                sorted_types = sorted(
                    types.items(), key=lambda x: x[1].get("count", 0), reverse=True
                )
                for content_type, details in sorted_types[:3]:  # Top 3 categories
                    count = details.get("count", 0)
                    percentage = details.get("percentage", 0)
                    # Use friendly labels for content breakdown too
                    friendly_labels = {
                        "recurring_task": "Daily Planning & Task Management",
                        "journal": "Personal Reflection & Journaling",
                        "todo": "Task Lists & Action Items",
                        "project": "Project Development & Work",
                        "workout": "Fitness Tracking & Health",
                        "notes": "Knowledge & Documentation",
                        "meeting": "Meetings & Collaboration",
                        "learning": "Learning & Study Notes",
                        "creative": "Creative Work & Ideas",
                        "planning": "Strategic Planning & Goals",
                    }

                    friendly_name = friendly_labels.get(
                        content_type, content_type.title().replace("_", " ")
                    )
                    print(f"   📌 {friendly_name}: {count} items ({percentage}%)")

        # Detailed daily insights breakdown
        daily_insights = insights.get("daily_insights", {})
        if daily_insights:
            print("\n📅 Activity Details:")

            if "busiest_days" in daily_insights:
                busiest = daily_insights["busiest_days"].get("top_busiest_days", [])
                if busiest:
                    busiest_day = busiest[0]
                    activities = busiest_day.get("total_activities", 0)
                    entries = busiest_day.get("total_entries", 0)
                    busyness_score = busiest_day.get("busyness_score", 0)
                    print(
                        f"📈 Busiest day: {busiest_day['date']} ({activities} activities)"
                    )
                    print(
                        f"      📝 {entries} entries (busyness score: {busyness_score:.2f})"
                    )

                    # Show what made it busy
                    if "dominant_intensity" in busiest_day:
                        intensity = busiest_day["dominant_intensity"]
                        print(f"      🔥 Intensity: {intensity}")

                    if "primary_activity_type" in busiest_day:
                        activity_type = busiest_day["primary_activity_type"]
                        print(f"      🎯 Primary activity: {activity_type}")
                    elif "dominant_activities" in busiest_day:
                        activities_list = busiest_day["dominant_activities"]
                        if activities_list:
                            print(
                                f"      🎯 Top activities: {', '.join(activities_list[:3])}"
                            )

            if "chillest_days" in daily_insights:
                chillest = daily_insights["chillest_days"].get("top_chillest_days", [])
                if chillest:
                    chill_day = chillest[0]
                    print(f"😌 Chillest day: {chill_day['date']}")

                    entries = chill_day.get("total_entries", 0)
                    chill_score = chill_day.get("chill_score", 0)
                    print(
                        f"      🌱 Just {entries} entries (chill score: {chill_score:.2f})"
                    )

                    if "dominant_mood" in chill_day:
                        mood = chill_day["dominant_mood"]
                        print(f"      💆 Mood: {mood}")

        # Detailed analysis breakdown
        print("\n🔍 Analysis Results:")

        # Workout analysis
        workout_analysis = insights.get("workout_analysis", {})
        if workout_analysis and workout_analysis.get("workout_sessions_found", 0) > 0:
            sessions = workout_analysis.get("workout_sessions_found", 0)
            categories = workout_analysis.get("workout_categories", {})
            print(f"   💪 Workouts: {sessions} sessions detected")
            if categories:
                top_workout = max(
                    categories.items(), key=lambda x: x[1].get("count", 0)
                )
                print(
                    f"      🏃‍♂️ Favorite: {top_workout[0]} ({top_workout[1].get('count', 0)} times)"
                )

        # Task analysis
        task_analysis = insights.get("todo_analysis", {}) or insights.get(
            "task_analysis", {}
        )
        if task_analysis and task_analysis.get("total_tasks", 0) > 0:
            total_tasks = task_analysis.get("total_tasks", 0)
            completion_rate = task_analysis.get("productivity_metrics", {}).get(
                "completion_rate", 0
            )
            print(f"   ✅ Tasks: {total_tasks} identified")
            if completion_rate > 0:
                print(f"      📊 Completion rate: {completion_rate:.1f}%")

        # Project analysis
        project_analysis = insights.get("project_analysis", {})
        if project_analysis and project_analysis.get("active_projects", 0) > 0:
            projects = project_analysis.get("active_projects", 0)
            print(f"   🚀 Projects: {projects} active")

        print("\n🎯 Top Insights:")
        quick_insights = self.generate_quick_insights(insights)
        for i, insight in enumerate(quick_insights[:5], 1):
            print(f"   {i}. {insight}")


def main():
    """Main CLI interface."""
    parser = argparse.ArgumentParser(
        description="Digital Life Wrapped - Generate your personal year-in-review analytics",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Traditional CLI usage
  python main.py --photos ./Photos --messages ./messages.json
  python main.py --all-data ./my_data_folder --output ./results

  # Modern configuration file usage
  python main.py --create-config sources/my_config.yaml
  python main.py --config sources/my_config.yaml
  python main.py --config sources/my_config.yaml --list-sources

  # Enhanced context-efficient ingestion
  python main.py --config sources/demo_config.yaml --enhanced-ingest
  python main.py --config sources/demo_config.yaml --enhanced-ingest --context-output context.txt

  # Specialized ingestion tool (recommended for context optimization)
  python tools/ingest.py --config sources/demo_config.yaml

Supported formats:
  Photos: Directory with image files (JPG, PNG, HEIC, etc.)
  Messages: JSON, CSV, TXT (WhatsApp, iOS, Android exports)
  Locations: JSON, CSV, KML, GPX (Google Takeout, etc.)
  Documents: Directory with PDF, DOCX, TXT, MD files
        """,
    )

    parser.add_argument("--photos", help="Path to photos directory")
    parser.add_argument("--messages", help="Path to messages export file")
    parser.add_argument("--locations", help="Path to location data file")
    parser.add_argument("--documents", help="Path to documents directory")
    parser.add_argument(
        "--all-data", help="Path to directory containing all data types"
    )
    parser.add_argument("--output", help="Output directory for results", default=None)
    parser.add_argument(
        "--quick", action="store_true", help="Generate quick summary only"
    )

    # New data source management options
    parser.add_argument(
        "--config",
        help="Path to YAML configuration file with data sources (default: data_sources.yaml)",
        default=None,
    )
    parser.add_argument(
        "--create-config",
        help="Create data sources configuration file at specified path (e.g., data_sources.yaml)",
        metavar="PATH",
    )
    parser.add_argument(
        "--list-sources",
        action="store_true",
        help="List all configured data sources and exit",
    )

    # Enhanced ingestion options
    parser.add_argument(
        "--enhanced-ingest",
        action="store_true",
        help="Use enhanced context-efficient ingestion system",
    )
    parser.add_argument(
        "--context-output",
        help="Save LLM-optimized context to specified file",
        metavar="FILE",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Disable automatic browser opening of the HTML report",
    )

    args = parser.parse_args()

    # Handle config file creation
    if args.create_config:
        manager = DataSourceManager()
        example_config = manager.create_example_config()

        import yaml

        with open(args.create_config, "w") as f:
            yaml.dump(example_config, f, default_flow_style=False, sort_keys=False)

        print(f"✅ Created data sources configuration file at: {args.create_config}")
        print("Edit this file to configure your data sources, then run:")
        print(f"python main.py --config {args.create_config}")
        return

    # Initialize application with config
    app = DigitalLifeWrapped(args.config)

    # Handle list sources
    if args.list_sources:
        if app.data_source_manager.data_sources:
            app.data_source_manager.print_summary()
        else:
            print(
                "No data sources configured. Use --create-config to create a configuration file."
            )
        return

    # Collect data sources
    data_sources = {}

    if args.all_data:
        # Auto-detect data in directory
        data_dir = Path(args.all_data)
        if data_dir.exists():
            # Look for common file patterns
            for file_path in data_dir.rglob("*"):
                if file_path.is_file():
                    filename = file_path.name.lower()

                    if any(
                        keyword in filename
                        for keyword in ["message", "text", "chat", "sms"]
                    ):
                        data_sources["messages"] = str(file_path)
                    elif any(
                        keyword in filename
                        for keyword in ["location", "takeout", "places"]
                    ):
                        data_sources["locations"] = str(file_path)

                elif file_path.is_dir():
                    dirname = file_path.name.lower()
                    if any(
                        keyword in dirname for keyword in ["photo", "image", "picture"]
                    ):
                        data_sources["photos"] = str(file_path)
                    elif any(
                        keyword in dirname for keyword in ["document", "doc", "write"]
                    ):
                        data_sources["documents"] = str(file_path)

    else:
        # Use individual arguments
        if args.photos:
            data_sources["photos"] = args.photos
        if args.messages:
            data_sources["messages"] = args.messages
        if args.locations:
            data_sources["locations"] = args.locations
        if args.documents:
            data_sources["documents"] = args.documents

    # Check if we have data sources (either from args or config)
    config_sources = app.data_source_manager.get_legacy_data_sources_dict()
    enabled_sources = app.data_source_manager.get_enabled_sources()

    if not data_sources and not config_sources and not enabled_sources:
        print(
            "❌ No data sources provided. Use --help for examples or --create-config to set up a configuration file."
        )
        parser.print_help()
        return

    try:
        # Handle enhanced ingestion if requested
        if args.enhanced_ingest:

            print("🚀 Using enhanced context-efficient ingestion system...")

            # Create enhanced ingestion system
            enhanced_ingestion = create_context_efficient_ingestion(args.config)

            # Perform enhanced ingestion
            enhanced_results = enhanced_ingestion.ingest_all_sources()

            # Determine output directory
            if args.output:
                output_dir = args.output
            else:
                output_dir = (
                    f"output/enhanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                )

            # Save all format outputs
            output_manager = ContextOutputManager()
            saved_files = output_manager.save_all_formats(enhanced_results, output_dir)

            # Save context to specific file if requested
            if args.context_output:
                context_text = get_llm_context(enhanced_results)
                with open(args.context_output, "w", encoding="utf-8") as f:
                    f.write(context_text)
                print(f"💾 LLM context saved to: {args.context_output}")

            # Print summary
            print("\n✨ Enhanced ingestion complete!")
            print(f"📊 {enhanced_results['context_summary']}")
            print(f"\n📂 Output files saved to: {output_dir}")
            print("  Files created:")
            for format_type, file_path in saved_files.items():
                format_name = format_type.replace("_", " ").title()
                print(f"  • {format_name}: {Path(file_path).name}")

            # Show LLM context preview
            context_preview = get_llm_context(enhanced_results)[:500]
            print("\n🤖 LLM Context Preview:")
            print("-" * 60)
            print(context_preview + "...")
            print("-" * 60)

            return

        # Process data with traditional system
        # Use CLI data sources if provided, otherwise let the app use its configured sources
        sources_to_use = data_sources if data_sources else None
        results = app.process_data_sources(
            sources_to_use, args.output, not args.no_browser
        )

        # Print summary
        app.print_summary(results["insights"])

        if not args.quick:
            year = results["insights"].get("year", datetime.now().year)
            print(
                f"\n🎉 Open {results['report_path']} in your browser to view your Digital Life Wrapped {year}!"
            )

    except KeyboardInterrupt:
        print("\n\n⏹️  Analysis interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
