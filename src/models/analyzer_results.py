"""
Type-safe result dataclasses for Digital Life Wrapped Analyzers
Provides structured output types for each analyzer
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime


# ==================== Base Result Types ====================


@dataclass
class BaseAnalyzerResult:
    """Base class for all analyzer results."""

    analyzer_name: str
    analysis_timestamp: datetime
    error: Optional[str]


@dataclass
class SampleEntry:
    """Sample entry from analysis."""

    text: str
    score: float
    timestamp: Optional[datetime] = None


@dataclass
class ContentDistribution:
    """Content distribution statistics."""

    count: int
    percentage: float
    confidence: Optional[float] = None


# ==================== Content Categorizer Results ====================


@dataclass
class ContentType:
    """Detected content type with metadata."""

    name: str
    count: int
    percentage: float
    confidence: float
    sample_entries: List[SampleEntry]
    patterns_found: List[str]


@dataclass
class TemporalPattern:
    """Temporal pattern in data."""

    total_days: int
    busiest_day: Dict[str, Any]
    average_daily_entries: float
    most_active_days: List[Dict[str, Any]]
    weekly_patterns: Optional[Dict[str, Any]] = None
    monthly_patterns: Optional[Dict[str, Any]] = None


@dataclass
class AnalyzerRecommendation:
    """Recommended analyzer for content."""

    analyzer: str
    reason: str
    priority: str  # 'high', 'medium', 'low'


@dataclass
class ContentCategorizationResult:
    """Result from content categorization."""

    analyzer_name: str
    total_items: int
    content_types: Dict[str, ContentType]
    temporal_patterns: TemporalPattern
    emotional_analysis: Dict[str, Any]
    activity_patterns: Dict[str, Any]
    recommended_analyzers: List[AnalyzerRecommendation]
    data_quality: Dict[str, Any]
    insights_potential: Dict[str, Any]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Workout Analyzer Results ====================


@dataclass
class WorkoutFrequency:
    """Workout frequency statistics."""

    workouts_per_week: Dict[str, float]
    most_active_week: Dict[str, int]
    consistency_score: float
    total_active_days: int
    longest_streak: int


@dataclass
class ExercisePattern:
    """Exercise type patterns."""

    preferred_exercises: List[Dict[str, Any]]
    exercise_diversity: Dict[str, Any]


@dataclass
class WorkoutAnalyzerResult:
    """Result from workout analysis."""

    analyzer_name: str
    total_workouts: int
    workout_frequency: WorkoutFrequency
    exercise_patterns: ExercisePattern
    performance_trends: Dict[str, Any]
    workout_quality: Dict[str, Any]
    body_focus: Dict[str, Any]
    temporal_patterns: Dict[str, Any]
    metrics_analysis: Dict[str, Any]
    consistency_insights: Dict[str, Any]
    top_achievements: List[Dict[str, Any]]
    recommendations: List[str]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Journal Analyzer Results ====================


@dataclass
class EmotionalJourney:
    """Emotional journey statistics."""

    emotion_distribution: Dict[str, ContentDistribution]
    dominant_emotion: str
    sentiment_analysis: Dict[str, Any]
    emotional_volatility: float
    monthly_patterns: Optional[Dict[str, Any]] = None
    emotional_growth: Optional[Dict[str, Any]] = None


@dataclass
class LifeTheme:
    """Life theme analysis."""

    most_discussed_themes: List[Dict[str, Any]]
    theme_diversity: Dict[str, Any]
    theme_emotional_patterns: Optional[Dict[str, Any]] = None


@dataclass
class JournalAnalyzerResult:
    """Result from journal analysis."""

    analyzer_name: str
    total_entries: int
    emotional_journey: EmotionalJourney
    life_themes: LifeTheme
    personal_growth: Dict[str, Any]
    reflection_quality: Dict[str, Any]
    temporal_patterns: Dict[str, Any]
    mood_correlations: Dict[str, Any]
    writing_patterns: Dict[str, Any]
    key_insights: List[Dict[str, Any]]
    emotional_milestones: List[Dict[str, Any]]
    growth_trajectory: Dict[str, Any]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Task Analyzer Results ====================


@dataclass
class TaskOverview:
    """Task overview statistics."""

    total_task_entries: int
    total_individual_tasks: int
    average_tasks_per_entry: float
    status_distribution: Dict[str, int]
    category_distribution: Dict[str, int]
    priority_distribution: Dict[str, int]
    completion_rate: float
    deadline_pressure: float


@dataclass
class ProductivityPattern:
    """Productivity pattern analysis."""

    sentiment_analysis: Dict[str, ContentDistribution]
    overall_productivity_sentiment: str
    weekly_patterns: Optional[Dict[str, Any]] = None
    daily_patterns: Optional[Dict[str, Any]] = None
    monthly_trends: Optional[Dict[str, Any]] = None


@dataclass
class TaskAnalyzerResult:
    """Result from task analysis."""

    analyzer_name: str
    total_tasks: int
    task_overview: TaskOverview
    productivity_patterns: ProductivityPattern
    task_categories: Dict[str, Any]
    priority_analysis: Dict[str, Any]
    completion_trends: Dict[str, Any]
    time_management: Dict[str, Any]
    productivity_insights: Dict[str, Any]
    recurring_patterns: Dict[str, Any]
    workload_analysis: Dict[str, Any]
    efficiency_metrics: Dict[str, Any]
    recommendations: List[str]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Project Analyzer Results ====================


@dataclass
class ProjectOverview:
    """Project overview statistics."""

    total_project_entries: int
    project_type_distribution: Dict[str, int]
    phase_distribution: Dict[str, int]
    success_sentiment_distribution: Dict[str, int]
    scope_distribution: Dict[str, int]
    project_health: Dict[str, Any]
    milestone_tracking: Dict[str, Any]


@dataclass
class ProjectLifecycle:
    """Project lifecycle analysis."""

    phase_distribution: Dict[str, ContentDistribution]
    dominant_phase: str
    completion_indicators: Dict[str, Any]
    common_transitions: Optional[List[Dict[str, Any]]] = None
    monthly_phase_activity: Optional[Dict[str, Any]] = None


@dataclass
class ProjectAnalyzerResult:
    """Result from project analysis."""

    analyzer_name: str
    total_project_entries: int
    project_overview: ProjectOverview
    project_categories: Dict[str, Any]
    project_lifecycle: ProjectLifecycle
    success_patterns: Dict[str, Any]
    technology_trends: Dict[str, Any]
    productivity_insights: Dict[str, Any]
    milestone_tracking: Dict[str, Any]
    project_timeline: Dict[str, Any]
    collaboration_patterns: Dict[str, Any]
    learning_progression: Dict[str, Any]
    recommendations: List[str]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Daily Insights Results ====================


@dataclass
class DayInfo:
    """Information about a specific day."""

    date: str
    score: float
    total_activities: int
    total_entries: int
    dominant_intensity: str
    dominant_mood: str
    primary_activities: List[Dict[str, Any]]
    sample_entries: List[str]


@dataclass
class BusiestDays:
    """Busiest days analysis."""

    top_busiest_days: List[DayInfo]
    busiest_day_patterns: Dict[str, Any]


@dataclass
class ChillestDays:
    """Chillest days analysis."""

    top_chillest_days: List[DayInfo]
    chill_day_patterns: Dict[str, Any]


@dataclass
class ActivityRhythm:
    """Activity rhythm patterns."""

    hourly_activity_rhythm: Dict[int, float]
    peak_activity_hours: List[Dict[str, Any]]
    daily_rhythm_profile: Dict[str, Any]
    activity_consistency: Dict[str, Any]


@dataclass
class DailyInsightsResult:
    """Result from daily insights analysis."""

    analyzer_name: str
    analysis_period: Dict[str, Any]
    daily_overview: Dict[str, Any]
    busiest_days: BusiestDays
    chillest_days: ChillestDays
    weekly_patterns: Dict[str, Any]
    activity_rhythms: ActivityRhythm
    mood_patterns: Dict[str, Any]
    energy_patterns: Dict[str, Any]
    activity_type_distribution: Dict[str, Any]
    temporal_insights: Dict[str, Any]
    lifestyle_insights: Dict[str, Any]
    seasonal_patterns: Dict[str, Any]
    recommendations: List[str]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Cross-Analysis Results ====================


@dataclass
class DataOverview:
    """Overview of all analyzed data."""

    total_entries: int
    source_types: List[str]
    analyzers_run: List[str]
    date_range: Dict[str, Optional[str]]


@dataclass
class TemporalInsight:
    """Cross-analyzer temporal insight."""

    busiest_day: Dict[str, Any]
    chillest_day: Dict[str, Any]
    average_daily_entries: float
    total_active_days: int


@dataclass
class CrossAnalysisResult:
    """Result from cross-analyzer analysis."""

    analyzer_name: str
    data_overview: DataOverview
    cross_correlations: Dict[str, Any]
    temporal_insights: TemporalInsight
    content_distribution: Dict[str, Any]
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# ==================== Result Factories ====================


class ResultFactory:
    """Factory for creating type-safe result objects."""

    @staticmethod
    def create_content_categorization_result(
        data: Dict[str, Any],
    ) -> ContentCategorizationResult:
        """Create ContentCategorizationResult from raw dictionary."""
        content_types = {}
        for name, ct_data in data.get("content_types", {}).items():
            content_types[name] = ContentType(
                name=name,
                count=ct_data.get("count", 0),
                percentage=ct_data.get("percentage", 0.0),
                confidence=ct_data.get("confidence", 0.0),
                sample_entries=[
                    SampleEntry(
                        text=s.get("text", ""),
                        score=s.get("score", 0.0),
                        timestamp=s.get("timestamp"),
                    )
                    for s in ct_data.get("sample_entries", [])
                ],
                patterns_found=ct_data.get("patterns_found", []),
            )

        temporal = data.get("temporal_patterns", {})
        temporal_pattern = TemporalPattern(
            total_days=temporal.get("daily_activity", {}).get("total_days", 0),
            busiest_day=temporal.get("daily_activity", {}).get("busiest_day", {}),
            average_daily_entries=temporal.get("daily_activity", {}).get(
                "average_daily_entries", 0.0
            ),
            most_active_days=temporal.get("daily_activity", {}).get(
                "most_active_days", []
            ),
            weekly_patterns=temporal.get("weekly_patterns"),
            monthly_patterns=temporal.get("monthly_patterns"),
        )

        recommendations = [
            AnalyzerRecommendation(
                analyzer=r.get("analyzer", ""),
                reason=r.get("reason", ""),
                priority=r.get("priority", "medium"),
            )
            for r in data.get("recommended_analyzers", [])
        ]

        return ContentCategorizationResult(
            analyzer_name="ContentCategorizer",
            total_items=data.get("total_items", 0),
            content_types=content_types,
            temporal_patterns=temporal_pattern,
            emotional_analysis=data.get("emotional_analysis", {}),
            activity_patterns=data.get("activity_patterns", {}),
            recommended_analyzers=recommendations,
            data_quality=data.get("data_quality", {}),
            insights_potential=data.get("insights_potential", {}),
            analysis_timestamp=datetime.now(),
            error=data.get("error"),
        )

    @staticmethod
    def create_workout_result(data: Dict[str, Any]) -> WorkoutAnalyzerResult:
        """Create WorkoutAnalyzerResult from raw dictionary."""
        freq_data = data.get("workout_frequency", {})
        frequency = WorkoutFrequency(
            workouts_per_week=freq_data.get("workouts_per_week", {}),
            most_active_week=freq_data.get("most_active_week", {}),
            consistency_score=freq_data.get("consistency_score", 0.0),
            total_active_days=freq_data.get("total_active_days", 0),
            longest_streak=freq_data.get("longest_streak", 0),
        )

        pattern_data = data.get("exercise_patterns", {})
        patterns = ExercisePattern(
            preferred_exercises=pattern_data.get("preferred_exercises", []),
            exercise_diversity=pattern_data.get("exercise_diversity", {}),
        )

        return WorkoutAnalyzerResult(
            analyzer_name="WorkoutAnalyzer",
            total_workouts=data.get("total_workouts", 0),
            workout_frequency=frequency,
            exercise_patterns=patterns,
            performance_trends=data.get("performance_trends", {}),
            workout_quality=data.get("workout_quality", {}),
            body_focus=data.get("body_focus", {}),
            temporal_patterns=data.get("temporal_patterns", {}),
            metrics_analysis=data.get("metrics_analysis", {}),
            consistency_insights=data.get("consistency_insights", {}),
            top_achievements=data.get("top_achievements", []),
            recommendations=data.get("recommendations", []),
            analysis_timestamp=datetime.now(),
            error=data.get("error"),
        )

    # Add more factory methods for other analyzer types as needed...
