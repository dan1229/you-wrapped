"""
Report Generator for Digital Life Wrapped
Generates comprehensive HTML reports with Spotify Wrapped-style design
"""

from datetime import datetime
from typing import Dict, List, Optional, Union
from pathlib import Path


class ReportGenerator:
    """Generates beautiful HTML reports from analyzed data."""

    def __init__(self):
        self.template_dir = Path(__file__).parent / "templates"
        self.assets_dir = Path(__file__).parent.parent.parent / "web" / "assets"

    def generate_complete_report(
        self,
        all_insights: Dict[str, Union[str, int, Dict, List]],
        output_path: str = None,
    ) -> str:
        """Generate a complete Digital Life Wrapped report."""

        if output_path is None:
            data_year = all_insights.get("year", datetime.now().year)
            output_path = f"digital_life_wrapped_{data_year}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

        # Extract insights from different analyzers
        photo_insights = all_insights.get("photos", {})
        message_insights = all_insights.get("messages", {})
        document_insights = all_insights.get("documents", {})
        location_insights = all_insights.get("locations", {})
        sentiment_insights = all_insights.get("sentiment", {})
        patterns = all_insights.get("patterns", {})
        trends = all_insights.get("trends", {})

        # Generate report sections
        data_year = all_insights.get("year", datetime.now().year)
        report_data = {
            "metadata": self._generate_metadata(data_year),
            "overview": self._generate_overview_section(all_insights, data_year),
            "highlights": self._generate_highlights_section(all_insights, data_year),
            "work_progress": self._generate_work_progress_section(document_insights),
            "emotional_journey": self._generate_emotional_journey_section(
                document_insights
            ),
            "photos": self._generate_photo_section(photo_insights),
            "communication": self._generate_communication_section(
                message_insights, sentiment_insights
            ),
            "writing": self._generate_writing_section(document_insights),
            "travel": self._generate_travel_section(location_insights),
            "patterns": self._generate_patterns_section(patterns),
            "trends": self._generate_trends_section(trends),
            "year_in_review": self._generate_year_review_section(
                all_insights, data_year
            ),
            "advice": self._generate_advice_section(all_insights, data_year),
            "social_cards": self._generate_social_cards_data(all_insights, data_year),
        }

        # Generate HTML report
        html_content = self._generate_html_report(report_data)

        # Write to file
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        return output_path

    def _generate_metadata(self, year: int) -> Dict:
        """Generate report metadata."""
        return {
            "title": f"Digital Life Wrapped {year}",
            "subtitle": "Your Year in Data",
            "generated_at": datetime.now().strftime("%B %d, %Y at %I:%M %p"),
            "year": str(year),
            "version": "1.0",
        }

    def _generate_overview_section(self, all_insights: Dict, year: int) -> Dict:
        """Generate overview section with key statistics."""
        overview = {
            "title": f"Your {year} Digital Journey",
            "subtitle": "A year of memories, creativity, and connections",
            "stats": [],
        }

        # Collect key stats from each category
        photo_insights = all_insights.get("photos", {})
        if photo_insights:
            total_photos = photo_insights.get("total_photos", 0)
            if total_photos > 0:
                overview["stats"].append(
                    {
                        "icon": "📸",
                        "value": f"{total_photos:,}",
                        "label": "Photos Captured",
                        "description": "moments frozen in time",
                    }
                )

        message_insights = all_insights.get("messages", {})
        if message_insights:
            total_messages = message_insights.get("total_messages", 0)
            if total_messages > 0:
                overview["stats"].append(
                    {
                        "icon": "💬",
                        "value": f"{total_messages:,}",
                        "label": "Messages Sent",
                        "description": "conversations and connections",
                    }
                )

        document_insights = all_insights.get("documents", {})
        if document_insights:
            # Check year filtering for accuracy
            year_filtering = document_insights.get("year_filtering", {})
            current_year_percentage = year_filtering.get("current_year_percentage", 100)

            total_docs = document_insights.get("total_documents", 0)
            content = document_insights.get("content_insights", {}).get("overview", {})
            total_words = content.get("total_words", 0)

            # Adjust stats based on year filtering if needed
            if current_year_percentage < 100:
                total_docs = int(total_docs * (current_year_percentage / 100))
                total_words = int(total_words * (current_year_percentage / 100))

            if total_docs > 0:
                overview["stats"].append(
                    {
                        "icon": "📝",
                        "value": f"{total_docs:,}",
                        "label": "Documents Created",
                        "description": f"{total_words:,} words written",
                    }
                )

            # Add year accuracy note if significant filtering occurred
            if current_year_percentage < 90:
                overview["stats"].append(
                    {
                        "icon": "📊",
                        "value": f"{current_year_percentage:.0f}%",
                        "label": "Data from This Year",
                        "description": "ensuring accurate year insights",
                    }
                )

        location_insights = all_insights.get("locations", {})
        if location_insights:
            travel = location_insights.get("travel_insights", {})
            distance_metrics = travel.get("distance_metrics", {})
            total_distance = distance_metrics.get("total_distance_km", 0)

            if total_distance > 0:
                overview["stats"].append(
                    {
                        "icon": "🌍",
                        "value": f"{total_distance:,.0f} km",
                        "label": "Distance Traveled",
                        "description": "exploring the world",
                    }
                )

        return overview

    def _generate_highlights_section(self, all_insights: Dict, year: int) -> Dict:
        """Generate highlights section with top insights."""
        highlights = {
            "title": "Your Year in Highlights",
            "subtitle": f"The moments that defined your {year}",
            "cards": [],
        }

        # Collect shareable insights from each analyzer
        for category, insights in all_insights.items():
            if hasattr(insights, "get") and insights:
                shareable_insights = []

                # Try to get shareable insights if the analyzer supports it
                if category == "photos":
                    shareable_insights = self._get_photo_highlights(insights)
                elif category == "messages":
                    shareable_insights = self._get_message_highlights(insights)
                elif category == "documents":
                    shareable_insights = self._get_document_highlights(insights)
                elif category == "locations":
                    shareable_insights = self._get_location_highlights(insights)
                elif category == "sentiment":
                    shareable_insights = self._get_sentiment_highlights(insights)

                for insight in shareable_insights[:2]:  # Take top 2 from each category
                    highlights["cards"].append(
                        {
                            "category": category.title(),
                            "text": insight,
                            "icon": self._get_category_icon(category),
                        }
                    )

        return highlights

    def _generate_photo_section(self, photo_insights: Dict) -> Dict:
        """Generate photo analysis section."""
        section = {
            "title": "Photography Journey",
            "subtitle": "Capturing life through your lens",
            "stats": [],
            "charts": [],
            "insights": [],
        }

        if not photo_insights:
            return section

        # Key statistics
        total_photos = photo_insights.get("total_photos", 0)
        temporal_insights = photo_insights.get("temporal_insights", {})
        location_insights = photo_insights.get("location_insights", {})
        camera_insights = photo_insights.get("camera_insights", {})

        section["stats"] = [
            {
                "value": f"{total_photos:,}",
                "label": "Total Photos",
                "icon": "📸",
                "source": "Photo metadata analysis",
            }
        ]

        # Add temporal insights
        if "most_active_month" in temporal_insights:
            month_data = temporal_insights["most_active_month"]
            section["stats"].append(
                {
                    "value": month_data["month"],
                    "label": "Peak Month",
                    "icon": "📅",
                    "detail": f"{month_data['count']} photos",
                    "source": "Photo timestamp analysis",
                }
            )

        # Add location insights
        if "cities_visited" in location_insights:
            cities = location_insights["cities_visited"]
            section["stats"].append(
                {
                    "value": str(cities),
                    "label": "Cities Photographed",
                    "icon": "🌍",
                    "source": "Photo GPS metadata",
                }
            )

        # Add camera insights
        if "primary_camera" in camera_insights:
            camera = camera_insights["primary_camera"]
            section["stats"].append(
                {
                    "value": camera["camera"],
                    "label": "Primary Camera",
                    "icon": "📷",
                    "detail": f"{camera['percentage']}% of photos",
                    "source": "Camera EXIF data",
                }
            )

        # Chart data for monthly distribution
        monthly_breakdown = photo_insights.get("monthly_breakdown", {})
        if monthly_breakdown:
            section["charts"].append(
                {
                    "type": "bar",
                    "title": "Photos by Month",
                    "data": [
                        {"month": month, "count": data["photo_count"]}
                        for month, data in monthly_breakdown.items()
                    ],
                }
            )

        # Insights
        style_analysis = photo_insights.get("photography_style", {})
        if "orientation_preference" in style_analysis:
            orientation = style_analysis["orientation_preference"]
            section["insights"].append(
                {
                    "text": f"You prefer {orientation['preferred_orientation']} orientation photos ({orientation[orientation['preferred_orientation'] + '_percentage']}%)",
                    "icon": "🖼️",
                }
            )

        return section

    def _generate_communication_section(
        self, message_insights: Dict, sentiment_insights: Dict
    ) -> Dict:
        """Generate communication analysis section."""
        section = {
            "title": "Communication Patterns",
            "subtitle": "How you connected with the world",
            "stats": [],
            "charts": [],
            "insights": [],
        }

        if not message_insights:
            return section

        # Key statistics
        total_messages = message_insights.get("total_messages", 0)
        communication_patterns = message_insights.get("communication_patterns", {})
        vocabulary_insights = message_insights.get("vocabulary_insights", {})

        section["stats"] = [
            {
                "value": f"{total_messages:,}",
                "label": "Messages Sent",
                "icon": "💬",
                "source": "Message history",
            }
        ]

        # Add vocabulary stats
        if "unique_words" in vocabulary_insights:
            unique_words = vocabulary_insights["unique_words"]
            section["stats"].append(
                {
                    "value": f"{unique_words:,}",
                    "label": "Unique Words",
                    "icon": "📝",
                    "source": "Message vocabulary analysis",
                }
            )

        # Add message patterns
        if "message_length" in communication_patterns:
            length_data = communication_patterns["message_length"]
            section["stats"].append(
                {
                    "value": f"{length_data['average_words']:.1f}",
                    "label": "Avg Words/Message",
                    "icon": "✍️",
                    "source": "Message length analysis",
                }
            )

        # Add sentiment data if available
        if sentiment_insights:
            overall_sentiment = sentiment_insights.get("overall_sentiment", {})
            if "distribution" in overall_sentiment:
                dist = overall_sentiment["distribution"]
                section["stats"].append(
                    {
                        "value": f"{dist['positive_percentage']:.0f}%",
                        "label": "Positive Messages",
                        "icon": "😊",
                        "source": "Sentiment analysis",
                    }
                )

        # Chart data
        monthly_breakdown = message_insights.get("monthly_breakdown", {})
        if monthly_breakdown:
            section["charts"].append(
                {
                    "type": "line",
                    "title": "Message Volume by Month",
                    "data": [
                        {"month": month, "count": data["photo_count"]}
                        for month, data in monthly_breakdown.items()
                        if "photo_count" in data  # Handle different data structures
                    ],
                }
            )

        return section

    def _generate_writing_section(self, document_insights: Dict) -> Dict:
        """Generate writing analysis section."""
        section = {
            "title": "Writing & Creativity",
            "subtitle": "Your written thoughts and creations",
            "stats": [],
            "charts": [],
            "insights": [],
        }

        if not document_insights:
            return section

        # Key statistics
        total_docs = document_insights.get("total_documents", 0)
        content_insights = document_insights.get("content_insights", {})
        overview = content_insights.get("overview", {})

        section["stats"] = [
            {
                "value": f"{total_docs:,}",
                "label": "Documents Created",
                "icon": "📄",
                "source": "Document file analysis",
            }
        ]

        if "total_words" in overview:
            total_words = overview["total_words"]
            section["stats"].append(
                {
                    "value": f"{total_words:,}",
                    "label": "Total Words",
                    "icon": "📝",
                    "source": "Text content analysis",
                }
            )

        if "average_words_per_document" in overview:
            avg_words = overview["average_words_per_document"]
            section["stats"].append(
                {
                    "value": f"{avg_words:.0f}",
                    "label": "Avg Words/Doc",
                    "icon": "✍️",
                    "source": "Text content analysis",
                }
            )

        # Add writing patterns and themes
        content_themes = document_insights.get("content_themes", {})
        if content_themes:
            dominant_emotion = content_themes.get("dominant_emotion", "neutral")
            primary_life_area = content_themes.get("primary_life_area", "general")

            if dominant_emotion != "neutral":
                section["stats"].append(
                    {
                        "value": dominant_emotion.title(),
                        "label": "Writing Mood",
                        "icon": self._get_emotion_icon(dominant_emotion),
                        "source": "Emotional theme analysis",
                    }
                )

            if primary_life_area != "general":
                section["stats"].append(
                    {
                        "value": primary_life_area.title(),
                        "label": "Main Topic",
                        "icon": self._get_life_area_icon(primary_life_area),
                        "source": "Content categorization",
                    }
                )

        # Add writing patterns insights
        writing_patterns = document_insights.get("writing_patterns", {})
        if "writing_style" in writing_patterns:
            style_info = writing_patterns["writing_style"]
            section["insights"].append(
                {
                    "text": f"Your writing style is {style_info.get('style_category', 'unique').lower()}",
                    "icon": "✍️",
                    "category": "Style",
                }
            )

        # Add vocabulary insights
        vocab = document_insights.get("vocabulary_analysis", {})
        if "vocabulary_metrics" in vocab:
            vocab_metrics = vocab["vocabulary_metrics"]
            richness = vocab_metrics.get("vocabulary_richness", 0)
            RICH_VOCABULARY_THRESHOLD = (
                0.3  # 30% unique words indicates rich vocabulary
            )
            if richness > RICH_VOCABULARY_THRESHOLD:
                section["insights"].append(
                    {
                        "text": f"You have a rich vocabulary with {richness:.1%} unique words",
                        "icon": "🧠",
                        "category": "Vocabulary",
                    }
                )

        # Add productivity insights
        work_analysis = document_insights.get("work_progress_analysis", {})
        if work_analysis:
            top_work_areas = work_analysis.get("top_work_areas", [])
            if top_work_areas:
                top_area = top_work_areas[0]
                section["insights"].append(
                    {
                        "text": f"Your primary focus area was {top_area['category'].lower()} with {top_area['total_activity']} activities",
                        "icon": "🎯",
                        "category": "Focus",
                    }
                )

        # Document types
        document_types = document_insights.get("document_types", {})
        if "format_distribution" in document_types:
            formats = document_types["format_distribution"]
            section["charts"].append(
                {
                    "type": "pie",
                    "title": "Document Formats",
                    "data": [
                        {"format": fmt, "count": data["count"]}
                        for fmt, data in formats.items()
                    ],
                }
            )

        # Add daily activity charts
        productivity_metrics = document_insights.get("productivity_metrics", {})
        if "timeline_progress" in document_insights.get("work_progress_analysis", {}):
            timeline = document_insights["work_progress_analysis"]["timeline_progress"]
            section["charts"].append(
                {
                    "type": "line",
                    "title": "Writing Activity Over Time",
                    "data": [
                        {"month": month, "documents": data["document_count"]}
                        for month, data in timeline.items()
                    ],
                }
            )

        # Words per day visualization
        if productivity_metrics.get("most_productive_month"):
            section["charts"].append(
                {
                    "type": "line",
                    "title": "Monthly Word Count Trend",
                    "data": self._generate_monthly_word_data(document_insights),
                }
            )

        return section

    def _generate_travel_section(self, location_insights: Dict) -> Dict:
        """Generate travel analysis section."""
        section = {
            "title": "Travel & Movement",
            "subtitle": "Your journey through space and time",
            "stats": [],
            "charts": [],
            "insights": [],
        }

        if not location_insights:
            return section

        # Key statistics
        travel_insights = location_insights.get("travel_insights", {})
        distance_metrics = travel_insights.get("distance_metrics", {})
        geographic_insights = location_insights.get("geographic_insights", {})

        if "total_distance_km" in distance_metrics:
            total_distance = distance_metrics["total_distance_km"]
            section["stats"].append(
                {
                    "value": f"{total_distance:,.0f} km",
                    "label": "Distance Traveled",
                    "icon": "🚗",
                    "source": "GPS location tracking",
                }
            )

        if "unique_locations_visited" in geographic_insights.get(
            "location_clusters", {}
        ):
            unique_locations = geographic_insights["location_clusters"][
                "unique_locations_visited"
            ]
            section["stats"].append(
                {
                    "value": str(unique_locations),
                    "label": "Unique Locations",
                    "icon": "📍",
                    "source": "Location history analysis",
                }
            )

        # Movement classification
        movement = travel_insights.get("movement_classification", {})
        if movement:
            section["charts"].append(
                {
                    "type": "bar",
                    "title": "Movement Types",
                    "data": [
                        {"type": "Local", "count": movement.get("local_movements", 0)},
                        {
                            "type": "Medium",
                            "count": movement.get("medium_distance_movements", 0),
                        },
                        {
                            "type": "Long Distance",
                            "count": movement.get("long_distance_trips", 0),
                        },
                    ],
                }
            )

        return section

    def _generate_patterns_section(self, patterns: Dict) -> Dict:
        """Generate patterns analysis section."""
        section = {
            "title": "Patterns & Insights",
            "subtitle": "Hidden patterns in your digital life",
            "insights": [],
        }

        if not patterns:
            return section

        # Extract pattern insights
        timeline_patterns = patterns.get("timeline_patterns", {})
        activity_patterns = patterns.get("activity_patterns", {})
        # productivity_patterns = patterns.get("productivity_patterns", {})

        # Peak activity insights
        peak_hours = timeline_patterns.get("peak_activity_hours", {})
        if peak_hours:
            most_active = peak_hours.get("most_active_hour")
            period = peak_hours.get("peak_activity_period", "")
            if most_active is not None:
                section["insights"].append(
                    {
                        "text": f"You're most active at {most_active}:00 during the {period}",
                        "icon": "⏰",
                        "category": "Temporal",
                    }
                )

        # Activity balance
        balance = activity_patterns.get("digital_analog_balance", {})
        if balance:
            preference = balance.get("preference")
            if preference:
                section["insights"].append(
                    {
                        "text": f"You have a {preference.lower()} activity preference",
                        "icon": "⚖️",
                        "category": "Behavior",
                    }
                )

        return section

    def _generate_trends_section(self, trends: Dict) -> Dict:
        """Generate trends analysis section."""
        section = {
            "title": "Trends & Growth",
            "subtitle": "How you evolved throughout the year",
            "insights": [],
        }

        if not trends:
            return section

        # Growth insights
        growth_analysis = trends.get("growth_analysis", {})
        for data_type, growth_data in growth_analysis.items():
            growth_phase = growth_data.get("growth_phase")
            if growth_phase and growth_phase != "Stable":
                activity_name = data_type.replace("_", " ").title()
                section["insights"].append(
                    {
                        "text": f"{activity_name} showed {growth_phase.lower()}",
                        "icon": "📈",
                        "category": "Growth",
                    }
                )

        # Seasonal trends
        seasonal_trends = trends.get("seasonal_trends", {})
        for data_type, seasonal_data in seasonal_trends.items():
            peak_season = seasonal_data.get("peak_season")
            if peak_season:
                activity_name = data_type.replace("_", " ")
                section["insights"].append(
                    {
                        "text": f"{peak_season} was your peak {activity_name} season",
                        "icon": "🌟",
                        "category": "Seasonal",
                    }
                )

        return section

    def _generate_year_review_section(self, all_insights: Dict, year: int) -> Dict:
        """Generate year in review summary."""
        section = {
            "title": f"Your {year} Story",
            "subtitle": "A year that shaped your digital journey",
            "achievements": [],
            "memorable_moments": [],
            "growth_areas": [],
        }

        # Collect achievements from all categories
        achievements = []

        # Photo achievements
        photo_insights = all_insights.get("photos", {})
        if photo_insights:
            total_photos = photo_insights.get("total_photos", 0)
            if total_photos > 365:
                achievements.append(
                    f"📸 Captured over {total_photos:,} photos - that's more than one per day!"
                )

        # Message achievements
        message_insights = all_insights.get("messages", {})
        if message_insights:
            vocabulary = message_insights.get("vocabulary_insights", {})
            unique_words = vocabulary.get("unique_words", 0)
            if unique_words > 5000:
                achievements.append(
                    f"🗣️ Expanded vocabulary with {unique_words:,} unique words"
                )

        # Document achievements
        document_insights = all_insights.get("documents", {})
        if document_insights:
            content = document_insights.get("content_insights", {}).get("overview", {})
            total_words = content.get("total_words", 0)
            if total_words > 10000:
                achievements.append(
                    f"✍️ Wrote {total_words:,} words - like a short novel!"
                )

        # Travel achievements
        location_insights = all_insights.get("locations", {})
        if location_insights:
            travel = location_insights.get("travel_insights", {})
            distance = travel.get("distance_metrics", {}).get("total_distance_km", 0)
            if distance > 1000:
                achievements.append(
                    f"🌍 Traveled {distance:,.0f}km - exploring the world!"
                )

        section["achievements"] = achievements[:6]  # Top 6 achievements

        return section

    def _generate_social_cards_data(self, all_insights: Dict, year: int) -> List[Dict]:
        """Generate data for social media cards."""
        cards = []

        # Overview card
        cards.append(
            {
                "type": "overview",
                "title": f"My {year} Digital Life",
                "stats": self._get_top_stats_for_social(all_insights),
            }
        )

        # Category-specific cards
        for category, insights in all_insights.items():
            if insights and category in [
                "photos",
                "messages",
                "documents",
                "locations",
            ]:
                card = self._create_category_social_card(category, insights)
                if card:
                    cards.append(card)

        return cards

    def _generate_html_report(self, report_data: Dict) -> str:
        """Generate the complete HTML report."""

        # HTML template with inline CSS for Spotify Wrapped-style design
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>

    <!-- Favicon and icons -->
    <link rel="icon" type="image/x-icon" href="web/assets/favicon.ico">
    <link rel="icon" type="image/png" sizes="32x32" href="web/assets/favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="web/assets/favicon-16x16.png">
    <link rel="apple-touch-icon" sizes="180x180" href="web/assets/apple-touch-icon.png">

    <!-- PWA manifest -->
    <link rel="manifest" href="web/assets/manifest.json">

    <!-- Theme colors -->
    <meta name="theme-color" content="#FF6B6B">
    <meta name="msapplication-TileColor" content="#FF6B6B">

    <!-- Social media cards -->
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="Your personal year in review - Digital Life Wrapped">
    <meta property="og:image" content="web/assets/icons/social-card.png">
    <meta property="og:type" content="website">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="Your personal year in review - Digital Life Wrapped">
    <meta name="twitter:image" content="web/assets/icons/social-card.png">

    <style>
        {css_styles}
    </style>
</head>
<body>
    <div class="app">
        {header}
        {overview}
        {highlights}
        {sections}
        {year_review}
        {footer}
    </div>

    <script>
        {javascript}
    </script>
</body>
</html>
"""

        # Generate each section
        header = self._generate_header_html(report_data["metadata"])
        overview = self._generate_overview_html(report_data["overview"])
        highlights = self._generate_highlights_html(report_data["highlights"])

        # Generate main content sections
        sections = ""
        for section_name in [
            "work_progress",
            "emotional_journey",
            "photos",
            "communication",
            "writing",
            "travel",
            "patterns",
            "trends",
            "advice",
        ]:
            section_data = report_data.get(section_name)
            if section_data and self._section_has_content(section_data):
                sections += self._generate_section_html(section_data)

        year_review = self._generate_year_review_html(report_data["year_in_review"])
        footer = self._generate_footer_html(report_data["metadata"]["year"])

        # Insert content into template
        html_content = html_template.format(
            title=report_data["metadata"]["title"],
            css_styles=self._get_css_styles(),
            header=header,
            overview=overview,
            highlights=highlights,
            sections=sections,
            year_review=year_review,
            footer=footer,
            javascript=self._get_javascript(),
        )

        return html_content

    def _get_css_styles(self) -> str:
        """Get CSS styles for Spotify Wrapped-style design."""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #1e3c72, #2a5298, #1a1a2e);
            color: white;
            line-height: 1.6;
            overflow-x: hidden;
        }

        .app {
            min-height: 100vh;
        }

        .section {
            min-height: 100vh;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            position: relative;
        }

        .container {
            max-width: 800px;
            width: 100%;
            margin: 0 auto;
            text-align: center;
        }

        h1 {
            font-size: 3.5rem;
            font-weight: 900;
            margin-bottom: 1rem;
            background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #96ceb4);
            background-size: 300% 300%;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            animation: gradientShift 3s ease infinite;
        }

        h2 {
            font-size: 2.5rem;
            font-weight: 800;
            margin-bottom: 1rem;
            color: #fff;
        }

        h3 {
            font-size: 1.8rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }

        .subtitle {
            font-size: 1.2rem;
            opacity: 0.8;
            margin-bottom: 3rem;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 2rem;
            margin: 3rem 0;
        }

        .stat-card {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 2rem;
            border: 1px solid rgba(255, 255, 255, 0.2);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .stat-card:hover {
            transform: translateY(-10px);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        }

        .stat-value {
            font-size: 2.5rem;
            font-weight: 900;
            color: #4ecdc4;
            margin-bottom: 0.5rem;
        }

        .stat-label {
            font-size: 1rem;
            opacity: 0.9;
        }

        .stat-source {
            font-size: 0.75rem;
            opacity: 0.6;
            margin-top: 0.5rem;
            padding: 0.2rem 0.5rem;
            background: rgba(78, 205, 196, 0.1);
            border-radius: 8px;
            border-left: 2px solid #4ecdc4;
            transition: opacity 0.3s ease;
        }

        .stat-source:hover {
            opacity: 0.9;
        }

        .stat-icon {
            font-size: 2rem;
            margin-bottom: 1rem;
        }

        .highlights-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
            margin: 3rem 0;
        }

        .highlight-card {
            background: linear-gradient(135deg, rgba(255, 107, 107, 0.2), rgba(78, 205, 196, 0.2));
            border-radius: 20px;
            padding: 2rem;
            border: 1px solid rgba(255, 255, 255, 0.3);
            transition: transform 0.3s ease;
        }

        .highlight-card:hover {
            transform: scale(1.05);
        }

        .insights-list {
            list-style: none;
            text-align: left;
            margin: 2rem 0;
        }

        .insight-item {
            background: rgba(255, 255, 255, 0.1);
            margin: 1rem 0;
            padding: 1.5rem;
            border-radius: 15px;
            border-left: 4px solid #4ecdc4;
        }

        .achievement-card {
            background: linear-gradient(135deg, #667eea, #764ba2);
            border-radius: 20px;
            padding: 2rem;
            margin: 1rem;
            border: 2px solid #ffd700;
            box-shadow: 0 10px 30px rgba(255, 215, 0, 0.3);
        }

        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .fade-in {
            animation: fadeInUp 0.6s ease forwards;
        }

        .chart-container {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 2rem;
            margin: 2rem 0;
        }

        .category-badge {
            display: inline-block;
            background: rgba(78, 205, 196, 0.2);
            color: #4ecdc4;
            padding: 0.3rem 0.8rem;
            border-radius: 15px;
            font-size: 0.8rem;
            margin-left: 0.5rem;
        }

        .progress-bar {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            height: 8px;
            margin: 0.5rem 0;
            overflow: hidden;
        }

        .progress-fill {
            background: linear-gradient(45deg, #4ecdc4, #45b7d1);
            height: 100%;
            border-radius: 10px;
            transition: width 0.8s ease;
        }

        .insight-category {
            font-size: 0.9rem;
            opacity: 0.7;
            margin-top: 0.5rem;
        }

        .dynamic-section {
            background: linear-gradient(135deg, rgba(255, 107, 107, 0.05), rgba(78, 205, 196, 0.05));
            border: 1px solid rgba(78, 205, 196, 0.3);
        }

        .advice-item {
            background: linear-gradient(135deg, rgba(255, 193, 7, 0.1), rgba(255, 107, 107, 0.1));
            border-left: 4px solid #ffc107;
        }

        .footer {
            text-align: center;
            padding: 3rem 2rem;
            background: linear-gradient(135deg, #1a1a2e, #16213e);
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .generated-by {
            opacity: 0.7;
            font-size: 0.9rem;
            margin-top: 2rem;
        }

        @media (max-width: 768px) {
            h1 { font-size: 2.5rem; }
            h2 { font-size: 2rem; }
            .section { padding: 1rem; }
            .stats-grid { grid-template-columns: 1fr; }
            .highlights-grid { grid-template-columns: 1fr; }
        }
        """

    def _get_javascript(self) -> str:
        """Get JavaScript for interactive features."""
        return """
        // Smooth scrolling and animations
        document.addEventListener('DOMContentLoaded', function() {
            // Animate elements on scroll
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('fade-in');
                    }
                });
            });

            // Observe all cards and sections
            document.querySelectorAll('.stat-card, .highlight-card, .insight-item').forEach(el => {
                observer.observe(el);
            });

            // Add click handlers for social sharing
            document.querySelectorAll('.social-share-btn').forEach(btn => {
                btn.addEventListener('click', function() {
                    const text = this.dataset.text;
                    if (navigator.share) {
                        navigator.share({
                            title: `My Digital Life Wrapped ${data.metadata.year}`,
                            text: text
                        });
                    } else {
                        // Fallback: copy to clipboard
                        navigator.clipboard.writeText(text);
                        this.textContent = 'Copied!';
                        setTimeout(() => {
                            this.textContent = 'Share';
                        }, 2000);
                    }
                });
            });
        });
        """

    def _generate_header_html(self, metadata: Dict) -> str:
        """Generate header HTML."""
        return f"""
        <div class="section">
            <div class="container">
                <h1>{metadata['title']}</h1>
                <p class="subtitle">{metadata['subtitle']}</p>
                <p class="generated-by">Generated on {metadata['generated_at']}</p>
            </div>
        </div>
        """

    def _generate_overview_html(self, overview: Dict) -> str:
        """Generate overview section HTML."""
        stats_html = ""
        for stat in overview.get("stats", []):
            stats_html += f"""
            <div class="stat-card">
                <div class="stat-icon">{stat['icon']}</div>
                <div class="stat-value">{stat['value']}</div>
                <div class="stat-label">{stat['label']}</div>
                <div class="stat-description">{stat['description']}</div>
            </div>
            """

        return f"""
        <div class="section">
            <div class="container">
                <h2>{overview['title']}</h2>
                <p class="subtitle">{overview['subtitle']}</p>
                <div class="stats-grid">
                    {stats_html}
                </div>
            </div>
        </div>
        """

    def _generate_highlights_html(self, highlights: Dict) -> str:
        """Generate highlights section HTML."""
        cards_html = ""
        for card in highlights.get("cards", []):
            cards_html += f"""
            <div class="highlight-card">
                <div class="stat-icon">{card['icon']}</div>
                <p>{card['text']}</p>
                <small>{card['category']}</small>
            </div>
            """

        return f"""
        <div class="section">
            <div class="container">
                <h2>{highlights['title']}</h2>
                <p class="subtitle">{highlights['subtitle']}</p>
                <div class="highlights-grid">
                    {cards_html}
                </div>
            </div>
        </div>
        """

    def _generate_section_html(self, section_data: Dict) -> str:
        """Generate a content section HTML."""
        stats_html = ""
        for stat in section_data.get("stats", []):
            detail = (
                f"<small>{stat.get('detail', '')}</small>" if stat.get("detail") else ""
            )
            source = ""
            if stat.get("source"):
                source = f'<div class="stat-source" title="Data source: {stat["source"]}">📊 {stat["source"]}</div>'

            stats_html += f"""
            <div class="stat-card">
                <div class="stat-icon">{stat['icon']}</div>
                <div class="stat-value">{stat['value']}</div>
                <div class="stat-label">{stat['label']}</div>
                {detail}
                {source}
            </div>
            """

        insights_html = ""
        for insight in section_data.get("insights", []):
            category_badge = ""
            if "category" in insight:
                category_badge = (
                    f'<span class="category-badge">{insight["category"]}</span>'
                )

            item_class = "insight-item"
            if section_data.get("title") == "Your 2026 Action Plan":
                item_class = "insight-item advice-item"

            insights_html += f"""
            <li class="{item_class}">
                <span class="stat-icon">{insight['icon']}</span>
                {insight['text']}
                {category_badge}
            </li>
            """

        return f"""
        <div class="section">
            <div class="container">
                <h2>{section_data['title']}</h2>
                <p class="subtitle">{section_data['subtitle']}</p>
                <div class="stats-grid">
                    {stats_html}
                </div>
                {f'<ul class="insights-list">{insights_html}</ul>' if insights_html else ''}
            </div>
        </div>
        """

    def _generate_year_review_html(self, year_review: Dict) -> str:
        """Generate year in review HTML."""
        achievements_html = ""
        for achievement in year_review.get("achievements", []):
            achievements_html += f"""
            <div class="achievement-card">
                <p>{achievement}</p>
            </div>
            """

        return f"""
        <div class="section">
            <div class="container">
                <h2>{year_review['title']}</h2>
                <p class="subtitle">{year_review['subtitle']}</p>
                <div class="highlights-grid">
                    {achievements_html}
                </div>
            </div>
        </div>
        """

    def _generate_footer_html(self, year: str) -> str:
        """Generate footer HTML."""
        next_year = int(year) + 1
        return f"""
        <div class="footer" style="display: flex; justify-content: center; align-items: center; text-align: center; width: 100%;">
            <div class="container" style="text-align: center; width: 100%; max-width: 800px; margin: 0 auto;">
                <h3 style="text-align: center; margin: 0 auto 1rem auto; width: 100%;">Thank you for an amazing {year}! 🎉</h3>
                <p style="text-align: center; margin: 0 auto 2rem auto; width: 100%;">Here's to making {next_year} even better.</p>
                <p class="generated-by" style="text-align: center; margin: 2rem auto 0 auto; width: 100%;">
                    Generated with Digital Life Wrapped {year}<br>
                    Created by Daniel Nazarian
                </p>
            </div>
        </div>
        """

    # Helper methods for extracting insights
    def _get_photo_highlights(self, insights: Dict) -> List[str]:
        """Extract photo highlights."""
        highlights = []
        total_photos = insights.get("total_photos", 0)
        if total_photos > 0:
            highlights.append(f"📸 Captured {total_photos:,} moments!")

        temporal = insights.get("temporal_insights", {})
        if "most_active_month" in temporal:
            month = temporal["most_active_month"]["month"]
            count = temporal["most_active_month"]["count"]
            highlights.append(
                f"📅 {month} was your peak photography month with {count} photos!"
            )

        return highlights

    def _get_message_highlights(self, insights: Dict) -> List[str]:
        """Extract message highlights."""
        highlights = []
        total_messages = insights.get("total_messages", 0)
        if total_messages > 0:
            highlights.append(f"💬 Sent {total_messages:,} messages this year!")

        vocab = insights.get("vocabulary_insights", {})
        if "unique_words" in vocab:
            unique_words = vocab["unique_words"]
            highlights.append(
                f"📝 Used {unique_words:,} unique words in conversations!"
            )

        return highlights

    def _get_document_highlights(self, insights: Dict) -> List[str]:
        """Extract document highlights."""
        highlights = []
        total_docs = insights.get("total_documents", 0)
        content = insights.get("content_insights", {}).get("overview", {})
        total_words = content.get("total_words", 0)

        if total_docs > 0:
            highlights.append(f"📄 Created {total_docs:,} documents!")
        if total_words > 0:
            highlights.append(f"✍️ Wrote {total_words:,} words throughout the year!")

        return highlights

    def _get_location_highlights(self, insights: Dict) -> List[str]:
        """Extract location highlights."""
        highlights = []
        travel = insights.get("travel_insights", {})
        distance = travel.get("distance_metrics", {}).get("total_distance_km", 0)

        if distance > 0:
            highlights.append(f"🌍 Traveled {distance:,.0f}km!")

        geo = insights.get("geographic_insights", {})
        clusters = geo.get("location_clusters", {})
        unique_locations = clusters.get("unique_locations_visited", 0)

        if unique_locations > 0:
            highlights.append(f"📍 Visited {unique_locations} unique locations!")

        return highlights

    def _get_sentiment_highlights(self, insights: Dict) -> List[str]:
        """Extract sentiment highlights."""
        highlights = []
        overall = insights.get("overall_sentiment", {})
        dist = overall.get("distribution", {})

        positive_pct = dist.get("positive_percentage", 0)
        if positive_pct > 0:
            highlights.append(
                f"😊 {positive_pct:.0f}% of your communications were positive!"
            )

        return highlights

    def _get_category_icon(self, category: str) -> str:
        """Get icon for category."""
        icons = {
            "photos": "📸",
            "messages": "💬",
            "documents": "📝",
            "locations": "🌍",
            "sentiment": "😊",
        }
        return icons.get(category, "📊")

    def _get_top_stats_for_social(self, all_insights: Dict) -> List[Dict]:
        """Get top stats for social sharing."""
        stats = []

        # Get one key stat from each category
        for category, insights in all_insights.items():
            if category == "photos" and insights:
                total = insights.get("total_photos", 0)
                if total > 0:
                    stats.append(
                        {"label": "Photos", "value": f"{total:,}", "icon": "📸"}
                    )

            elif category == "messages" and insights:
                total = insights.get("total_messages", 0)
                if total > 0:
                    stats.append(
                        {"label": "Messages", "value": f"{total:,}", "icon": "💬"}
                    )

        return stats[:4]  # Top 4 stats

    def _create_category_social_card(
        self, category: str, insights: Dict
    ) -> Optional[Dict]:
        """Create social media card for a category."""
        if category == "photos":
            total = insights.get("total_photos", 0)
            if total > 0:
                return {
                    "type": category,
                    "title": "My Photography",
                    "main_stat": f"{total:,} photos captured",
                    "icon": "📸",
                }

        elif category == "messages":
            total = insights.get("total_messages", 0)
            if total > 0:
                return {
                    "type": category,
                    "title": "My Communications",
                    "main_stat": f"{total:,} messages sent",
                    "icon": "💬",
                }

        return None

    def _generate_work_progress_section(self, document_insights: Dict) -> Dict:
        """Generate work and progress analysis section."""
        section = {
            "title": "Your Work & Progress Journey",
            "subtitle": "What you accomplished and worked on this year",
            "stats": [],
            "charts": [],
            "insights": [],
        }

        if not document_insights:
            return section

        work_analysis = document_insights.get("work_progress_analysis", {})
        if not work_analysis:
            return section

        productivity_score = work_analysis.get("productivity_score", {})
        work_categories = work_analysis.get("work_categories", {})
        progress_indicators = work_analysis.get("progress_indicators", {})
        top_work_areas = work_analysis.get("top_work_areas", [])

        # Key statistics
        if productivity_score:
            section["stats"].append(
                {
                    "value": f"{productivity_score.get('score', 0):.0f}%",
                    "label": "Productivity Score",
                    "icon": "📈",
                    "detail": f"{productivity_score.get('interpretation', 'Unknown')} productivity level",
                    "source": "Work pattern analysis",
                }
            )

            section["stats"].append(
                {
                    "value": f"{productivity_score.get('completion_rate', 0):.0f}%",
                    "label": "Completion Rate",
                    "icon": "✅",
                    "source": "Task completion tracking",
                }
            )

        # Top work areas
        if top_work_areas:
            for area in top_work_areas[:2]:  # Top 2 areas
                section["stats"].append(
                    {
                        "value": str(area["total_activity"]),
                        "label": f"{area['category']} Activities",
                        "icon": "🎯",
                        "detail": f"Top item: {area['top_item'][:30]}...",
                        "source": "Content pattern recognition",
                    }
                )

        # Progress breakdown chart
        if progress_indicators:
            section["charts"].append(
                {
                    "type": "pie",
                    "title": "Progress Distribution",
                    "data": [
                        {
                            "label": "Completed",
                            "value": progress_indicators.get("completed", 0),
                        },
                        {
                            "label": "In Progress",
                            "value": progress_indicators.get("in_progress", 0),
                        },
                        {
                            "label": "Started",
                            "value": progress_indicators.get("started", 0),
                        },
                        {
                            "label": "Blocked",
                            "value": progress_indicators.get("blocked", 0),
                        },
                    ],
                }
            )

        # TODO/Task breakdown chart
        if "tasks" in work_categories and work_categories["tasks"]:
            task_data = work_categories["tasks"]
            section["charts"].append(
                {
                    "type": "pie",
                    "title": "TODO Activities Breakdown",
                    "data": [
                        {"task": item["item"][:30], "mentions": item["mentions"]}
                        for item in task_data[:6]  # Top 6 tasks
                    ],
                }
            )

        # Work categories distribution
        if work_categories:
            section["charts"].append(
                {
                    "type": "bar",
                    "title": "Work Categories Activity",
                    "data": [
                        {
                            "category": category.title(),
                            "total_activity": sum(item["mentions"] for item in items),
                        }
                        for category, items in work_categories.items()
                        if items
                    ],
                }
            )

        # Work categories insights
        for category, items in work_categories.items():
            if items:
                top_item = items[0]["item"]
                total_mentions = sum(item["mentions"] for item in items)
                section["insights"].append(
                    {
                        "text": f"Your top {category} focus was '{top_item}' with {total_mentions} mentions",
                        "icon": "🎯",
                        "category": category.title(),
                    }
                )

        return section

    def _generate_emotional_journey_section(self, document_insights: Dict) -> Dict:
        """Generate emotional journey analysis section."""
        section = {
            "title": "Your Emotional Journey",
            "subtitle": "The feelings and themes that defined your year",
            "stats": [],
            "charts": [],
            "insights": [],
        }

        if not document_insights:
            return section

        content_themes = document_insights.get("content_themes", {})
        if not content_themes:
            return section

        emotional_themes = content_themes.get("emotional_themes", {})
        life_areas = content_themes.get("life_areas", {})
        dominant_emotion = content_themes.get("dominant_emotion", "neutral")
        primary_life_area = content_themes.get("primary_life_area", "general")

        # Key emotional stats
        if emotional_themes:
            section["stats"].append(
                {
                    "value": dominant_emotion.title(),
                    "label": "Dominant Emotion",
                    "icon": self._get_emotion_icon(dominant_emotion),
                    "source": "Emotional theme analysis",
                }
            )

            # Top emotional theme percentage
            if dominant_emotion in emotional_themes:
                percentage = emotional_themes[dominant_emotion]["percentage"]
                section["stats"].append(
                    {
                        "value": f"{percentage}%",
                        "label": f"{dominant_emotion.title()} Content",
                        "icon": "💭",
                        "source": "Content sentiment analysis",
                    }
                )

        if primary_life_area != "general":
            section["stats"].append(
                {
                    "value": primary_life_area.title(),
                    "label": "Primary Life Focus",
                    "icon": self._get_life_area_icon(primary_life_area),
                    "source": "Content categorization",
                }
            )

        # Emotional distribution chart
        if emotional_themes:
            section["charts"].append(
                {
                    "type": "bar",
                    "title": "Emotional Themes Distribution",
                    "data": [
                        {"emotion": emotion.title(), "percentage": data["percentage"]}
                        for emotion, data in emotional_themes.items()
                    ],
                }
            )

        # Life areas chart
        if life_areas:
            section["charts"].append(
                {
                    "type": "pie",
                    "title": "Life Areas Focus",
                    "data": [
                        {"area": area.title(), "percentage": data["percentage"]}
                        for area, data in life_areas.items()
                    ],
                }
            )

        # Insights about emotional patterns
        if emotional_themes:
            positive_count = emotional_themes.get("positive", {}).get("count", 0)
            negative_count = emotional_themes.get("negative", {}).get("count", 0)

            if positive_count > negative_count * 2:
                section["insights"].append(
                    {
                        "text": "Your content reflects a predominantly positive and optimistic outlook",
                        "icon": "😊",
                        "category": "Positivity",
                    }
                )
            elif negative_count > positive_count * 1.5:
                section["insights"].append(
                    {
                        "text": "Your writing shows resilience through challenges and difficulties",
                        "icon": "💪",
                        "category": "Resilience",
                    }
                )

            if "reflective" in emotional_themes:
                section["insights"].append(
                    {
                        "text": f"You showed thoughtful reflection in {emotional_themes['reflective']['percentage']:.1f}% of your content",
                        "icon": "🤔",
                        "category": "Reflection",
                    }
                )

        return section

    def _get_emotion_icon(self, emotion: str) -> str:
        """Get icon for emotion type."""
        emotion_icons = {
            "positive": "😊",
            "negative": "😔",
            "reflective": "🤔",
            "motivated": "🚀",
            "neutral": "😐",
        }
        return emotion_icons.get(emotion, "💭")

    def _get_life_area_icon(self, area: str) -> str:
        """Get icon for life area."""
        area_icons = {
            "career": "💼",
            "personal": "👥",
            "health": "🏃",
            "learning": "📚",
            "creativity": "🎨",
            "travel": "✈️",
            "general": "📝",
        }
        return area_icons.get(area, "📊")

    def _section_has_content(self, section_data: Dict) -> bool:
        """Check if a section has meaningful content to display."""
        if not section_data:
            return False

        # Check if section has any stats, charts, or insights
        has_stats = bool(section_data.get("stats"))
        has_charts = bool(section_data.get("charts"))
        has_insights = bool(section_data.get("insights"))

        return has_stats or has_charts or has_insights

    def _generate_monthly_word_data(self, document_insights: Dict) -> List[Dict]:
        """Generate monthly word count data for visualization."""
        # This would need to be computed from the document data
        # For now, return a placeholder structure
        work_analysis = document_insights.get("work_progress_analysis", {})
        timeline = work_analysis.get("timeline_progress", {})

        monthly_data = []
        for month, data in timeline.items():
            # Estimate words based on documents and average
            doc_count = data.get("document_count", 0)
            estimated_words = doc_count * 200  # Rough estimate
            monthly_data.append(
                {"month": month, "words": estimated_words, "documents": doc_count}
            )

        return monthly_data

    def _generate_advice_section(self, all_insights: Dict, year: int) -> Dict:
        """Generate personalized advice and recommendations."""
        section = {
            "title": f"Your {year + 1} Action Plan",
            "subtitle": "Personalized recommendations based on your digital life patterns",
            "stats": [],
            "insights": [],
        }

        advice_items = []
        document_insights = all_insights.get("documents", {})

        # Productivity advice
        if document_insights:
            work_analysis = document_insights.get("work_progress_analysis", {})
            productivity_score = work_analysis.get("productivity_score", {})

            if productivity_score:
                score = productivity_score.get("score", 0)
                completion_rate = productivity_score.get("completion_rate", 0)
                blocked_rate = productivity_score.get("blocked_rate", 0)

                if score < 50:
                    advice_items.append(
                        {
                            "text": "Focus on breaking large tasks into smaller, manageable pieces to improve completion rates",
                            "icon": "🎯",
                            "category": "Productivity",
                        }
                    )

                if completion_rate < 30:
                    advice_items.append(
                        {
                            "text": "Set specific deadlines and use time-blocking to increase task completion",
                            "icon": "⏰",
                            "category": "Time Management",
                        }
                    )

                if blocked_rate > 20:
                    advice_items.append(
                        {
                            "text": "Create a 'blocked tasks' review process to identify and remove obstacles",
                            "icon": "🔧",
                            "category": "Problem Solving",
                        }
                    )

        # Emotional wellness advice
        content_themes = document_insights.get("content_themes", {})
        emotional_themes = content_themes.get("emotional_themes", {})

        if emotional_themes:
            negative_count = emotional_themes.get("negative", {}).get("count", 0)
            positive_count = emotional_themes.get("positive", {}).get("count", 0)
            reflective_count = emotional_themes.get("reflective", {}).get("count", 0)

            if negative_count > positive_count:
                advice_items.append(
                    {
                        "text": "Consider adding a daily gratitude or positive reflection practice to your routine",
                        "icon": "🌟",
                        "category": "Wellness",
                    }
                )

            if reflective_count < 5:
                advice_items.append(
                    {
                        "text": "Try weekly reflection sessions to process experiences and plan ahead",
                        "icon": "🤔",
                        "category": "Self-Development",
                    }
                )

        # Writing and documentation advice
        if document_insights:
            total_docs = document_insights.get("total_documents", 0)
            content = document_insights.get("content_insights", {}).get("overview", {})
            total_words = content.get("total_words", 0)

            if total_docs > 0 and total_words / total_docs < 150:
                advice_items.append(
                    {
                        "text": "Try expanding your writing with more detailed descriptions and analysis",
                        "icon": "📝",
                        "category": "Writing",
                    }
                )

            temporal = document_insights.get("temporal_insights", {})
            if "quarterly_breakdown" in temporal:
                quarters = temporal["quarterly_breakdown"]
                q4_docs = quarters.get("Q4", {}).get("documents_created", 0)
                if q4_docs < total_docs / 4 * 0.7:  # 30% below average
                    advice_items.append(
                        {
                            "text": "Plan for consistent year-end documentation and reflection activities",
                            "icon": "📅",
                            "category": "Planning",
                        }
                    )

        # Learning and growth advice
        work_categories = work_analysis.get("work_categories", {})
        if "learning" in work_categories:
            learning_items = work_categories["learning"]
            if len(learning_items) < 3:
                advice_items.append(
                    {
                        "text": "Diversify your learning by exploring new subjects or skills outside your main focus",
                        "icon": "📚",
                        "category": "Learning",
                    }
                )

        # General motivation advice
        if not advice_items:
            advice_items.extend(
                [
                    {
                        "text": "Continue your excellent documentation habits - they're building a valuable personal knowledge base",
                        "icon": "📖",
                        "category": "Motivation",
                    },
                    {
                        "text": "Consider setting monthly themes to bring more intention to your activities",
                        "icon": "🎨",
                        "category": "Organization",
                    },
                ]
            )

        # Add stats about advice categories
        advice_categories = {}
        for advice in advice_items:
            category = advice["category"]
            advice_categories[category] = advice_categories.get(category, 0) + 1

        if advice_categories:
            top_category = max(advice_categories, key=advice_categories.get)
            section["stats"].append(
                {
                    "value": top_category,
                    "label": "Focus Area",
                    "icon": "🎯",
                    "source": "Content focus analysis",
                }
            )

            section["stats"].append(
                {
                    "value": str(len(advice_items)),
                    "label": "Action Items",
                    "icon": "📋",
                    "source": "AI recommendations",
                }
            )

        section["insights"] = advice_items[:6]  # Limit to top 6 pieces of advice

        return section
