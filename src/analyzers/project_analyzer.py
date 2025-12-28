"""
Project Tracking Analyzer for Digital Life Wrapped
Analyzes long-term projects, development patterns, and goal achievement tracking
"""

import re
from typing import Dict, List, Any
from collections import defaultdict, Counter
import pandas as pd


class ProjectAnalyzer:
    """
    Analyzes project-related entries to track long-term goals, development patterns, and achievements.
    """

    def __init__(self):
        # Project identification keywords
        self.project_keywords = {
            "development": {
                "code",
                "coding",
                "programming",
                "develop",
                "development",
                "build",
                "building",
                "app",
                "application",
                "website",
                "software",
                "system",
                "api",
                "database",
                "framework",
                "library",
                "repository",
                "github",
                "git",
                "commit",
                "branch",
                "merge",
                "deploy",
                "release",
            },
            "creative": {
                "design",
                "designing",
                "art",
                "artwork",
                "creative",
                "create",
                "creating",
                "write",
                "writing",
                "book",
                "novel",
                "story",
                "music",
                "song",
                "album",
                "video",
                "film",
                "photography",
                "photo",
                "painting",
                "drawing",
                "craft",
                "make",
                "making",
            },
            "business": {
                "business",
                "startup",
                "company",
                "venture",
                "entrepreneur",
                "launch",
                "launching",
                "product",
                "service",
                "client",
                "customer",
                "marketing",
                "sales",
                "revenue",
                "profit",
                "strategy",
                "plan",
            },
            "learning": {
                "learn",
                "learning",
                "study",
                "studying",
                "course",
                "class",
                "education",
                "skill",
                "training",
                "practice",
                "master",
                "improve",
                "tutorial",
                "certification",
                "degree",
                "research",
                "knowledge",
            },
            "personal": {
                "goal",
                "goals",
                "habit",
                "habits",
                "routine",
                "challenge",
                "resolution",
                "improvement",
                "growth",
                "development",
                "journey",
                "transformation",
                "change",
                "lifestyle",
                "health",
                "fitness",
            },
            "content": {
                "blog",
                "blogging",
                "youtube",
                "channel",
                "podcast",
                "content",
                "social media",
                "post",
                "article",
                "newsletter",
                "publish",
                "publishing",
                "audience",
                "followers",
                "subscribers",
            },
        }

        # Project phase indicators
        self.project_phases = {
            "planning": {
                "plan",
                "planning",
                "idea",
                "brainstorm",
                "concept",
                "design",
                "outline",
                "structure",
                "strategy",
                "roadmap",
                "research",
                "analyze",
                "prepare",
                "organize",
                "setup",
            },
            "development": {
                "work",
                "working",
                "develop",
                "build",
                "create",
                "implement",
                "code",
                "write",
                "make",
                "progress",
                "continue",
                "iterate",
                "refine",
                "improve",
                "update",
                "modify",
            },
            "testing": {
                "test",
                "testing",
                "debug",
                "fix",
                "review",
                "validate",
                "verify",
                "check",
                "evaluate",
                "assess",
                "trial",
                "experiment",
            },
            "completion": {
                "finish",
                "complete",
                "done",
                "finished",
                "completed",
                "launch",
                "release",
                "publish",
                "deliver",
                "ship",
                "deploy",
                "final",
            },
            "maintenance": {
                "maintain",
                "update",
                "fix",
                "patch",
                "support",
                "monitor",
                "optimize",
                "enhance",
                "upgrade",
                "improve",
                "iterate",
            },
        }

        # Project success indicators
        self.success_indicators = {
            "positive": {
                "success",
                "successful",
                "achievement",
                "accomplished",
                "completed",
                "launched",
                "published",
                "finished",
                "done",
                "milestone",
                "breakthrough",
                "progress",
                "improved",
                "better",
                "good",
                "great",
                "excellent",
                "amazing",
                "proud",
                "satisfied",
            },
            "neutral": {
                "okay",
                "fine",
                "normal",
                "standard",
                "regular",
                "continue",
                "ongoing",
                "progress",
                "working",
                "developing",
                "building",
            },
            "challenges": {
                "problem",
                "issue",
                "challenge",
                "difficult",
                "hard",
                "stuck",
                "blocked",
                "frustrated",
                "struggle",
                "failing",
                "failed",
                "setback",
                "delay",
                "behind",
                "slow",
                "overwhelming",
            },
        }

        # Milestone patterns
        self.milestone_patterns = [
            r"(?:milestone|goal|target|objective):\s*(.+)",
            r"(?:achieved|completed|finished|reached)\s+(.+)",
            r"(?:launched|released|published|deployed)\s+(.+)",
            r"(?:version|v)\s*(\d+(?:\.\d+)*)",
            r"(?:phase|stage|step)\s*(\d+)",
            r"(\d+)%\s*(?:complete|done|finished)",
        ]

        # Time and duration patterns
        self.duration_patterns = [
            r"(?:for|took|spent)\s+(\d+)\s*(?:day|days)",
            r"(?:for|took|spent)\s+(\d+)\s*(?:week|weeks)",
            r"(?:for|took|spent)\s+(\d+)\s*(?:month|months)",
            r"(?:for|took|spent)\s+(\d+)\s*(?:hour|hours)",
            r"(\d+)\s*(?:day|week|month)\s*project",
        ]

        # Technology and tool patterns
        self.tech_patterns = {
            "programming_languages": {
                "python",
                "javascript",
                "java",
                "c++",
                "c#",
                "ruby",
                "php",
                "swift",
                "kotlin",
                "go",
                "rust",
                "typescript",
                "html",
                "css",
            },
            "frameworks": {
                "react",
                "angular",
                "vue",
                "django",
                "flask",
                "spring",
                "express",
                "laravel",
                "rails",
                "nextjs",
                "gatsby",
            },
            "tools": {
                "git",
                "github",
                "gitlab",
                "docker",
                "kubernetes",
                "aws",
                "azure",
                "gcp",
                "firebase",
                "mongodb",
                "mysql",
                "postgresql",
                "redis",
                "elasticsearch",
                "jenkins",
                "figma",
                "sketch",
            },
            "platforms": {
                "ios",
                "android",
                "web",
                "desktop",
                "mobile",
                "cloud",
                "api",
                "backend",
                "frontend",
                "fullstack",
            },
        }

    def analyze_projects(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze project patterns from standardized entries.

        Args:
            entries: List of standardized entries containing project data

        Returns:
            Comprehensive project analysis results
        """
        if not entries:
            return {"error": "No project data provided"}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(
            [
                {
                    "id": entry.get("id", ""),
                    "text": entry.get("text", ""),
                    "timestamp": entry.get("timestamp"),
                    "source_type": entry.get("source_type", ""),
                    "metadata": entry.get("metadata", {}),
                }
                for entry in entries
            ]
        )

        # Extract project information from each entry
        df = self._extract_project_info(df)

        # Filter to project entries only
        project_df = df[df["is_project"]].copy()

        if len(project_df) == 0:
            return {"error": "No project entries detected"}

        insights = {
            "total_project_entries": len(project_df),
            "project_overview": self._analyze_project_overview(project_df),
            "project_categories": self._analyze_project_categories(project_df),
            "project_lifecycle": self._analyze_project_lifecycle(project_df),
            "success_patterns": self._analyze_success_patterns(project_df),
            "technology_trends": self._analyze_technology_trends(project_df),
            "productivity_insights": self._analyze_project_productivity(project_df),
            "milestone_tracking": self._analyze_milestones(project_df),
            "project_timeline": self._analyze_project_timeline(project_df),
            "collaboration_patterns": self._analyze_collaboration_patterns(project_df),
            "learning_progression": self._analyze_learning_progression(project_df),
            "recommendations": self._generate_project_recommendations(project_df),
        }

        return insights

    def _extract_project_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract project-specific information from text entries."""
        df["is_project"] = False
        df["project_type"] = "other"
        df["project_phase"] = "development"
        df["success_sentiment"] = "neutral"
        df["technologies"] = ""
        df["has_milestone"] = False
        df["project_scope"] = "small"

        for idx, row in df.iterrows():
            text = str(row["text"])
            text_lower = text.lower()

            # Check if this is a project-related entry
            project_score = self._calculate_project_score(text_lower)
            if project_score >= 0.3:
                df.at[idx, "is_project"] = True

                # Determine project type
                project_type = self._determine_project_type(text_lower)
                df.at[idx, "project_type"] = project_type

                # Determine project phase
                phase = self._determine_project_phase(text_lower)
                df.at[idx, "project_phase"] = phase

                # Analyze success sentiment
                sentiment = self._analyze_success_sentiment(text_lower)
                df.at[idx, "success_sentiment"] = sentiment

                # Extract technologies mentioned
                technologies = self._extract_technologies(text_lower)
                df.at[idx, "technologies"] = ", ".join(technologies)

                # Check for milestones
                has_milestone = self._has_milestone_indicators(text)
                df.at[idx, "has_milestone"] = has_milestone

                # Estimate project scope
                scope = self._estimate_project_scope(text_lower)
                df.at[idx, "project_scope"] = scope

        return df

    def _calculate_project_score(self, text: str) -> float:
        """Calculate likelihood that text describes project work."""
        score = 0.0
        words = set(text.split())

        # Check for project keywords
        for project_type, keywords in self.project_keywords.items():
            matches = len(words.intersection(keywords))
            score += matches * 0.15

        # Check for phase indicators
        for phase, indicators in self.project_phases.items():
            matches = len(words.intersection(indicators))
            score += matches * 0.1

        # Check for milestone patterns
        for pattern in self.milestone_patterns:
            if re.search(pattern, text):
                score += 0.2

        # Check for technology mentions
        all_tech_words = set()
        for tech_type in self.tech_patterns.values():
            all_tech_words.update(tech_type)

        tech_matches = len(words.intersection(all_tech_words))
        score += tech_matches * 0.1

        return min(score, 1.0)

    def _determine_project_type(self, text: str) -> str:
        """Determine the type of project from text content."""
        words = set(text.split())
        type_scores = {}

        for project_type, keywords in self.project_keywords.items():
            matches = len(words.intersection(keywords))
            if matches > 0:
                type_scores[project_type] = matches

        if type_scores:
            return max(type_scores, key=type_scores.get)
        else:
            return "other"

    def _determine_project_phase(self, text: str) -> str:
        """Determine what phase of the project this entry represents."""
        words = set(text.split())
        phase_scores = {}

        for phase, indicators in self.project_phases.items():
            matches = len(words.intersection(indicators))
            if matches > 0:
                phase_scores[phase] = matches

        if phase_scores:
            return max(phase_scores, key=phase_scores.get)
        else:
            return "development"  # Default phase

    def _analyze_success_sentiment(self, text: str) -> str:
        """Analyze the success sentiment of project work."""
        words = set(text.split())

        positive_score = len(words.intersection(self.success_indicators["positive"]))
        negative_score = len(words.intersection(self.success_indicators["challenges"]))

        if positive_score > negative_score:
            return "positive"
        elif negative_score > positive_score:
            return "challenges"
        else:
            return "neutral"

    def _extract_technologies(self, text: str) -> List[str]:
        """Extract technologies and tools mentioned in the text."""
        words = set(text.split())
        technologies = []

        for tech_type, tech_words in self.tech_patterns.items():
            matches = words.intersection(tech_words)
            technologies.extend(list(matches))

        return technologies

    def _has_milestone_indicators(self, text: str) -> bool:
        """Check if text contains milestone indicators."""
        for pattern in self.milestone_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True

        milestone_words = {
            "milestone",
            "goal",
            "achievement",
            "completed",
            "finished",
            "launched",
        }
        words = set(text.lower().split())
        return bool(words.intersection(milestone_words))

    def _estimate_project_scope(self, text: str) -> str:
        """Estimate project scope based on indicators in text."""
        large_scope_indicators = {
            "months",
            "year",
            "years",
            "large",
            "big",
            "major",
            "enterprise",
            "complex",
            "comprehensive",
            "full-scale",
            "production",
            "launch",
        }
        small_scope_indicators = {
            "quick",
            "simple",
            "small",
            "mini",
            "prototype",
            "test",
            "experiment",
            "trial",
            "poc",
            "proof of concept",
            "demo",
        }

        words = set(text.split())

        large_matches = len(words.intersection(large_scope_indicators))
        small_matches = len(words.intersection(small_scope_indicators))

        if large_matches > small_matches:
            return "large"
        elif small_matches > 0:
            return "small"
        else:
            return "medium"

    def _analyze_project_overview(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall project statistics and patterns."""
        overview = {
            "total_project_entries": len(df),
            "project_type_distribution": df["project_type"].value_counts().to_dict(),
            "phase_distribution": df["project_phase"].value_counts().to_dict(),
            "success_sentiment_distribution": df["success_sentiment"]
            .value_counts()
            .to_dict(),
            "scope_distribution": df["project_scope"].value_counts().to_dict(),
        }

        # Calculate project success rate
        total_entries = len(df)
        positive_entries = len(df[df["success_sentiment"] == "positive"])
        challenge_entries = len(df[df["success_sentiment"] == "challenges"])

        overview["project_health"] = {
            "success_rate": (
                round((positive_entries / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "challenge_rate": (
                round((challenge_entries / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "overall_sentiment": (
                "positive"
                if positive_entries > challenge_entries
                else (
                    "challenging" if challenge_entries > positive_entries else "neutral"
                )
            ),
        }

        # Milestone frequency
        milestone_entries = len(df[df["has_milestone"]])
        overview["milestone_tracking"] = {
            "entries_with_milestones": milestone_entries,
            "milestone_frequency": (
                round((milestone_entries / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
        }

        return overview

    def _analyze_project_categories(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze different project categories and their characteristics."""
        category_analysis = {}

        type_counts = df["project_type"].value_counts()
        total_entries = len(df)

        category_analysis["type_breakdown"] = [
            {
                "type": project_type,
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for project_type, count in type_counts.items()
        ]

        category_analysis["primary_focus"] = (
            type_counts.index[0] if len(type_counts) > 0 else "other"
        )

        # Analyze success rates by category
        category_success = {}
        for project_type in type_counts.index:
            type_df = df[df["project_type"] == project_type]
            positive_count = len(type_df[type_df["success_sentiment"] == "positive"])
            success_rate = (
                (positive_count / len(type_df)) * 100 if len(type_df) > 0 else 0
            )
            category_success[project_type] = round(success_rate, 1)

        category_analysis["success_rates_by_type"] = category_success

        # Technology usage by project type
        if "technologies" in df.columns:
            tech_by_type = self._analyze_tech_by_project_type(df)
            category_analysis["technology_patterns"] = tech_by_type

        return category_analysis

    def _analyze_tech_by_project_type(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze technology usage patterns by project type."""
        tech_patterns = {}

        for project_type in df["project_type"].unique():
            type_df = df[df["project_type"] == project_type]
            all_techs = []

            for tech_list in type_df["technologies"]:
                if tech_list:
                    techs = [t.strip() for t in tech_list.split(",")]
                    all_techs.extend(techs)

            if all_techs:
                tech_counts = Counter(all_techs)
                tech_patterns[project_type] = [
                    {"technology": tech, "count": count}
                    for tech, count in tech_counts.most_common(5)
                ]

        return tech_patterns

    def _analyze_project_lifecycle(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze project lifecycle and phase progression."""
        lifecycle_analysis = {}

        phase_counts = df["project_phase"].value_counts()
        total_entries = len(df)

        lifecycle_analysis["phase_distribution"] = {
            phase: {
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for phase, count in phase_counts.items()
        }

        lifecycle_analysis["dominant_phase"] = (
            phase_counts.index[0] if len(phase_counts) > 0 else "development"
        )

        # Phase progression analysis
        if "timestamp" in df.columns:
            phase_progression = self._analyze_phase_progression(df)
            lifecycle_analysis.update(phase_progression)

        # Completion indicators
        completion_phases = ["completion", "maintenance"]
        completion_entries = len(df[df["project_phase"].isin(completion_phases)])
        lifecycle_analysis["completion_indicators"] = {
            "completed_projects": completion_entries,
            "completion_rate": (
                round((completion_entries / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
        }

        return lifecycle_analysis

    def _analyze_phase_progression(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze how projects progress through different phases."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates = df_with_dates.sort_values("timestamp")

        progression = {}

        # Analyze phase transitions over time
        phase_transitions = []
        prev_phase = None

        for _, row in df_with_dates.iterrows():
            current_phase = row["project_phase"]
            if prev_phase and prev_phase != current_phase:
                phase_transitions.append((prev_phase, current_phase))
            prev_phase = current_phase

        if phase_transitions:
            transition_counts = Counter(phase_transitions)
            progression["common_transitions"] = [
                {"from": from_phase, "to": to_phase, "count": count}
                for (from_phase, to_phase), count in transition_counts.most_common(5)
            ]

        # Monthly phase activity
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
        monthly_phases = df_with_dates.groupby("month")["project_phase"].apply(
            lambda x: x.value_counts().to_dict()
        )

        if not monthly_phases.empty:
            progression["monthly_phase_activity"] = {
                str(month): phases for month, phases in monthly_phases.items()
            }

        return progression

    def _analyze_success_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze patterns related to project success and challenges."""
        success_analysis = {}

        sentiment_counts = df["success_sentiment"].value_counts()
        total_entries = len(df)

        success_analysis["sentiment_distribution"] = {
            sentiment: {
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for sentiment, count in sentiment_counts.items()
        }

        # Success by project type
        type_success = {}
        for project_type in df["project_type"].unique():
            type_df = df[df["project_type"] == project_type]
            positive_rate = (
                (
                    len(type_df[type_df["success_sentiment"] == "positive"])
                    / len(type_df)
                )
                * 100
                if len(type_df) > 0
                else 0
            )
            type_success[project_type] = round(positive_rate, 1)

        success_analysis["success_by_project_type"] = type_success

        # Success by project phase
        phase_success = {}
        for phase in df["project_phase"].unique():
            phase_df = df[df["project_phase"] == phase]
            positive_rate = (
                (
                    len(phase_df[phase_df["success_sentiment"] == "positive"])
                    / len(phase_df)
                )
                * 100
                if len(phase_df) > 0
                else 0
            )
            phase_success[phase] = round(positive_rate, 1)

        success_analysis["success_by_phase"] = phase_success

        # Challenge identification
        challenge_entries = df[df["success_sentiment"] == "challenges"]
        if not challenge_entries.empty:
            success_analysis["challenge_patterns"] = {
                "most_challenging_type": challenge_entries["project_type"]
                .value_counts()
                .index[0],
                "most_challenging_phase": challenge_entries["project_phase"]
                .value_counts()
                .index[0],
                "challenge_frequency": round(
                    (len(challenge_entries) / total_entries) * 100, 1
                ),
            }

        return success_analysis

    def _analyze_technology_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze technology usage and trends."""
        tech_analysis = {}

        # Extract all technologies
        all_technologies = []
        for tech_list in df["technologies"]:
            if tech_list:
                techs = [t.strip() for t in tech_list.split(",")]
                all_technologies.extend(techs)

        if not all_technologies:
            return {"error": "No technologies detected"}

        tech_counts = Counter(all_technologies)

        tech_analysis["most_used_technologies"] = [
            {"technology": tech, "count": count}
            for tech, count in tech_counts.most_common(10)
        ]

        tech_analysis["technology_diversity"] = {
            "unique_technologies": len(tech_counts),
            "total_mentions": len(all_technologies),
            "diversity_score": (
                round(len(tech_counts) / len(all_technologies), 2)
                if all_technologies
                else 0
            ),
        }

        # Technology categories
        tech_by_category = defaultdict(list)
        for tech in all_technologies:
            category = self._categorize_technology(tech)
            tech_by_category[category].append(tech)

        tech_analysis["technology_categories"] = {
            category: len(techs) for category, techs in tech_by_category.items()
        }

        # Technology trends over time
        if "timestamp" in df.columns:
            tech_trends = self._analyze_tech_trends_over_time(df)
            tech_analysis.update(tech_trends)

        return tech_analysis

    def _categorize_technology(self, tech: str) -> str:
        """Categorize a technology into its type."""
        tech_lower = tech.lower()

        for category, tech_set in self.tech_patterns.items():
            if tech_lower in tech_set:
                return category

        return "other"

    def _analyze_tech_trends_over_time(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze how technology usage changes over time."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates = df_with_dates.sort_values("timestamp")

        trends = {}

        # Monthly technology usage
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")

        monthly_tech_usage = defaultdict(lambda: defaultdict(int))
        for _, row in df_with_dates.iterrows():
            month = row["month"]
            if row["technologies"]:
                techs = [t.strip() for t in row["technologies"].split(",")]
                for tech in techs:
                    monthly_tech_usage[str(month)][tech] += 1

        if monthly_tech_usage:
            # Find trending technologies
            tech_growth = {}
            months = sorted(monthly_tech_usage.keys())

            if len(months) >= 2:
                first_half = months[: len(months) // 2]
                second_half = months[len(months) // 2 :]

                first_half_techs = defaultdict(int)
                second_half_techs = defaultdict(int)

                for month in first_half:
                    for tech, count in monthly_tech_usage[month].items():
                        first_half_techs[tech] += count

                for month in second_half:
                    for tech, count in monthly_tech_usage[month].items():
                        second_half_techs[tech] += count

                # Calculate growth
                for tech in set(
                    list(first_half_techs.keys()) + list(second_half_techs.keys())
                ):
                    first_count = first_half_techs[tech]
                    second_count = second_half_techs[tech]

                    if first_count > 0:
                        growth = ((second_count - first_count) / first_count) * 100
                        tech_growth[tech] = round(growth, 1)

                # Sort by growth
                growing_techs = sorted(
                    [
                        (tech, growth)
                        for tech, growth in tech_growth.items()
                        if growth > 20
                    ],
                    key=lambda x: x[1],
                    reverse=True,
                )

                trends["trending_technologies"] = [
                    {"technology": tech, "growth_percentage": growth}
                    for tech, growth in growing_techs[:5]
                ]

        return trends

    def _analyze_project_productivity(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze productivity patterns in project work."""
        productivity_analysis = {}

        # Project activity frequency
        if "timestamp" in df.columns:
            temporal_productivity = self._analyze_temporal_project_productivity(df)
            productivity_analysis.update(temporal_productivity)

        # Milestone achievement rate
        total_entries = len(df)
        milestone_entries = len(df[df["has_milestone"]])

        productivity_analysis["milestone_productivity"] = {
            "milestone_achievement_rate": (
                round((milestone_entries / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "milestones_per_week": self._calculate_milestone_frequency(df),
        }

        # Project scope vs success correlation
        scope_success = {}
        for scope in df["project_scope"].unique():
            scope_df = df[df["project_scope"] == scope]
            success_rate = (
                (
                    len(scope_df[scope_df["success_sentiment"] == "positive"])
                    / len(scope_df)
                )
                * 100
                if len(scope_df) > 0
                else 0
            )
            scope_success[scope] = round(success_rate, 1)

        productivity_analysis["scope_success_correlation"] = scope_success

        return productivity_analysis

    def _analyze_temporal_project_productivity(
        self, df: pd.DataFrame
    ) -> Dict[str, Any]:
        """Analyze project productivity patterns over time."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        temporal_patterns = {}

        # Daily patterns
        df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
        weekday_counts = df_with_dates["weekday"].value_counts()

        temporal_patterns["weekly_project_activity"] = {
            "most_productive_day": weekday_counts.index[0],
            "activity_by_day": {
                day: int(count) for day, count in weekday_counts.items()
            },
        }

        # Monthly project intensity
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
        monthly_counts = df_with_dates["month"].value_counts()

        if not monthly_counts.empty:
            temporal_patterns["monthly_intensity"] = {
                "most_active_month": str(monthly_counts.index[0]),
                "activity_consistency": (
                    round(1 - (monthly_counts.std() / monthly_counts.mean()), 2)
                    if monthly_counts.mean() > 0
                    else 0
                ),
            }

        return temporal_patterns

    def _calculate_milestone_frequency(self, df: pd.DataFrame) -> float:
        """Calculate how frequently milestones are achieved."""
        if "timestamp" not in df.columns:
            return 0.0

        df_with_dates = df[df["timestamp"].notna() & df["has_milestone"]].copy()

        if len(df_with_dates) < 2:
            return 0.0

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        date_range = (
            df_with_dates["timestamp"].max() - df_with_dates["timestamp"].min()
        ).days

        if date_range == 0:
            return 0.0

        weeks = date_range / 7
        milestones_per_week = len(df_with_dates) / weeks

        return round(milestones_per_week, 2)

    def _analyze_milestones(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze milestone patterns and achievements."""
        milestone_analysis = {}

        milestone_entries = df[df["has_milestone"]]
        total_entries = len(df)

        milestone_analysis["milestone_overview"] = {
            "total_milestones": len(milestone_entries),
            "milestone_frequency": (
                round((len(milestone_entries) / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
        }

        # Milestones by project type
        if not milestone_entries.empty:
            milestone_by_type = milestone_entries["project_type"].value_counts()
            milestone_analysis["milestones_by_project_type"] = {
                project_type: int(count)
                for project_type, count in milestone_by_type.items()
            }

            # Milestones by phase
            milestone_by_phase = milestone_entries["project_phase"].value_counts()
            milestone_analysis["milestones_by_phase"] = {
                phase: int(count) for phase, count in milestone_by_phase.items()
            }

        # Extract specific milestone achievements
        milestone_texts = []
        for _, row in milestone_entries.iterrows():
            text = row["text"]
            for pattern in self.milestone_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    milestone_texts.append(
                        {
                            "milestone": (
                                match.strip() if isinstance(match, str) else str(match)
                            ),
                            "date": row.get("timestamp", "unknown"),
                            "project_type": row["project_type"],
                        }
                    )

        milestone_analysis["milestone_achievements"] = milestone_texts[:10]  # Top 10

        return milestone_analysis

    def _analyze_project_timeline(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze project timelines and duration patterns."""
        if "timestamp" not in df.columns:
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        timeline_analysis = {}

        # Overall project activity timeline
        df_with_dates = df_with_dates.sort_values("timestamp")

        timeline_analysis["activity_timeline"] = {
            "first_project_entry": (
                df_with_dates["timestamp"].min().isoformat()
                if not df_with_dates.empty
                else None
            ),
            "last_project_entry": (
                df_with_dates["timestamp"].max().isoformat()
                if not df_with_dates.empty
                else None
            ),
            "active_project_period_days": (
                (
                    df_with_dates["timestamp"].max() - df_with_dates["timestamp"].min()
                ).days
                if len(df_with_dates) > 1
                else 0
            ),
        }

        # Project intensity over time
        df_with_dates["date"] = df_with_dates["timestamp"].dt.date
        daily_activity = df_with_dates["date"].value_counts().sort_index()

        timeline_analysis["activity_intensity"] = {
            "most_active_day": (
                str(daily_activity.idxmax()) if not daily_activity.empty else None
            ),
            "max_daily_entries": (
                int(daily_activity.max()) if not daily_activity.empty else 0
            ),
            "average_daily_activity": (
                round(daily_activity.mean(), 1) if not daily_activity.empty else 0
            ),
        }

        # Project type evolution
        monthly_types = df_with_dates.groupby(
            df_with_dates["timestamp"].dt.to_period("M")
        )["project_type"].apply(lambda x: x.value_counts().to_dict())

        if not monthly_types.empty:
            timeline_analysis["project_type_evolution"] = {
                str(month): types for month, types in monthly_types.items()
            }

        return timeline_analysis

    def _analyze_collaboration_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze collaboration indicators in project work."""
        collaboration_analysis = {}

        # Look for collaboration keywords
        collaboration_keywords = {
            "team",
            "teammate",
            "colleague",
            "partner",
            "collaboration",
            "collaborate",
            "working with",
            "pair programming",
            "code review",
            "meeting",
            "discuss",
            "feedback",
            "review",
            "together",
            "group",
        }

        collaboration_entries = []
        for _, row in df.iterrows():
            text_lower = row["text"].lower()
            words = set(text_lower.split())
            if words.intersection(collaboration_keywords):
                collaboration_entries.append(row)

        collaboration_df = (
            pd.DataFrame(collaboration_entries)
            if collaboration_entries
            else pd.DataFrame()
        )

        collaboration_analysis["collaboration_overview"] = {
            "collaborative_entries": len(collaboration_df),
            "collaboration_percentage": (
                round((len(collaboration_df) / len(df)) * 100, 1) if len(df) > 0 else 0
            ),
        }

        if not collaboration_df.empty:
            # Collaboration by project type
            collab_by_type = collaboration_df["project_type"].value_counts()
            collaboration_analysis["collaboration_by_project_type"] = {
                project_type: int(count)
                for project_type, count in collab_by_type.items()
            }

            # Most collaborative project phases
            collab_by_phase = collaboration_df["project_phase"].value_counts()
            collaboration_analysis["most_collaborative_phases"] = [
                {"phase": phase, "count": int(count)}
                for phase, count in collab_by_phase.head(3).items()
            ]

        return collaboration_analysis

    def _analyze_learning_progression(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze learning and skill progression through projects."""
        learning_analysis = {}

        # Learning indicators
        learning_keywords = {
            "learn",
            "learned",
            "learning",
            "new",
            "first time",
            "trying",
            "experiment",
            "tutorial",
            "practice",
            "skill",
            "improve",
            "better at",
            "understanding",
            "figured out",
            "discovered",
        }

        learning_entries = []
        for _, row in df.iterrows():
            text_lower = row["text"].lower()
            words = set(text_lower.split())
            if words.intersection(learning_keywords):
                learning_entries.append(row)

        learning_analysis["learning_indicators"] = {
            "learning_entries": len(learning_entries),
            "learning_percentage": (
                round((len(learning_entries) / len(df)) * 100, 1) if len(df) > 0 else 0
            ),
        }

        # Technology learning progression
        if "timestamp" in df.columns:
            tech_progression = self._analyze_tech_learning_progression(df)
            learning_analysis.update(tech_progression)

        # Project complexity progression
        if "timestamp" in df.columns:
            complexity_progression = self._analyze_complexity_progression(df)
            learning_analysis.update(complexity_progression)

        return learning_analysis

    def _analyze_tech_learning_progression(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze progression in technology learning."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates = df_with_dates.sort_values("timestamp")

        # Track unique technologies over time
        cumulative_techs = set()
        tech_progression = []

        for _, row in df_with_dates.iterrows():
            if row["technologies"]:
                techs = [t.strip() for t in row["technologies"].split(",")]
                new_techs = set(techs) - cumulative_techs
                cumulative_techs.update(techs)

                tech_progression.append(
                    {
                        "date": row["timestamp"].date(),
                        "new_technologies": len(new_techs),
                        "total_technologies": len(cumulative_techs),
                    }
                )

        progression_analysis = {}
        if tech_progression:
            progression_analysis["technology_learning_curve"] = {
                "total_technologies_learned": len(cumulative_techs),
                "peak_learning_period": (
                    max(tech_progression, key=lambda x: x["new_technologies"])[
                        "date"
                    ].isoformat()
                    if tech_progression
                    else None
                ),
                "steady_learning": (
                    len([p for p in tech_progression if p["new_technologies"] > 0])
                    / len(tech_progression)
                    if tech_progression
                    else 0
                ),
            }

        return progression_analysis

    def _analyze_complexity_progression(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze progression in project complexity."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])
        df_with_dates = df_with_dates.sort_values("timestamp")

        # Analyze scope progression over time
        scope_progression = []
        for scope in ["small", "medium", "large"]:
            scope_entries = df_with_dates[df_with_dates["project_scope"] == scope]
            if not scope_entries.empty:
                scope_progression.append(
                    {
                        "scope": scope,
                        "first_occurrence": scope_entries["timestamp"].min(),
                        "count": len(scope_entries),
                    }
                )

        complexity_analysis = {}
        if scope_progression:
            # Check if there's progression from small to large projects
            scope_progression = sorted(
                scope_progression, key=lambda x: x["first_occurrence"]
            )

            complexity_analysis["complexity_progression"] = {
                "scope_evolution": [
                    {
                        "scope": p["scope"],
                        "first_seen": p["first_occurrence"].isoformat(),
                        "count": p["count"],
                    }
                    for p in scope_progression
                ],
                "growing_ambition": (
                    scope_progression[0]["scope"] != scope_progression[-1]["scope"]
                    if len(scope_progression) > 1
                    else False
                ),
            }

        return complexity_analysis

    def _generate_project_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate personalized project management recommendations."""
        recommendations = []

        total_entries = len(df)

        # Success rate recommendations
        positive_rate = (
            (len(df[df["success_sentiment"] == "positive"]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if positive_rate < 40:
            recommendations.append(
                "Consider breaking down projects into smaller milestones to improve success rates and maintain momentum"
            )

        # Challenge rate recommendations
        challenge_rate = (
            (len(df[df["success_sentiment"] == "challenges"]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if challenge_rate > 40:
            recommendations.append(
                "High challenge frequency detected. Consider allocating more time for planning and risk assessment"
            )

        # Completion phase recommendations
        completion_phases = ["completion", "maintenance"]
        completion_rate = (
            (len(df[df["project_phase"].isin(completion_phases)]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if completion_rate < 20:
            recommendations.append(
                "Focus on finishing existing projects before starting new ones to improve your project completion rate"
            )

        # Technology diversity recommendations
        tech_entries = df[df["technologies"] != ""]
        if len(tech_entries) > 0:
            all_techs = []
            for tech_list in tech_entries["technologies"]:
                techs = [t.strip() for t in tech_list.split(",")]
                all_techs.extend(techs)

            unique_techs = len(set(all_techs))
            if unique_techs > len(tech_entries) * 2:  # Many techs per project
                recommendations.append(
                    "Consider focusing on mastering fewer technologies rather than spreading across many tools"
                )

        # Milestone tracking recommendations
        milestone_rate = (
            (len(df[df["has_milestone"]]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if milestone_rate < 30:
            recommendations.append(
                "Increase milestone tracking to better monitor progress and maintain project momentum"
            )

        # Project scope recommendations
        large_projects = len(df[df["project_scope"] == "large"])
        if large_projects > total_entries * 0.6:  # More than 60% large projects
            recommendations.append(
                "Consider balancing large projects with smaller, quick-win projects to maintain motivation and momentum"
            )

        return recommendations[:5]  # Return top 5 recommendations
