"""
Context Formatters for Digital Life Wrapped

Provides various output formatters optimized for different use cases:
- LLM context optimization
- JSON structured output
- Markdown reports
- CSV exports for analysis
"""

import json
import csv
from typing import Dict, List, Optional, Union
from datetime import datetime
from pathlib import Path
import logging


class LLMContextFormatter:
    """Formats data specifically for LLM context usage."""

    def __init__(self, max_context_size: int = 8000):
        self.max_context_size = max_context_size
        self.logger = logging.getLogger(__name__)

    def format_for_context(
        self,
        ingestion_results: Dict[str, Union[str, int, List, Dict]],
        focus_areas: Optional[List[str]] = None,
    ) -> str:
        """Format ingestion results for optimal LLM context usage."""

        context_parts = []

        # Add overall summary
        context_parts.append("=== DIGITAL LIFE WRAPPED - DATA SUMMARY ===")
        context_parts.append(
            f"Processed: {ingestion_results.get('context_summary', 'No summary available')}"
        )
        context_parts.append(
            f"Timestamp: {ingestion_results.get('ingestion_timestamp', 'Unknown')}"
        )
        context_parts.append("")

        # Add global insights
        global_insights = ingestion_results.get("global_insights", {})
        if global_insights:
            context_parts.append("=== GLOBAL INSIGHTS ===")
            context_parts.append(
                f"• Total Sources: {global_insights.get('total_sources', 0)}"
            )
            context_parts.append(
                f"• Total Items: {global_insights.get('total_items_across_sources', 0)}"
            )

            source_dist = global_insights.get("source_type_distribution", {})
            if source_dist:
                context_parts.append("• Source Types:")
                for source_type, count in source_dist.items():
                    context_parts.append(f"  - {source_type}: {count} sources")
            context_parts.append("")

        # Add structured data for each source
        structured_data = ingestion_results.get("structured_data", {})
        for source_name, source_data in structured_data.items():
            if focus_areas and source_data.get("source_type") not in focus_areas:
                continue

            context_parts.append(
                f"=== {source_name.upper()} ({source_data.get('source_type', 'unknown')}) ==="
            )
            context_parts.append(
                f"Summary: {source_data.get('context_summary', 'No summary')}"
            )
            context_parts.append(
                f"Items: {source_data.get('total_items', 0)} total, {source_data.get('processed_items', 0)} processed"
            )

            # Add temporal analysis if available
            temporal = source_data.get("temporal_analysis", {})
            if temporal and temporal.get("temporal_structure"):
                ts = temporal["temporal_structure"]
                date_range = ts.get("date_range", {})
                if date_range.get("earliest") and date_range.get("latest"):
                    context_parts.append(
                        f"Date Range: {date_range['earliest']} to {date_range['latest']} ({date_range.get('span_days', 0)} days)"
                    )

                patterns = ts.get("temporal_patterns", {})
                if patterns:
                    context_parts.append("Key Patterns:")
                    if patterns.get("most_active_year"):
                        context_parts.append(
                            f"  • Most active year: {patterns['most_active_year']}"
                        )
                    if patterns.get("most_active_month"):
                        context_parts.append(
                            f"  • Most active month: {patterns['most_active_month']}"
                        )

            # Add content analysis for documents
            content_analysis = source_data.get("content_analysis", {})
            if content_analysis and content_analysis.get("hierarchy"):
                hierarchy = content_analysis["hierarchy"]
                themes = hierarchy.get("key_themes", [])
                if themes:
                    context_parts.append("Key Themes:")
                    for theme in themes[:5]:  # Top 5 themes
                        context_parts.append(
                            f"  • {theme['theme']} (frequency: {theme['frequency']})"
                        )

            # Add file type distribution
            file_dist = source_data.get("file_type_distribution", {})
            if file_dist:
                context_parts.append("File Types:")
                for ext, count in list(file_dist.items())[:5]:  # Top 5 file types
                    context_parts.append(f"  • {ext}: {count} files")

            context_parts.append("")

        # Join and check size
        context_text = "\n".join(context_parts)

        if len(context_text) > self.max_context_size:
            self.logger.warning(
                f"Context size ({len(context_text)}) exceeds maximum ({self.max_context_size}). Truncating..."
            )
            context_text = (
                context_text[: self.max_context_size - 100] + "\n\n[CONTEXT TRUNCATED]"
            )

        return context_text

    def create_focused_context(
        self,
        ingestion_results: Dict[str, Union[str, int, List, Dict]],
        source_type: str,
        max_items: int = 20,
    ) -> str:
        """Create a focused context for a specific source type."""

        context_parts = []
        context_parts.append(f"=== FOCUSED ANALYSIS: {source_type.upper()} ===")

        # Find sources of the specified type
        structured_data = ingestion_results.get("structured_data", {})
        matching_sources = []

        for source_name, source_data in structured_data.items():
            if source_data.get("source_type") == source_type:
                matching_sources.append((source_name, source_data))

        if not matching_sources:
            context_parts.append(f"No sources found for type: {source_type}")
            return "\n".join(context_parts)

        context_parts.append(
            f"Found {len(matching_sources)} sources of type '{source_type}'"
        )
        context_parts.append("")

        for source_name, source_data in matching_sources:
            context_parts.append(f"--- {source_name} ---")
            context_parts.append(source_data.get("context_summary", "No summary"))

            # Add detailed information based on source type
            if source_type == "documents":
                content_analysis = source_data.get("content_analysis", {})
                if content_analysis.get("hierarchy", {}).get("content_samples"):
                    context_parts.append("Content Samples:")
                    samples = content_analysis["hierarchy"]["content_samples"][
                        : max_items // len(matching_sources)
                    ]
                    for i, sample in enumerate(samples, 1):
                        context_parts.append(
                            f"{i}. {sample['summary'][:200]}..."
                            if len(sample["summary"]) > 200
                            else f"{i}. {sample['summary']}"
                        )

            elif source_type == "photos":
                temporal = source_data.get("temporal_analysis", {})
                if temporal.get("temporal_structure", {}).get("distribution"):
                    dist = temporal["temporal_structure"]["distribution"]
                    context_parts.append("Distribution:")
                    if "by_year" in dist:
                        for year, count in dist["by_year"].items():
                            context_parts.append(f"  {year}: {count} photos")

            context_parts.append("")

        return "\n".join(context_parts)


class MarkdownReportFormatter:
    """Creates markdown reports from ingestion results."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def create_full_report(
        self, ingestion_results: Dict[str, Union[str, int, List, Dict]]
    ) -> str:
        """Create a comprehensive markdown report."""

        lines = []

        # Header
        lines.append("# Digital Life Wrapped - Data Ingestion Report")
        lines.append("")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(
            f"**Data Processed:** {ingestion_results.get('ingestion_timestamp', 'Unknown')}"
        )
        lines.append("")

        # Executive Summary
        lines.append("## Executive Summary")
        lines.append("")
        lines.append(ingestion_results.get("context_summary", "No summary available"))
        lines.append("")

        # Global Insights
        global_insights = ingestion_results.get("global_insights", {})
        if global_insights:
            lines.append("## Global Insights")
            lines.append("")
            lines.append(
                f"- **Total Data Sources:** {global_insights.get('total_sources', 0)}"
            )
            lines.append(
                f"- **Total Items Processed:** {global_insights.get('total_items_across_sources', 0):,}"
            )
            lines.append("")

            source_dist = global_insights.get("source_type_distribution", {})
            if source_dist:
                lines.append("### Source Type Distribution")
                lines.append("")
                for source_type, count in source_dist.items():
                    lines.append(f"- **{source_type.title()}:** {count} sources")
                lines.append("")

        # Processing Results
        sources_processed = ingestion_results.get("sources_processed", [])
        if sources_processed:
            lines.append("## Processing Results")
            lines.append("")
            lines.append("| Source | Type | Status | Items |")
            lines.append("|--------|------|---------|-------|")

            for source in sources_processed:
                status_icon = "✅" if source["status"] == "success" else "❌"
                items = source.get("items_processed", "N/A")
                lines.append(
                    f"| {source['name']} | {source['type']} | {status_icon} {source['status']} | {items} |"
                )
            lines.append("")

        # Detailed Source Analysis
        structured_data = ingestion_results.get("structured_data", {})
        if structured_data:
            lines.append("## Detailed Source Analysis")
            lines.append("")

            for source_name, source_data in structured_data.items():
                lines.append(f"### {source_name}")
                lines.append("")
                lines.append(f"**Type:** {source_data.get('source_type', 'Unknown')}")
                lines.append(
                    f"**Summary:** {source_data.get('context_summary', 'No summary')}"
                )
                lines.append(
                    f"**Items:** {source_data.get('total_items', 0):,} total, {source_data.get('processed_items', 0):,} processed"
                )
                lines.append("")

                # Temporal Analysis
                temporal = source_data.get("temporal_analysis", {})
                if temporal and temporal.get("temporal_structure"):
                    ts = temporal["temporal_structure"]
                    date_range = ts.get("date_range", {})

                    if date_range.get("earliest") and date_range.get("latest"):
                        lines.append("**Timeline:**")
                        lines.append(f"- From: {date_range['earliest']}")
                        lines.append(f"- To: {date_range['latest']}")
                        lines.append(
                            f"- Duration: {date_range.get('span_days', 0)} days"
                        )
                        lines.append("")

                    patterns = ts.get("temporal_patterns", {})
                    if patterns:
                        lines.append("**Activity Patterns:**")
                        if patterns.get("most_active_year"):
                            lines.append(
                                f"- Most active year: {patterns['most_active_year']}"
                            )
                        if patterns.get("most_active_month"):
                            lines.append(
                                f"- Most active month: {patterns['most_active_month']}"
                            )
                        if patterns.get("most_active_day"):
                            lines.append(
                                f"- Most active day: {patterns['most_active_day']}"
                            )
                        lines.append("")

                # Content Analysis for Documents
                content_analysis = source_data.get("content_analysis", {})
                if content_analysis and content_analysis.get("hierarchy"):
                    hierarchy = content_analysis["hierarchy"]
                    themes = hierarchy.get("key_themes", [])

                    if themes:
                        lines.append("**Key Themes:**")
                        for theme in themes[:10]:
                            lines.append(
                                f"- {theme['theme']} (appears {theme['frequency']} times)"
                            )
                        lines.append("")

                    samples = hierarchy.get("content_samples", [])
                    if samples:
                        lines.append("**Content Preview:**")
                        for i, sample in enumerate(samples[:3], 1):
                            preview = (
                                sample["summary"][:150] + "..."
                                if len(sample["summary"]) > 150
                                else sample["summary"]
                            )
                            lines.append(f"{i}. {preview}")
                        lines.append("")

                # File Distribution
                file_dist = source_data.get("file_type_distribution", {})
                if file_dist:
                    lines.append("**File Types:**")
                    for ext, count in file_dist.items():
                        lines.append(f"- {ext or 'no extension'}: {count} files")
                    lines.append("")

                lines.append("---")
                lines.append("")

        return "\n".join(lines)

    def create_summary_report(
        self, ingestion_results: Dict[str, Union[str, int, List, Dict]]
    ) -> str:
        """Create a brief summary report."""

        lines = []

        lines.append("# Data Ingestion Summary")
        lines.append("")
        lines.append(ingestion_results.get("context_summary", "No summary available"))
        lines.append("")

        # Quick stats
        global_insights = ingestion_results.get("global_insights", {})
        lines.append("## Quick Stats")
        lines.append("")
        lines.append(f"- Sources: {global_insights.get('total_sources', 0)}")
        lines.append(
            f"- Total Items: {global_insights.get('total_items_across_sources', 0):,}"
        )
        lines.append("")

        # Source list
        sources_processed = ingestion_results.get("sources_processed", [])
        successful_sources = [s for s in sources_processed if s["status"] == "success"]

        if successful_sources:
            lines.append("## Processed Sources")
            lines.append("")
            for source in successful_sources:
                lines.append(
                    f"- **{source['name']}** ({source['type']}): {source.get('items_processed', 'N/A')} items"
                )
            lines.append("")

        return "\n".join(lines)


class CSVExporter:
    """Exports data to CSV format for further analysis."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def export_source_summary(
        self,
        ingestion_results: Dict[str, Union[str, int, List, Dict]],
        output_path: str,
    ) -> None:
        """Export a summary of all sources to CSV."""

        rows = []
        structured_data = ingestion_results.get("structured_data", {})

        for source_name, source_data in structured_data.items():
            row = {
                "source_name": source_name,
                "source_type": source_data.get("source_type", ""),
                "total_items": source_data.get("total_items", 0),
                "processed_items": source_data.get("processed_items", 0),
                "context_summary": source_data.get("context_summary", ""),
            }

            # Add temporal information if available
            temporal = source_data.get("temporal_analysis", {})
            if temporal and temporal.get("temporal_structure"):
                ts = temporal["temporal_structure"]
                date_range = ts.get("date_range", {})
                row.update(
                    {
                        "earliest_date": date_range.get("earliest", ""),
                        "latest_date": date_range.get("latest", ""),
                        "span_days": date_range.get("span_days", 0),
                    }
                )

            rows.append(row)

        # Write to CSV
        if rows:
            with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
                fieldnames = rows[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)

            self.logger.info(f"Exported source summary to {output_path}")

    def export_temporal_patterns(
        self,
        ingestion_results: Dict[str, Union[str, int, List, Dict]],
        output_path: str,
    ) -> None:
        """Export temporal patterns to CSV."""

        rows = []
        structured_data = ingestion_results.get("structured_data", {})

        for source_name, source_data in structured_data.items():
            temporal = source_data.get("temporal_analysis", {})
            if temporal and temporal.get("temporal_structure"):
                ts = temporal["temporal_structure"]

                # Export yearly distribution
                yearly_dist = ts.get("distribution", {}).get("by_year", {})
                for year, count in yearly_dist.items():
                    rows.append(
                        {
                            "source_name": source_name,
                            "source_type": source_data.get("source_type", ""),
                            "period_type": "year",
                            "period_value": year,
                            "item_count": count,
                        }
                    )

                # Export day of week distribution
                dow_dist = ts.get("distribution", {}).get("by_day_of_week", {})
                for day, count in dow_dist.items():
                    rows.append(
                        {
                            "source_name": source_name,
                            "source_type": source_data.get("source_type", ""),
                            "period_type": "day_of_week",
                            "period_value": day,
                            "item_count": count,
                        }
                    )

        # Write to CSV
        if rows:
            with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
                fieldnames = [
                    "source_name",
                    "source_type",
                    "period_type",
                    "period_value",
                    "item_count",
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)

            self.logger.info(f"Exported temporal patterns to {output_path}")


class ContextOutputManager:
    """Manages different output formats for ingestion results."""

    def __init__(self):
        self.llm_formatter = LLMContextFormatter()
        self.markdown_formatter = MarkdownReportFormatter()
        self.csv_exporter = CSVExporter()
        self.logger = logging.getLogger(__name__)

    def save_all_formats(
        self,
        ingestion_results: Dict[str, Union[str, int, List, Dict]],
        output_dir: str,
        base_name: str = "ingestion_results",
    ) -> Dict[str, str]:
        """Save ingestion results in all available formats."""

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        saved_files = {}

        # Save JSON
        json_path = output_dir / f"{base_name}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(ingestion_results, f, indent=2, default=str)
        saved_files["json"] = str(json_path)

        # Save LLM context
        context_path = output_dir / f"{base_name}_context.txt"
        context_text = self.llm_formatter.format_for_context(ingestion_results)
        with open(context_path, "w", encoding="utf-8") as f:
            f.write(context_text)
        saved_files["llm_context"] = str(context_path)

        # Save Markdown report
        md_path = output_dir / f"{base_name}_report.md"
        md_report = self.markdown_formatter.create_full_report(ingestion_results)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_report)
        saved_files["markdown"] = str(md_path)

        # Save summary report
        summary_path = output_dir / f"{base_name}_summary.md"
        summary_report = self.markdown_formatter.create_summary_report(
            ingestion_results
        )
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(summary_report)
        saved_files["summary"] = str(summary_path)

        # Save CSV exports
        csv_summary_path = output_dir / f"{base_name}_sources.csv"
        self.csv_exporter.export_source_summary(
            ingestion_results, str(csv_summary_path)
        )
        saved_files["csv_summary"] = str(csv_summary_path)

        csv_temporal_path = output_dir / f"{base_name}_temporal.csv"
        self.csv_exporter.export_temporal_patterns(
            ingestion_results, str(csv_temporal_path)
        )
        saved_files["csv_temporal"] = str(csv_temporal_path)

        self.logger.info(
            f"Saved ingestion results in {len(saved_files)} formats to {output_dir}"
        )
        return saved_files

    def get_optimized_context(
        self,
        ingestion_results: Dict[str, Union[str, int, List, Dict]],
        focus_type: Optional[str] = None,
        max_size: int = 8000,
    ) -> str:
        """Get optimized context for immediate use."""

        self.llm_formatter.max_context_size = max_size

        if focus_type:
            return self.llm_formatter.create_focused_context(
                ingestion_results, focus_type
            )
        else:
            return self.llm_formatter.format_for_context(ingestion_results)


# Convenience functions
def save_ingestion_results(
    ingestion_results: Dict[str, Union[str, int, List, Dict]], output_dir: str
) -> Dict[str, str]:
    """Convenience function to save results in all formats."""
    manager = ContextOutputManager()
    return manager.save_all_formats(ingestion_results, output_dir)


def get_llm_context(
    ingestion_results: Dict[str, Union[str, int, List, Dict]],
    focus_type: Optional[str] = None,
) -> str:
    """Convenience function to get LLM-optimized context."""
    manager = ContextOutputManager()
    return manager.get_optimized_context(ingestion_results, focus_type)


if __name__ == "__main__":
    # Example usage
    sample_results = {
        "ingestion_timestamp": datetime.now().isoformat(),
        "context_summary": "Sample ingestion of personal data",
        "global_insights": {
            "total_sources": 2,
            "total_items_across_sources": 1500,
            "source_type_distribution": {"documents": 1, "photos": 1},
        },
        "sources_processed": [
            {
                "name": "my_notes",
                "type": "documents",
                "status": "success",
                "items_processed": 500,
            },
            {
                "name": "photo_collection",
                "type": "photos",
                "status": "success",
                "items_processed": 1000,
            },
        ],
        "structured_data": {
            "my_notes": {
                "source_type": "documents",
                "total_items": 500,
                "processed_items": 500,
                "context_summary": "Personal notes and journal entries",
            }
        },
    }

    # Demonstrate formatting
    manager = ContextOutputManager()
    context = manager.get_optimized_context(sample_results)
    print("LLM Context:")
    print(context)
