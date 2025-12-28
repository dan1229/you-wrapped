"""
Task and Todo Pattern Analyzer for Digital Life Wrapped
Analyzes task patterns, productivity insights, and todo completion trends
"""

import re
from typing import Dict, List, Any
from collections import defaultdict, Counter
import pandas as pd
import numpy as np


class TaskAnalyzer:
    """
    Analyzes task and todo patterns from standardized text entries.
    """

    def __init__(self):
        # Task identification patterns
        self.task_patterns = {
            "checkbox": [
                r"(?:\[[ x✓]\]|\[\s*\]|☐|☑|✓|✗)\s*(.+)",  # [x], [ ], ☐, ☑, ✓
                r"^[-•*]\s*(.+?)(?:\[[ x✓]\])?",  # Bullet points with optional checkboxes
            ],
            "explicit_todo": [
                r"(?:TODO|To-?do|Task):\s*(.+)",
                r"(?:Need to|Have to|Must)\s+(.+)",
                r"(?:Remember to|Don\'?t forget to)\s+(.+)",
                r"(?:Should|Ought to)\s+(.+)",
            ],
            "action_verbs": [
                r"(?:call|email|contact|reach out to)\s+(.+)",
                r"(?:buy|purchase|get|pick up)\s+(.+)",
                r"(?:finish|complete|wrap up)\s+(.+)",
                r"(?:start|begin|initiate)\s+(.+)",
                r"(?:review|check|verify)\s+(.+)",
                r"(?:schedule|book|arrange)\s+(.+)",
                r"(?:update|modify|change)\s+(.+)",
                r"(?:prepare|organize|plan)\s+(.+)",
            ],
        }

        # Task priority indicators
        self.priority_indicators = {
            "high": {
                "urgent",
                "asap",
                "priority",
                "important",
                "critical",
                "deadline",
                "due today",
                "overdue",
                "rush",
                "emergency",
                "must",
                "required",
            },
            "medium": {
                "should",
                "need",
                "want",
                "would like",
                "prefer",
                "plan to",
                "hoping to",
                "try to",
                "aim to",
            },
            "low": {
                "maybe",
                "perhaps",
                "consider",
                "might",
                "could",
                "optional",
                "if time",
                "when possible",
                "eventually",
                "someday",
            },
        }

        # Task categories
        self.task_categories = {
            "work": {
                "meeting",
                "project",
                "report",
                "presentation",
                "email",
                "call",
                "deadline",
                "client",
                "colleague",
                "boss",
                "office",
                "work",
                "business",
                "conference",
                "proposal",
                "budget",
                "review",
            },
            "personal": {
                "doctor",
                "appointment",
                "dentist",
                "haircut",
                "personal",
                "family",
                "friend",
                "birthday",
                "anniversary",
                "vacation",
                "hobby",
                "exercise",
                "gym",
                "health",
                "self-care",
            },
            "household": {
                "clean",
                "laundry",
                "groceries",
                "shopping",
                "cook",
                "repair",
                "fix",
                "maintain",
                "organize",
                "declutter",
                "home",
                "house",
                "yard",
                "garden",
                "bills",
                "utilities",
            },
            "financial": {
                "bank",
                "payment",
                "bill",
                "budget",
                "tax",
                "insurance",
                "investment",
                "save",
                "money",
                "financial",
                "account",
                "credit",
                "loan",
                "mortgage",
            },
            "learning": {
                "read",
                "study",
                "learn",
                "course",
                "class",
                "training",
                "tutorial",
                "research",
                "practice",
                "skill",
                "book",
                "article",
                "education",
                "knowledge",
            },
            "creative": {
                "write",
                "draw",
                "paint",
                "design",
                "create",
                "art",
                "music",
                "photography",
                "craft",
                "blog",
                "creative",
                "project",
                "inspiration",
                "ideas",
            },
        }

        # Task status indicators
        self.status_indicators = {
            "completed": {
                "done",
                "finished",
                "completed",
                "accomplished",
                "checked off",
                "crossed off",
                "wrapped up",
                "closed",
                "resolved",
                "achieved",
            },
            "in_progress": {
                "working on",
                "started",
                "begun",
                "in progress",
                "ongoing",
                "continuing",
                "proceeding",
                "making progress",
                "halfway",
            },
            "blocked": {
                "blocked",
                "stuck",
                "waiting",
                "delayed",
                "postponed",
                "paused",
                "on hold",
                "stalled",
                "dependent",
                "pending",
            },
            "cancelled": {
                "cancelled",
                "canceled",
                "abandoned",
                "scrapped",
                "dropped",
                "no longer needed",
                "not doing",
                "skipped",
            },
        }

        # Time-related patterns
        self.time_patterns = {
            "deadline": [
                r"(?:due|deadline|by)\s+(.+?)(?:\s|$)",
                r"(?:before|until)\s+(.+?)(?:\s|$)",
                r"(?:needs to be done|finish by)\s+(.+?)(?:\s|$)",
            ],
            "duration": [
                r"(\d+)\s*(?:min|mins|minute|minutes)",
                r"(\d+)\s*(?:hr|hrs|hour|hours)",
                r"(\d+)\s*(?:day|days)",
                r"(\d+)\s*(?:week|weeks)",
                r"quick|fast|brief",
                r"long|lengthy|time-consuming",
            ],
            "schedule": [
                r"(?:today|tomorrow|this week|next week|this month)",
                r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
                r"(?:morning|afternoon|evening|night)",
                r"\d{1,2}:\d{2}(?:\s*(?:am|pm))?",
                r"\d{1,2}/\d{1,2}(?:/\d{2,4})?",
            ],
        }

        # Productivity indicators
        self.productivity_indicators = {
            "high_productivity": {
                "productive",
                "accomplished",
                "efficient",
                "focused",
                "completed",
                "finished",
                "achieved",
                "successful",
                "on track",
                "ahead of schedule",
            },
            "low_productivity": {
                "procrastinated",
                "distracted",
                "overwhelmed",
                "behind",
                "delayed",
                "struggling",
                "unproductive",
                "stuck",
                "blocked",
            },
            "planning": {
                "plan",
                "organize",
                "schedule",
                "prioritize",
                "list",
                "agenda",
                "outline",
                "strategy",
                "roadmap",
                "prepare",
            },
        }

    def analyze_tasks(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze task and todo patterns from standardized entries.

        Args:
            entries: List of standardized entries containing task data

        Returns:
            Comprehensive task analysis results
        """
        if not entries:
            return {"error": "No task data provided"}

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

        # Extract task information from each entry
        df = self._extract_task_info(df)

        # Filter to task entries only
        task_df = df[df["is_task"]].copy()

        if len(task_df) == 0:
            return {"error": "No task entries detected"}

        insights = {
            "total_tasks": len(task_df),
            "task_overview": self._analyze_task_overview(task_df),
            "productivity_patterns": self._analyze_productivity_patterns(task_df),
            "task_categories": self._analyze_task_categories(task_df),
            "priority_analysis": self._analyze_task_priorities(task_df),
            "completion_trends": self._analyze_completion_trends(task_df),
            "time_management": self._analyze_time_management(task_df),
            "productivity_insights": self._analyze_productivity_insights(task_df),
            "recurring_patterns": self._analyze_recurring_patterns(task_df),
            "workload_analysis": self._analyze_workload_patterns(task_df),
            "efficiency_metrics": self._calculate_efficiency_metrics(task_df),
            "recommendations": self._generate_task_recommendations(task_df),
        }

        return insights

    def _extract_task_info(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract task-specific information from text entries."""
        df["is_task"] = False
        df["task_count"] = 0
        df["extracted_tasks"] = ""
        df["task_category"] = "other"
        df["task_priority"] = "medium"
        df["task_status"] = "pending"
        df["has_deadline"] = False
        df["productivity_sentiment"] = "neutral"

        for idx, row in df.iterrows():
            text = str(row["text"])
            text_lower = text.lower()

            # Check if this is a task-related entry
            task_score = self._calculate_task_score(text_lower)
            if task_score >= 0.3:
                df.at[idx, "is_task"] = True

                # Extract individual tasks
                tasks = self._extract_individual_tasks(text)
                df.at[idx, "task_count"] = len(tasks)
                df.at[idx, "extracted_tasks"] = " | ".join(tasks)

                # Determine task category
                category = self._determine_task_category(text_lower)
                df.at[idx, "task_category"] = category

                # Determine priority
                priority = self._determine_task_priority(text_lower)
                df.at[idx, "task_priority"] = priority

                # Determine status
                status = self._determine_task_status(text_lower)
                df.at[idx, "task_status"] = status

                # Check for deadlines
                has_deadline = self._has_deadline_indicators(text_lower)
                df.at[idx, "has_deadline"] = has_deadline

                # Analyze productivity sentiment
                productivity = self._analyze_productivity_sentiment(text_lower)
                df.at[idx, "productivity_sentiment"] = productivity

        return df

    def _calculate_task_score(self, text: str) -> float:
        """Calculate likelihood that text contains task information."""
        score = 0.0
        words = set(text.split())

        # Check for task patterns
        for pattern_type, patterns in self.task_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 0.3

        # Check for priority indicators
        all_priority_words = set()
        for priority_level in self.priority_indicators.values():
            all_priority_words.update(priority_level)

        priority_matches = len(words.intersection(all_priority_words))
        score += priority_matches * 0.1

        # Check for action verbs
        action_words = {
            "do",
            "get",
            "make",
            "take",
            "go",
            "see",
            "come",
            "know",
            "call",
            "email",
            "buy",
            "finish",
            "start",
            "review",
            "schedule",
            "update",
            "prepare",
            "organize",
            "complete",
            "check",
            "contact",
        }
        action_matches = len(words.intersection(action_words))
        score += action_matches * 0.05

        # Check for time indicators
        time_words = {
            "today",
            "tomorrow",
            "deadline",
            "due",
            "urgent",
            "asap",
            "morning",
            "afternoon",
            "evening",
            "week",
            "month",
        }
        time_matches = len(words.intersection(time_words))
        score += time_matches * 0.1

        return min(score, 1.0)

    def _extract_individual_tasks(self, text: str) -> List[str]:
        """Extract individual task items from text."""
        tasks = []

        # Extract from various patterns
        for pattern_type, patterns in self.task_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    task = match.strip()
                    if len(task) > 5:  # Filter out very short matches
                        tasks.append(task)

        # Deduplicate and clean
        unique_tasks = list(set(tasks))
        return unique_tasks[:10]  # Limit to top 10 tasks

    def _determine_task_category(self, text: str) -> str:
        """Determine the primary category of tasks in the text."""
        words = set(text.split())
        category_scores = {}

        for category, keywords in self.task_categories.items():
            matches = len(words.intersection(keywords))
            if matches > 0:
                category_scores[category] = matches

        if category_scores:
            return max(category_scores, key=category_scores.get)
        else:
            return "other"

    def _determine_task_priority(self, text: str) -> str:
        """Determine the priority level of tasks in the text."""
        words = set(text.split())

        for priority, indicators in self.priority_indicators.items():
            if words.intersection(indicators):
                return priority

        return "medium"  # Default priority

    def _determine_task_status(self, text: str) -> str:
        """Determine the status of tasks in the text."""
        words = set(text.split())

        for status, indicators in self.status_indicators.items():
            if words.intersection(indicators):
                return status

        return "pending"  # Default status

    def _has_deadline_indicators(self, text: str) -> bool:
        """Check if text contains deadline indicators."""
        for pattern in self.time_patterns["deadline"]:
            if re.search(pattern, text, re.IGNORECASE):
                return True

        deadline_words = {"deadline", "due", "urgent", "asap", "today", "tomorrow"}
        words = set(text.split())
        return bool(words.intersection(deadline_words))

    def _analyze_productivity_sentiment(self, text: str) -> str:
        """Analyze the productivity sentiment of the text."""
        words = set(text.split())

        high_prod_score = len(
            words.intersection(self.productivity_indicators["high_productivity"])
        )
        low_prod_score = len(
            words.intersection(self.productivity_indicators["low_productivity"])
        )

        if high_prod_score > low_prod_score:
            return "positive"
        elif low_prod_score > high_prod_score:
            return "negative"
        else:
            return "neutral"

    def _analyze_task_overview(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall task patterns and statistics."""
        overview = {
            "total_task_entries": len(df),
            "total_individual_tasks": df["task_count"].sum(),
            "average_tasks_per_entry": round(df["task_count"].mean(), 1),
            "status_distribution": df["task_status"].value_counts().to_dict(),
            "category_distribution": df["task_category"].value_counts().to_dict(),
            "priority_distribution": df["task_priority"].value_counts().to_dict(),
        }

        # Calculate completion rate
        total_entries = len(df)
        completed_entries = len(df[df["task_status"] == "completed"])
        overview["completion_rate"] = (
            round((completed_entries / total_entries) * 100, 1)
            if total_entries > 0
            else 0
        )

        # Tasks with deadlines
        deadline_tasks = len(df[df["has_deadline"]])
        overview["deadline_pressure"] = (
            round((deadline_tasks / total_entries) * 100, 1) if total_entries > 0 else 0
        )

        return overview

    def _analyze_productivity_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze productivity patterns and trends."""
        productivity_patterns = {}

        # Productivity sentiment distribution
        sentiment_counts = df["productivity_sentiment"].value_counts()
        total_entries = len(df)

        productivity_patterns["sentiment_analysis"] = {
            sentiment: {
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for sentiment, count in sentiment_counts.items()
        }

        productivity_patterns["overall_productivity_sentiment"] = (
            sentiment_counts.index[0] if len(sentiment_counts) > 0 else "neutral"
        )

        # Task completion trends
        if "timestamp" in df.columns:
            temporal_productivity = self._analyze_temporal_productivity(df)
            productivity_patterns.update(temporal_productivity)

        return productivity_patterns

    def _analyze_temporal_productivity(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze productivity patterns over time."""
        df_with_dates = df[df["timestamp"].notna()].copy()

        if df_with_dates.empty:
            return {}

        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        temporal_patterns = {}

        # Daily productivity patterns
        df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
        weekday_productivity = df_with_dates.groupby("weekday")["task_count"].mean()

        if not weekday_productivity.empty and len(weekday_productivity) > 0:
            temporal_patterns["weekly_patterns"] = {
                "most_productive_day": weekday_productivity.idxmax(),
                "least_productive_day": weekday_productivity.idxmin(),
                "productivity_by_day": {
                    day: round(count, 1) for day, count in weekday_productivity.items()
                },
            }
        else:
            temporal_patterns["weekly_patterns"] = {
                "most_productive_day": "No data",
                "least_productive_day": "No data",
                "productivity_by_day": {},
            }

        # Hour-of-day patterns
        df_with_dates["hour"] = df_with_dates["timestamp"].dt.hour
        hourly_productivity = df_with_dates.groupby("hour")["task_count"].mean()

        if not hourly_productivity.empty:
            temporal_patterns["daily_patterns"] = {
                "peak_productivity_hour": int(hourly_productivity.idxmax()),
                "peak_productivity_period": self._get_time_period(
                    hourly_productivity.idxmax()
                ),
                "productivity_by_hour": {
                    int(hour): round(count, 1)
                    for hour, count in hourly_productivity.items()
                },
            }

        # Monthly trends
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
        monthly_productivity = df_with_dates.groupby("month")["task_count"].mean()

        if len(monthly_productivity) > 1:
            temporal_patterns["monthly_trends"] = {
                "most_productive_month": str(monthly_productivity.idxmax()),
                "average_monthly_productivity": round(monthly_productivity.mean(), 1),
            }

        return temporal_patterns

    def _get_time_period(self, hour: int) -> str:
        """Convert hour to time period name."""
        if 6 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"

    def _analyze_task_categories(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze task categories and their characteristics."""
        category_analysis = {}

        category_counts = df["task_category"].value_counts()
        total_entries = len(df)

        category_analysis["category_distribution"] = [
            {
                "category": category,
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for category, count in category_counts.items()
        ]

        category_analysis["primary_focus"] = (
            category_counts.index[0] if len(category_counts) > 0 else "other"
        )

        # Analyze completion rates by category
        if "task_status" in df.columns:
            category_completion = {}
            for category in category_counts.index:
                category_df = df[df["task_category"] == category]
                completed = len(category_df[category_df["task_status"] == "completed"])
                total = len(category_df)
                completion_rate = (completed / total) * 100 if total > 0 else 0
                category_completion[category] = round(completion_rate, 1)

            category_analysis["completion_rates_by_category"] = category_completion

        return category_analysis

    def _analyze_task_priorities(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze task priority patterns."""
        priority_analysis = {}

        priority_counts = df["task_priority"].value_counts()
        total_entries = len(df)

        priority_analysis["priority_distribution"] = {
            priority: {
                "count": int(count),
                "percentage": round((count / total_entries) * 100, 1),
            }
            for priority, count in priority_counts.items()
        }

        # High priority task analysis
        high_priority_tasks = df[df["task_priority"] == "high"]
        priority_analysis["high_priority_insights"] = {
            "count": len(high_priority_tasks),
            "percentage_of_total": round(
                (len(high_priority_tasks) / total_entries) * 100, 1
            ),
            "completion_rate": (
                round(
                    (
                        len(
                            high_priority_tasks[
                                high_priority_tasks["task_status"] == "completed"
                            ]
                        )
                        / len(high_priority_tasks)
                    )
                    * 100,
                    1,
                )
                if len(high_priority_tasks) > 0
                else 0
            ),
        }

        # Deadline pressure analysis
        deadline_tasks = df[df["has_deadline"]]
        priority_analysis["deadline_analysis"] = {
            "tasks_with_deadlines": len(deadline_tasks),
            "deadline_pressure_score": round(
                (len(deadline_tasks) / total_entries) * 100, 1
            ),
            "high_priority_with_deadlines": len(
                deadline_tasks[deadline_tasks["task_priority"] == "high"]
            ),
        }

        return priority_analysis

    def _analyze_completion_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze task completion trends over time."""
        if "timestamp" not in df.columns:
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        completion_trends = {}

        # Overall completion statistics
        total_entries = len(df_with_dates)
        completed_entries = len(
            df_with_dates[df_with_dates["task_status"] == "completed"]
        )

        completion_trends["overall_completion"] = {
            "completion_rate": (
                round((completed_entries / total_entries) * 100, 1)
                if total_entries > 0
                else 0
            ),
            "completed_tasks": completed_entries,
            "total_tasks": total_entries,
        }

        # Weekly completion trends
        df_with_dates["week"] = df_with_dates["timestamp"].dt.isocalendar().week
        weekly_completion = df_with_dates.groupby("week").apply(
            lambda x: (x["task_status"] == "completed").mean() * 100
        )

        if len(weekly_completion) > 1:
            completion_trends["weekly_trends"] = {
                "best_completion_week": int(weekly_completion.idxmax()),
                "worst_completion_week": int(weekly_completion.idxmin()),
                "completion_consistency": (
                    round(1 - (weekly_completion.std() / weekly_completion.mean()), 2)
                    if weekly_completion.mean() > 0
                    else 0
                ),
            }

        # Monthly completion trends
        df_with_dates["month"] = df_with_dates["timestamp"].dt.to_period("M")
        monthly_completion = df_with_dates.groupby("month").apply(
            lambda x: (x["task_status"] == "completed").mean() * 100
        )

        if len(monthly_completion) > 1:
            completion_trends["monthly_trends"] = {
                "best_month": str(monthly_completion.idxmax()),
                "improvement_trend": self._calculate_completion_trend(
                    monthly_completion.values
                ),
            }

        return completion_trends

    def _calculate_completion_trend(self, completion_rates: np.ndarray) -> str:
        """Calculate the trend in completion rates."""
        if len(completion_rates) < 2:
            return "insufficient_data"

        # Simple linear trend
        x = np.arange(len(completion_rates))
        slope = np.polyfit(x, completion_rates, 1)[0]

        if slope > 2:
            return "improving"
        elif slope < -2:
            return "declining"
        else:
            return "stable"

    def _analyze_time_management(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze time management patterns and efficiency."""
        time_management = {}

        # Deadline management
        total_tasks = len(df)
        deadline_tasks = len(df[df["has_deadline"]])
        urgent_tasks = len(df[df["task_priority"] == "high"])

        time_management["deadline_management"] = {
            "tasks_with_deadlines_percentage": (
                round((deadline_tasks / total_tasks) * 100, 1) if total_tasks > 0 else 0
            ),
            "urgent_tasks_percentage": (
                round((urgent_tasks / total_tasks) * 100, 1) if total_tasks > 0 else 0
            ),
            "planning_score": (
                round(1 - (urgent_tasks / total_tasks), 2) if total_tasks > 0 else 1
            ),
        }

        # Task complexity analysis (based on word count of extracted tasks)
        if "extracted_tasks" in df.columns:
            task_lengths = []
            for tasks_text in df["extracted_tasks"]:
                if tasks_text:
                    avg_length = np.mean(
                        [len(task.split()) for task in tasks_text.split(" | ")]
                    )
                    task_lengths.append(avg_length)

            if task_lengths:
                time_management["task_complexity"] = {
                    "average_task_complexity": round(np.mean(task_lengths), 1),
                    "complex_tasks_percentage": round(
                        (
                            len([tmp for tmp in task_lengths if tmp > 5])
                            / len(task_lengths)
                        )
                        * 100,
                        1,
                    ),
                }

        # Planning indicators
        planning_entries = df[df["productivity_sentiment"] == "positive"]
        time_management["planning_effectiveness"] = {
            "positive_productivity_percentage": (
                round((len(planning_entries) / total_tasks) * 100, 1)
                if total_tasks > 0
                else 0
            ),
            "overwhelm_indicators": len(df[df["productivity_sentiment"] == "negative"]),
        }

        return time_management

    def _analyze_productivity_insights(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze productivity insights and patterns."""
        productivity_insights = {}

        # Task load analysis
        task_counts = df["task_count"]
        productivity_insights["task_load"] = {
            "average_tasks_per_entry": round(task_counts.mean(), 1),
            "max_tasks_in_single_entry": int(task_counts.max()),
            "heavy_task_days": len(df[df["task_count"] >= 5]),
        }

        # Productivity sentiment analysis
        sentiment_analysis = {}
        for sentiment in ["positive", "negative", "neutral"]:
            sentiment_df = df[df["productivity_sentiment"] == sentiment]
            if len(sentiment_df) > 0:
                sentiment_analysis[sentiment] = {
                    "count": len(sentiment_df),
                    "average_task_count": round(sentiment_df["task_count"].mean(), 1),
                    "completion_rate": round(
                        (
                            len(
                                sentiment_df[sentiment_df["task_status"] == "completed"]
                            )
                            / len(sentiment_df)
                        )
                        * 100,
                        1,
                    ),
                }

        productivity_insights["sentiment_productivity_correlation"] = sentiment_analysis

        # Category productivity
        category_productivity = {}
        for category in df["task_category"].unique():
            category_df = df[df["task_category"] == category]
            category_productivity[category] = {
                "average_tasks": round(category_df["task_count"].mean(), 1),
                "completion_rate": (
                    round(
                        (
                            len(category_df[category_df["task_status"] == "completed"])
                            / len(category_df)
                        )
                        * 100,
                        1,
                    )
                    if len(category_df) > 0
                    else 0
                ),
            }

        productivity_insights["category_productivity"] = category_productivity

        return productivity_insights

    def _analyze_recurring_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze recurring task patterns."""
        if "extracted_tasks" not in df.columns:
            return {"error": "No extracted tasks data"}

        # Collect all individual tasks
        all_tasks = []
        for tasks_text in df["extracted_tasks"]:
            if tasks_text:
                tasks = tasks_text.split(" | ")
                all_tasks.extend([task.lower().strip() for task in tasks])

        if not all_tasks:
            return {"error": "No tasks found"}

        # Find recurring patterns
        task_counts = Counter(all_tasks)
        recurring_tasks = {
            task: count for task, count in task_counts.items() if count > 1
        }

        recurring_analysis = {
            "total_unique_tasks": len(task_counts),
            "recurring_tasks_count": len(recurring_tasks),
            "most_frequent_tasks": [
                {"task": task, "frequency": count}
                for task, count in task_counts.most_common(10)
            ],
        }

        # Analyze recurring patterns by category
        if recurring_tasks:
            recurring_by_category = defaultdict(list)
            for task in recurring_tasks.keys():
                category = self._categorize_single_task(task)
                recurring_by_category[category].append(task)

            recurring_analysis["recurring_by_category"] = {
                category: len(tasks)
                for category, tasks in recurring_by_category.items()
            }

        return recurring_analysis

    def _categorize_single_task(self, task: str) -> str:
        """Categorize a single task based on its content."""
        task_words = set(task.lower().split())

        for category, keywords in self.task_categories.items():
            if task_words.intersection(keywords):
                return category

        return "other"

    def _analyze_workload_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze workload distribution and patterns."""
        if "timestamp" not in df.columns:
            return {"error": "No timestamp data available"}

        df_with_dates = df[df["timestamp"].notna()].copy()
        df_with_dates["timestamp"] = pd.to_datetime(df_with_dates["timestamp"])

        workload_patterns = {}

        # Daily workload analysis
        df_with_dates["date"] = df_with_dates["timestamp"].dt.date
        daily_workload = df_with_dates.groupby("date")["task_count"].sum()

        workload_patterns["daily_workload"] = {
            "average_daily_tasks": round(daily_workload.mean(), 1),
            "busiest_day": {
                "date": str(daily_workload.idxmax()),
                "task_count": int(daily_workload.max()),
            },
            "lightest_day": {
                "date": str(daily_workload.idxmin()),
                "task_count": int(daily_workload.min()),
            },
            "workload_variance": round(daily_workload.std(), 1),
        }

        # Weekly patterns
        df_with_dates["weekday"] = df_with_dates["timestamp"].dt.day_name()
        weekly_workload = df_with_dates.groupby("weekday")["task_count"].sum()

        workload_patterns["weekly_distribution"] = {
            day: int(count) for day, count in weekly_workload.items()
        }

        # Peak workload periods
        high_workload_days = daily_workload[
            daily_workload > daily_workload.quantile(0.75)
        ]
        workload_patterns["peak_periods"] = {
            "high_workload_days": len(high_workload_days),
            "peak_workload_threshold": round(daily_workload.quantile(0.75), 1),
            "workload_sustainability": (
                round(1 - (len(high_workload_days) / len(daily_workload)), 2)
                if len(daily_workload) > 0
                else 0
            ),
        }

        return workload_patterns

    def _calculate_efficiency_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate various efficiency and productivity metrics."""
        efficiency_metrics = {}

        total_entries = len(df)
        if total_entries == 0:
            return {"error": "No task entries to analyze"}

        # Completion efficiency
        completed_tasks = len(df[df["task_status"] == "completed"])
        in_progress_tasks = len(df[df["task_status"] == "in_progress"])
        blocked_tasks = len(df[df["task_status"] == "blocked"])

        efficiency_metrics["completion_metrics"] = {
            "completion_rate": round((completed_tasks / total_entries) * 100, 1),
            "work_in_progress_rate": round(
                (in_progress_tasks / total_entries) * 100, 1
            ),
            "blocked_task_rate": round((blocked_tasks / total_entries) * 100, 1),
            "efficiency_score": round(
                ((completed_tasks + in_progress_tasks * 0.5) / total_entries) * 100, 1
            ),
        }

        # Priority management efficiency
        high_priority_tasks = df[df["task_priority"] == "high"]
        if len(high_priority_tasks) > 0:
            high_priority_completed = len(
                high_priority_tasks[high_priority_tasks["task_status"] == "completed"]
            )
            efficiency_metrics["priority_management"] = {
                "high_priority_completion_rate": round(
                    (high_priority_completed / len(high_priority_tasks)) * 100, 1
                ),
                "priority_focus_score": round(
                    len(high_priority_tasks) / total_entries, 2
                ),
            }

        # Task complexity handling
        task_counts = df["task_count"]
        efficiency_metrics["complexity_handling"] = {
            "average_task_complexity": round(task_counts.mean(), 1),
            "complex_task_handling": len(df[df["task_count"] >= 3]),
            "multitasking_frequency": round(
                (len(df[df["task_count"] > 1]) / total_entries) * 100, 1
            ),
        }

        return efficiency_metrics

    def _generate_task_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate personalized task management recommendations."""
        recommendations = []

        total_entries = len(df)
        completed_rate = (
            (len(df[df["task_status"] == "completed"]) / total_entries) * 100
            if total_entries > 0
            else 0
        )

        # Completion rate recommendations
        if completed_rate < 50:
            recommendations.append(
                "Consider breaking down large tasks into smaller, more manageable subtasks to improve completion rates"
            )
        elif completed_rate > 80:
            recommendations.append(
                "Excellent task completion rate! Consider taking on more challenging or complex projects"
            )

        # Priority management recommendations
        high_priority_percentage = (
            (len(df[df["task_priority"] == "high"]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if high_priority_percentage > 40:
            recommendations.append(
                "You have many high-priority tasks. Consider improving planning to reduce urgency"
            )

        # Deadline management recommendations
        deadline_percentage = (
            (len(df[df["has_deadline"]]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if deadline_percentage > 50:
            recommendations.append(
                "Many tasks have tight deadlines. Try to plan ahead and set personal deadlines before official ones"
            )

        # Productivity sentiment recommendations
        negative_sentiment_percentage = (
            (len(df[df["productivity_sentiment"] == "negative"]) / total_entries) * 100
            if total_entries > 0
            else 0
        )
        if negative_sentiment_percentage > 30:
            recommendations.append(
                "Consider reviewing your task load and scheduling more breaks to reduce overwhelm"
            )

        # Category balance recommendations
        category_counts = df["task_category"].value_counts()
        if len(category_counts) > 0:
            dominant_category = category_counts.index[0]
            dominant_percentage = (category_counts.iloc[0] / total_entries) * 100

            if dominant_percentage > 70:
                recommendations.append(
                    f"Most tasks are {dominant_category}-related. Consider whether you need better work-life balance"
                )

        # Workload recommendations
        avg_tasks_per_entry = df["task_count"].mean()
        if avg_tasks_per_entry > 5:
            recommendations.append(
                "You tend to have many tasks at once. Consider using time-blocking or task batching techniques"
            )

        return recommendations[:5]  # Return top 5 recommendations
