# Digital Life Wrapped - Analyzer Modules

## Overview

The analyzer modules provide intelligent content analysis and pattern recognition capabilities for Digital Life Wrapped. Each analyzer is specialized for a specific type of content, with a smart categorizer that automatically determines which analyzers to run.

## Architecture

```
src/analyzers/
├── content_categorizer.py   # Smart content detection and categorization
├── workout_analyzer.py      # Fitness and exercise pattern analysis
├── journal_analyzer.py      # Journal entry and emotional analysis
├── task_analyzer.py          # Task and todo pattern analysis
├── project_analyzer.py      # Project tracking and progress analysis
├── daily_insights_analyzer.py # Daily activity and temporal patterns
├── text_analyzer.py          # General text and communication analysis
├── sentiment_analyzer.py     # Sentiment and emotional analysis
└── ...                       # Other existing analyzers
```

## Content Categorizer

The `ContentCategorizer` is the entry point for smart analysis. It examines text content and automatically identifies what types of insights can be extracted.

### Usage

```python
from src.analyzers.content_categorizer import ContentCategorizer

categorizer = ContentCategorizer()
content = [
    {
        'id': 'entry_1',
        'text': 'Went to the gym today, did 3 sets of squats',
        'timestamp': '2024-01-15T10:00:00'
    }
]

results = categorizer.categorize_content(content)
```

### Input Format

Each entry should contain:
- `id` (string): Unique identifier
- `text` (string): The text content to analyze
- `timestamp` (string/datetime, optional): When the entry was created
- `source_type` (string, optional): Type of source (notes, messages, etc.)
- `metadata` (dict, optional): Additional context

### Output Structure

```python
{
    'total_items': 100,
    'content_types': {
        'workout': {
            'count': 25,
            'percentage': 25.0,
            'confidence': 0.85,
            'sample_entries': [...],
            'patterns_found': ['Keywords (20 matches)', 'Patterns (15 matches)']
        },
        # ... other content types
    },
    'temporal_patterns': {...},
    'recommended_analyzers': [...],
    'insights_potential': {...}
}
```

## Specialized Analyzers

### 1. Workout Analyzer

Analyzes fitness and exercise patterns from text entries.

**Detects:**
- Exercise types (cardio, strength, flexibility, sports)
- Workout frequency and consistency
- Performance metrics (weight, distance, time, reps)
- Body focus patterns
- Achievement tracking

**Input:** List of entries containing workout-related text

**Output:**
```python
{
    'total_workouts': 52,
    'workout_frequency': {...},
    'exercise_patterns': {...},
    'performance_trends': {...},
    'body_focus': {...},
    'recommendations': [...]
}
```

### 2. Journal Analyzer

Analyzes personal journal entries for emotional patterns and personal growth.

**Detects:**
- Emotional journey and mood patterns
- Life themes (relationships, work, health, etc.)
- Personal growth indicators
- Reflection quality
- Writing patterns

**Input:** List of entries containing journal/diary content

**Output:**
```python
{
    'total_entries': 100,
    'emotional_journey': {...},
    'life_themes': {...},
    'personal_growth': {...},
    'reflection_quality': {...},
    'mood_correlations': {...}
}
```

### 3. Task Analyzer

Analyzes task and todo patterns for productivity insights.

**Detects:**
- Task categories and priorities
- Completion rates and trends
- Productivity patterns
- Recurring tasks
- Time management efficiency

**Input:** List of entries containing tasks/todos

**Output:**
```python
{
    'total_tasks': 200,
    'task_overview': {...},
    'productivity_patterns': {...},
    'completion_trends': {...},
    'recurring_patterns': {...},
    'efficiency_metrics': {...}
}
```

### 4. Project Analyzer

Tracks long-term projects and development patterns.

**Detects:**
- Project types and phases
- Technology trends
- Success patterns
- Milestone tracking
- Collaboration indicators

**Input:** List of entries containing project-related content

**Output:**
```python
{
    'total_project_entries': 75,
    'project_overview': {...},
    'project_lifecycle': {...},
    'technology_trends': {...},
    'milestone_tracking': {...},
    'success_patterns': {...}
}
```

### 5. Daily Insights Analyzer

Analyzes daily activity patterns to identify busiest/chillest days.

**Detects:**
- Busiest and chillest days
- Activity rhythms (morning/evening patterns)
- Weekly patterns
- Mood and energy correlations
- Lifestyle balance

**Input:** List of timestamped entries

**Output:**
```python
{
    'analysis_period': {...},
    'busiest_days': {
        'top_busiest_days': [
            {
                'date': '2024-03-15',
                'busyness_score': 0.92,
                'total_activities': 25,
                'dominant_mood': 'positive'
            }
        ]
    },
    'chillest_days': {...},
    'weekly_patterns': {...},
    'activity_rhythms': {...}
}
```

## Configuration

Analyzer thresholds and settings can be configured via `config/analyzer_config.yaml`:

```yaml
content_categorizer:
  confidence_thresholds:
    workout: 0.3
    journal: 0.25
    todo: 0.4
    project: 0.3
    recurring_task: 0.35

workout_analyzer:
  intensity_thresholds:
    high: 0.8
    medium: 0.5
    low: 0.2
```

## Standardized Data Format

All analyzers work with standardized data entries:

```python
from src.data_sources.standardized_data import StandardizedEntry

entry = StandardizedEntry(
    id='unique_id',
    text='Entry content',
    timestamp=datetime.now(),
    source_type='notes',
    metadata={'tags': ['work', 'project']}
)
```

## Cross-Analyzer Integration

The `CrossAnalyzerDataManager` enables data sharing between analyzers:

```python
from src.data_sources.standardized_data import CrossAnalyzerDataManager

manager = CrossAnalyzerDataManager()
standardized_data = manager.load_and_standardize(data_sources)
cross_insights = manager.generate_cross_analysis_insights()
```

## Pattern Detection

Each analyzer uses multiple pattern detection methods:

1. **Keyword Matching**: Identifies relevant vocabulary
2. **Regex Patterns**: Detects specific formats (dates, measurements, etc.)
3. **Contextual Indicators**: Analyzes surrounding context
4. **Temporal Patterns**: Identifies time-based trends

## Performance Considerations

- **Batch Processing**: Large datasets are processed in configurable batches
- **Caching**: Results can be cached for improved performance
- **Memory Management**: Configurable memory limits prevent excessive usage

## Error Handling

All analyzers implement robust error handling:
- Specific exception types for different failure modes
- Graceful degradation when optional features fail
- Detailed error messages for debugging

## Extensibility

To add a new analyzer:

1. Create a new file in `src/analyzers/`
2. Implement the analyzer class with an `analyze_*` method
3. Add content type patterns to `ContentCategorizer`
4. Update the main pipeline to include the new analyzer
5. Add configuration options to `analyzer_config.yaml`

## Example Usage

```python
from src.analyzers.content_categorizer import ContentCategorizer
from src.analyzers.workout_analyzer import WorkoutAnalyzer
from src.data_sources.standardized_data import CrossAnalyzerDataManager

# Step 1: Categorize content
categorizer = ContentCategorizer()
categorization = categorizer.categorize_content(raw_entries)

# Step 2: Standardize data
manager = CrossAnalyzerDataManager()
standardized_data = manager.load_and_standardize({'notes': raw_entries})

# Step 3: Run appropriate analyzer
if 'workout' in categorization['content_types']:
    workout_analyzer = WorkoutAnalyzer()
    workout_insights = workout_analyzer.analyze_workouts(standardized_entries)
```

## Testing

Each analyzer should have corresponding tests:

```python
def test_workout_analyzer():
    analyzer = WorkoutAnalyzer()
    test_entries = [
        {'text': 'Ran 5 miles today', 'timestamp': '2024-01-01'},
        {'text': 'Gym: bench press 3x10', 'timestamp': '2024-01-02'}
    ]

    results = analyzer.analyze_workouts(test_entries)
    assert results['total_workouts'] == 2
    assert 'exercise_patterns' in results
```

## Debugging

Enable verbose logging in configuration:

```yaml
output:
  verbose_logging: true
  include_debug_info: true
```

## Support

For issues or questions about the analyzers:
1. Check the configuration settings
2. Ensure input data format is correct
3. Review error messages in the output
4. Check the logs for detailed debugging information