"""Configuration constants for document analysis."""

# Productivity Score Calculation
PRODUCTIVITY_SCORING = {
    "COMPLETED_WEIGHT": 50,  # Weight for completed tasks
    "IN_PROGRESS_WEIGHT": 30,  # Weight for active work
    "BLOCKED_PENALTY": 20,  # Penalty for blocked items
    "HIGH_THRESHOLD": 70,  # Score >= 70 is "High" productivity
    "MEDIUM_THRESHOLD": 40,  # Score >= 40 is "Medium" productivity
}

# Vocabulary Analysis
VOCABULARY_THRESHOLDS = {
    "RICH_VOCABULARY_THRESHOLD": 0.3,  # Threshold for rich vocabulary classification
    "MIN_WORD_LENGTH": 2,  # Minimum word length to consider
    "COMPLEX_WORD_LENGTH": 7,  # Words longer than this are considered complex
    "HIGH_COMPLEXITY_RATIO": 0.3,  # Ratio above this indicates high complexity
    "MEDIUM_COMPLEXITY_RATIO": 0.15,  # Ratio above this indicates medium complexity
}

# Work Pattern Recognition
WORK_PATTERNS = {
    "MAX_ITEM_LENGTH": 25,  # Maximum characters for work item extraction
    "MIN_ITEM_LENGTH": 3,  # Minimum characters for valid work item
    "TOP_ITEMS_LIMIT": 10,  # Maximum number of top items to track per category
}

# Progress Indicator Patterns
PROGRESS_PATTERNS = {
    "started": r"\b(?:start(?:ed|ing)|began|initiated|launched)\b",
    "completed": r"\b(?:complet(?:ed|ing)|finish(?:ed|ing)|done|accomplished|✅)\b",
    "in_progress": r"\b(?:working on|continuing|progress|ongoing|developing|building)\b",
    "blocked": r"\b(?:blocked|stuck|problem|issue|challenge|difficult)\b",
}

# Date Validation
DATE_VALIDATION = {
    "MIN_VALID_DATE": "1900-01-01",
    "MAX_FUTURE_DAYS": 0,  # Don't allow future dates
}

# Report Generation
REPORT_CONFIG = {
    "YEAR_FILTER_WARNING_THRESHOLD": 90,  # Show warning if < 90% data is from current year
    "MAX_ADVICE_ITEMS": 6,  # Maximum advice items to show
    "MAX_INSIGHTS_PER_SECTION": 5,  # Maximum insights per section
}

# Text Analysis
TEXT_ANALYSIS = {
    "MIN_TEXT_LENGTH": 10,  # Minimum text length for analysis
    "STOPWORDS_FOR_TOPICS": {
        "that",
        "with",
        "have",
        "this",
        "will",
        "your",
        "from",
        "they",
        "know",
        "want",
        "been",
        "good",
        "much",
        "some",
        "time",
        "very",
        "when",
        "come",
        "here",
        "just",
        "like",
        "long",
        "make",
        "many",
        "over",
        "such",
        "take",
        "than",
        "them",
        "well",
        "were",
    },
}

# Emotional Theme Categories
EMOTION_CATEGORIES = {
    "positive": ["happy", "excited", "grateful", "confident", "proud", "optimistic"],
    "negative": ["sad", "anxious", "frustrated", "worried", "stressed", "disappointed"],
    "neutral": ["focused", "contemplative", "analytical", "observant"],
}

# Life Area Categories
LIFE_AREAS = {
    "work": ["project", "task", "meeting", "deadline", "work", "job"],
    "personal": ["family", "friend", "relationship", "home", "health"],
    "learning": ["learn", "study", "read", "research", "understand"],
    "creative": ["create", "design", "write", "build", "imagine"],
}
