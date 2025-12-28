"""
Document Analyzer for Digital Life Wrapped
Analyzes documents (PDF, DOCX, TXT, MD) for content patterns and insights
"""

import os
import re
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from collections import Counter

import pandas as pd
import numpy as np
import docx
import PyPDF2
import markdown

# Set up logging
logger = logging.getLogger(__name__)

# Import configuration constants
try:
    from src.config.analyzer_config import (
        PRODUCTIVITY_SCORING,
        VOCABULARY_THRESHOLDS,
        PROGRESS_PATTERNS,
        DATE_VALIDATION,
    )
except ImportError:
    # Fallback to defaults if config not found
    PRODUCTIVITY_SCORING = {
        "COMPLETED_WEIGHT": 50,
        "IN_PROGRESS_WEIGHT": 30,
        "BLOCKED_PENALTY": 20,
        "HIGH_THRESHOLD": 70,
        "MEDIUM_THRESHOLD": 40,
    }
    VOCABULARY_THRESHOLDS = {
        "COMPLEX_WORD_LENGTH": 7,
        "HIGH_COMPLEXITY_RATIO": 0.3,
        "MEDIUM_COMPLEXITY_RATIO": 0.15,
    }
    PROGRESS_PATTERNS = None
    DATE_VALIDATION = {"MIN_VALID_DATE": "1900-01-01"}


class DocumentAnalyzer:
    """Analyzes documents to generate insights about writing patterns and content."""

    def __init__(self):
        self.supported_formats = {".pdf", ".docx", ".txt", ".md", ".markdown"}
        self.content_cache = {}

    def analyze_documents(self, document_paths: List[str]) -> Dict:
        """Analyze a collection of documents and generate insights."""
        if not document_paths:
            return {"error": "No document paths provided"}

        documents_data = []

        # Process each document
        for doc_path in document_paths:
            if os.path.exists(doc_path):
                try:
                    doc_data = self._process_document(doc_path)
                    if doc_data:
                        documents_data.append(doc_data)
                except Exception as e:
                    print(f"Error processing {doc_path}: {str(e)}")

        if not documents_data:
            return {"error": "No documents could be processed"}

        # Store raw documents data for other components to access
        self.documents_data = documents_data

        # Convert to DataFrame for analysis
        df = pd.DataFrame(documents_data)

        insights = {
            "total_documents": len(documents_data),
            "content_insights": self._analyze_content(df),
            "writing_patterns": self._analyze_writing_patterns(df),
            "vocabulary_analysis": self._analyze_vocabulary(df),
            "document_types": self._analyze_document_types(df),
            "temporal_insights": self._analyze_temporal_patterns(df),
            "productivity_metrics": self._analyze_productivity(df),
            "topic_analysis": self._analyze_topics(df),
            "work_progress_analysis": self._analyze_work_and_progress(df),
            "content_themes": self._analyze_content_themes(df),
            "year_filtering": self._filter_by_current_year(df),
            "top_stats": self._generate_top_stats(df),
        }

        return insights

    def _process_document(self, file_path: str) -> Optional[Dict]:
        """Process a single document and extract metadata."""
        file_path = Path(file_path)

        if not file_path.exists():
            return None

        doc_data = {
            "id": f"doc_{file_path.stem}",  # Add ID for smart analysis
            "file_path": str(file_path),
            "filename": file_path.name,
            "file_extension": file_path.suffix.lower(),
            "file_size": file_path.stat().st_size,
            "created_date": datetime.fromtimestamp(
                file_path.stat().st_ctime
            ).isoformat(),
            "modified_date": datetime.fromtimestamp(
                file_path.stat().st_mtime
            ).isoformat(),
            "text_content": "",
            "text": "",  # Add for smart analysis compatibility
            "content": "",  # Add for smart analysis compatibility
            "word_count": 0,
            "character_count": 0,
            "line_count": 0,
            "paragraph_count": 0,
        }

        # Extract text content based on file type
        text_content = self._extract_text_content(file_path)

        if text_content:
            doc_data["text_content"] = text_content
            doc_data["text"] = text_content  # For smart analysis compatibility
            doc_data["content"] = text_content  # For smart analysis compatibility
            doc_data["timestamp"] = doc_data[
                "modified_date"
            ]  # Use modified date as timestamp
            doc_data.update(self._analyze_text_metrics(text_content))

        return doc_data

    def _extract_text_content(self, file_path: Path) -> str:
        """Extract text content from various document formats."""
        extension = file_path.suffix.lower()

        try:
            if extension == ".txt":
                return self._extract_from_txt(file_path)
            elif extension in [".md", ".markdown"]:
                return self._extract_from_markdown(file_path)
            elif extension == ".docx":
                return self._extract_from_docx(file_path)
            elif extension == ".pdf":
                return self._extract_from_pdf(file_path)
            else:
                # Try as plain text
                return self._extract_from_txt(file_path)

        except Exception as e:
            print(f"Error extracting text from {file_path}: {str(e)}")
            return ""

    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from plain text files."""
        encodings = ["utf-8", "latin-1", "cp1252"]

        for encoding in encodings:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue

        return ""

    def _extract_from_markdown(self, file_path: Path) -> str:
        """Extract text from Markdown files."""
        with open(file_path, "r", encoding="utf-8") as f:
            md_content = f.read()

        # Convert markdown to plain text
        html_content = markdown.markdown(md_content)

        # Remove HTML tags
        clean_text = re.sub(r"<[^>]+>", "", html_content)

        # Clean up whitespace
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        return clean_text

    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX files."""
        try:
            doc = docx.Document(file_path)
            text_content = []

            for paragraph in doc.paragraphs:
                text_content.append(paragraph.text)

            return "\n".join(text_content)

        except Exception as e:
            print(f"Error reading DOCX file {file_path}: {str(e)}")
            return ""

    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF files."""
        text_content = []

        try:

            with open(file_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)

                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text_content.append(page.extract_text())

            return "\n".join(text_content)

        except Exception as e:
            print(f"Error reading PDF file {file_path}: {str(e)}")
            return ""

    def _analyze_text_metrics(self, text: str) -> Dict:
        """Analyze basic text metrics."""
        if not text:
            return {
                "word_count": 0,
                "character_count": 0,
                "line_count": 0,
                "paragraph_count": 0,
                "average_sentence_length": 0,
                "sentences": [],
            }

        # Basic counts
        character_count = len(text)
        line_count = len(text.split("\n"))
        paragraph_count = len([p for p in text.split("\n\n") if p.strip()])

        # Word count
        words = text.split()
        word_count = len(words)

        # Sentence analysis
        sentences = re.split(r"[.!?]+", text)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = len(sentences)

        average_sentence_length = (
            word_count / sentence_count if sentence_count > 0 else 0
        )

        return {
            "word_count": word_count,
            "character_count": character_count,
            "line_count": line_count,
            "paragraph_count": paragraph_count,
            "sentence_count": sentence_count,
            "average_sentence_length": round(average_sentence_length, 1),
            "sentences": sentences,
        }

    def _analyze_content(self, df: pd.DataFrame) -> Dict:
        """Analyze content patterns across documents."""
        content_insights = {}

        # Total content metrics
        total_words = df["word_count"].sum()
        total_chars = df["character_count"].sum()
        total_docs = len(df)

        content_insights["overview"] = {
            "total_words": int(total_words),
            "total_characters": int(total_chars),
            "average_words_per_document": (
                round(total_words / total_docs, 1) if total_docs > 0 else 0
            ),
            "average_characters_per_document": (
                round(total_chars / total_docs, 1) if total_docs > 0 else 0
            ),
        }

        # Document size distribution
        if not df.empty:
            word_counts = df["word_count"]

            content_insights["document_sizes"] = {
                "shortest_document": {
                    "filename": df.loc[word_counts.idxmin(), "filename"],
                    "word_count": int(word_counts.min()),
                },
                "longest_document": {
                    "filename": df.loc[word_counts.idxmax(), "filename"],
                    "word_count": int(word_counts.max()),
                },
                "median_length": int(word_counts.median()),
            }

            # Size categories
            short_docs = len(df[df["word_count"] < 500])
            medium_docs = len(df[(df["word_count"] >= 500) & (df["word_count"] < 2000)])
            long_docs = len(df[df["word_count"] >= 2000])

            content_insights["size_distribution"] = {
                "short_documents": {
                    "count": short_docs,
                    "percentage": round(short_docs / total_docs * 100, 1),
                },
                "medium_documents": {
                    "count": medium_docs,
                    "percentage": round(medium_docs / total_docs * 100, 1),
                },
                "long_documents": {
                    "count": long_docs,
                    "percentage": round(long_docs / total_docs * 100, 1),
                },
            }

        return content_insights

    def _analyze_writing_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze writing style and patterns."""
        patterns = {}

        # Sentence length analysis
        all_sentences = []
        for sentences in df["sentences"]:
            if isinstance(sentences, list):
                all_sentences.extend(sentences)

        if all_sentences:
            sentence_lengths = [len(sentence.split()) for sentence in all_sentences]

            patterns["sentence_patterns"] = {
                "average_sentence_length": round(np.mean(sentence_lengths), 1),
                "median_sentence_length": round(np.median(sentence_lengths), 1),
                "sentence_variety": round(np.std(sentence_lengths), 1),
                "longest_sentence_words": max(sentence_lengths),
                "total_sentences": len(all_sentences),
            }

            # Writing style categorization
            avg_length = np.mean(sentence_lengths)
            if avg_length < 10:
                style = "Concise"
            elif avg_length < 20:
                style = "Balanced"
            else:
                style = "Elaborate"

            patterns["writing_style"] = {
                "style_category": style,
                "description": self._get_style_description(style),
            }

        # Punctuation patterns
        all_text = " ".join(df["text_content"].astype(str))
        if all_text:
            punctuation_counts = {
                "exclamations": all_text.count("!"),
                "questions": all_text.count("?"),
                "commas": all_text.count(","),
                "semicolons": all_text.count(";"),
                "colons": all_text.count(":"),
                "dashes": all_text.count("--") + all_text.count("—"),
                "parentheses": all_text.count("("),
            }

            patterns["punctuation_style"] = punctuation_counts

        return patterns

    def _analyze_vocabulary(self, df: pd.DataFrame) -> Dict:
        """Analyze vocabulary usage across documents."""
        vocabulary = {}

        # Combine all text
        all_text = " ".join(df["text_content"].astype(str))

        if all_text:
            # Clean and tokenize
            clean_text = re.sub(r"[^\w\s]", " ", all_text.lower())
            words = [word for word in clean_text.split() if len(word) > 2]

            if words:
                unique_words = set(words)
                word_counts = Counter(words)

                vocabulary["vocabulary_metrics"] = {
                    "total_words": len(words),
                    "unique_words": len(unique_words),
                    "vocabulary_richness": round(len(unique_words) / len(words), 3),
                    "most_common_words": [
                        {"word": word, "count": count}
                        for word, count in word_counts.most_common(20)
                    ],
                }

                # Advanced vocabulary analysis
                vocabulary["vocabulary_analysis"] = self._analyze_advanced_vocabulary(
                    words
                )

        return vocabulary

    def _analyze_advanced_vocabulary(self, words: List[str]) -> Dict:
        """Perform advanced vocabulary analysis."""
        analysis = {}

        # Word length distribution
        word_lengths = [len(word) for word in words]

        analysis["word_length_stats"] = {
            "average_word_length": round(np.mean(word_lengths), 1),
            "median_word_length": round(np.median(word_lengths), 1),
            "longest_word_length": max(word_lengths),
            "short_words_percentage": round(
                len([w for w in word_lengths if w <= 4]) / len(word_lengths) * 100, 1
            ),
            "long_words_percentage": round(
                len([w for w in word_lengths if w >= 10]) / len(word_lengths) * 100, 1
            ),
        }

        # Complexity indicators
        complex_words = [word for word in words if len(word) > 7]
        analysis["complexity_metrics"] = {
            "complex_word_ratio": round(len(complex_words) / len(words), 3),
            "vocabulary_sophistication": (
                "High"
                if len(complex_words) / len(words) > 0.3
                else "Medium" if len(complex_words) / len(words) > 0.15 else "Basic"
            ),
        }

        return analysis

    def _analyze_document_types(self, df: pd.DataFrame) -> Dict:
        """Analyze distribution of document types."""
        types = {}

        # File extension distribution
        extension_counts = df["file_extension"].value_counts()
        total_docs = len(df)

        types["format_distribution"] = {}
        for ext in extension_counts.index:
            count = extension_counts[ext]
            types["format_distribution"][ext] = {
                "count": int(count),
                "percentage": round(count / total_docs * 100, 1),
            }

        # File size analysis by type
        types["size_by_format"] = {}
        for ext in df["file_extension"].unique():
            ext_docs = df[df["file_extension"] == ext]
            if not ext_docs.empty:
                types["size_by_format"][ext] = {
                    "average_words": round(ext_docs["word_count"].mean(), 1),
                    "average_file_size_bytes": round(ext_docs["file_size"].mean(), 1),
                }

        return types

    def _analyze_temporal_patterns(self, df: pd.DataFrame) -> Dict:
        """Analyze document creation and modification patterns."""
        temporal = {}

        # Convert dates
        df["created_date"] = pd.to_datetime(df["created_date"])
        df["modified_date"] = pd.to_datetime(df["modified_date"])

        # Creation patterns
        if not df["created_date"].isna().all():
            creation_months = df["created_date"].dt.month.value_counts()
            peak_creation_month = creation_months.index[0]

            temporal["creation_patterns"] = {
                "peak_creation_month": datetime(
                    datetime.now().year, peak_creation_month, 1
                ).strftime("%B"),
                "documents_in_peak_month": int(creation_months.iloc[0]),
            }

            # Quarterly analysis
            df["quarter"] = df["created_date"].dt.quarter
            quarterly_counts = df["quarter"].value_counts().sort_index()

            temporal["quarterly_breakdown"] = {}
            for quarter in quarterly_counts.index:
                temporal["quarterly_breakdown"][f"Q{quarter}"] = {
                    "documents_created": int(quarterly_counts[quarter]),
                    "percentage": round(quarterly_counts[quarter] / len(df) * 100, 1),
                }

        # Modification vs creation analysis
        df["days_between_create_modify"] = (
            df["modified_date"] - df["created_date"]
        ).dt.days

        if not df["days_between_create_modify"].isna().all():
            heavily_edited = len(
                df[df["days_between_create_modify"] > 7]
            )  # Modified more than a week later

            temporal["editing_patterns"] = {
                "heavily_edited_documents": heavily_edited,
                "percentage_heavily_edited": round(heavily_edited / len(df) * 100, 1),
                "average_days_between_create_modify": round(
                    df["days_between_create_modify"].mean(), 1
                ),
            }

        return temporal

    def _analyze_productivity(self, df: pd.DataFrame) -> Dict:
        """Analyze writing productivity metrics."""
        productivity = {}

        # Words per document over time
        if not df["created_date"].isna().all():
            df["month"] = df["created_date"].dt.to_period("M")
            monthly_stats = (
                df.groupby("month")
                .agg({"word_count": ["sum", "count", "mean"]})
                .round(1)
            )

            monthly_stats.columns = [
                "total_words",
                "documents_created",
                "avg_words_per_doc",
            ]

            # Find most productive month
            if not monthly_stats.empty:
                most_productive_month = monthly_stats["total_words"].idxmax()

                productivity["most_productive_month"] = {
                    "month": str(most_productive_month),
                    "total_words": int(
                        monthly_stats.loc[most_productive_month, "total_words"]
                    ),
                    "documents_created": int(
                        monthly_stats.loc[most_productive_month, "documents_created"]
                    ),
                }

        # Writing consistency
        if len(df) > 1:
            word_count_std = df["word_count"].std()
            word_count_mean = df["word_count"].mean()

            consistency_ratio = (
                word_count_std / word_count_mean if word_count_mean > 0 else 0
            )

            productivity["writing_consistency"] = {
                "consistency_score": round(
                    1 - min(consistency_ratio, 1), 2
                ),  # 1 = perfectly consistent
                "consistency_description": (
                    "High"
                    if consistency_ratio < 0.5
                    else "Medium" if consistency_ratio < 1 else "Variable"
                ),
            }

        return productivity

    def _analyze_topics(self, df: pd.DataFrame) -> Dict:
        """Basic topic analysis based on word frequency."""
        topics = {}

        # Combine all text
        all_text = " ".join(df["text_content"].astype(str))

        if all_text:
            # Simple keyword extraction
            words = re.findall(r"\b[a-zA-Z]{4,}\b", all_text.lower())

            # Remove common words
            stopwords = {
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
            }

            meaningful_words = [word for word in words if word not in stopwords]

            if meaningful_words:
                word_freq = Counter(meaningful_words)

                # Identify potential topics (most frequent meaningful words)
                topics["potential_topics"] = [
                    {"topic": word, "frequency": count}
                    for word, count in word_freq.most_common(15)
                ]

                # Categorize by frequency
                high_freq_words = [
                    word for word, count in word_freq.items() if count >= 5
                ]
                topics["dominant_themes"] = high_freq_words[:10]

        return topics

    def _generate_top_stats(self, df: pd.DataFrame) -> List[Dict]:
        """Generate engaging top-level statistics."""
        stats = []

        total_docs = len(df)
        total_words = df["word_count"].sum()

        stats.append(
            {
                "title": "Your Digital Library",
                "value": f"{total_docs:,} documents",
                "description": "created and worked on this year",
            }
        )

        stats.append(
            {
                "title": "Words Written",
                "value": f"{total_words:,} words",
                "description": "your total written output",
            }
        )

        if total_docs > 0:
            avg_words = total_words / total_docs
            stats.append(
                {
                    "title": "Average Document Length",
                    "value": f"{avg_words:.0f} words",
                    "description": "per document",
                }
            )

        # File format diversity
        unique_formats = df["file_extension"].nunique()
        if unique_formats > 1:
            stats.append(
                {
                    "title": "Format Versatility",
                    "value": f"{unique_formats} formats",
                    "description": "showing your adaptability",
                }
            )

        return stats

    def _get_style_description(self, style: str) -> str:
        """Get description for writing style."""
        descriptions = {
            "Concise": "You prefer short, punchy sentences that get straight to the point.",
            "Balanced": "You write with a good mix of short and longer sentences for readability.",
            "Elaborate": "You favor detailed, complex sentences with rich descriptions.",
        }
        return descriptions.get(style, "Your writing style is unique.")

    def generate_shareable_insights(self, insights: Dict) -> List[str]:
        """Generate shareable social media insights."""
        shareable = []

        # Total documents and words
        total_docs = insights.get("total_documents", 0)
        content = insights.get("content_insights", {})
        overview = content.get("overview", {})
        total_words = overview.get("total_words", 0)

        if total_docs > 0:
            shareable.append(f"📚 Created {total_docs:,} documents this year!")

        if total_words > 0:
            shareable.append(f"✍️ Wrote {total_words:,} words this year!")

        # Writing style
        patterns = insights.get("writing_patterns", {})
        if "writing_style" in patterns:
            style = patterns["writing_style"].get("style_category", "")
            if style:
                shareable.append(f"🎨 My writing style: {style}")

        # Most productive month
        productivity = insights.get("productivity_metrics", {})
        if "most_productive_month" in productivity:
            month_data = productivity["most_productive_month"]
            month = month_data.get("month", "")
            words = month_data.get("total_words", 0)
            if month and words:
                shareable.append(
                    f"🚀 Peak writing month: {month} with {words:,} words!"
                )

        # Vocabulary richness
        vocab = insights.get("vocabulary_analysis", {})
        vocab_metrics = vocab.get("vocabulary_metrics", {})
        unique_words = vocab_metrics.get("unique_words", 0)
        if unique_words > 0:
            shareable.append(f"🧠 Used {unique_words:,} unique words in my writing!")

        return shareable

    def _analyze_work_and_progress(self, df: pd.DataFrame) -> Dict:
        """
        Analyze what the user worked on and track progress over time.

        Pattern Examples:
        -----------------
        Projects:
            - "working on dashboard improvements" -> "dashboard improvements"
            - "building a new website" -> "new website"
            - "developing the mobile app" -> "mobile app"

        Tasks:
            - "completed the report" -> "report"
            - "finished writing documentation" -> "writing documentation"
            - "todo: fix login bug" -> "fix login bug"

        Learning:
            - "learning Python programming" -> "Python programming"
            - "studying about machine learning" -> "machine learning"
            - "researching blockchain technology" -> "blockchain technology"

        Goals:
            - "goals for the quarter" -> "for the quarter"
            - "planning to improve performance" -> "improve performance"
            - "want to focus on testing" -> "focus on testing"

        Returns:
            Dict containing work categories, progress indicators, timeline data,
            productivity score, and top work areas.
        """
        # Initialize with default structure
        work_analysis = {
            "work_categories": {},
            "progress_indicators": {
                "started": 0,
                "completed": 0,
                "in_progress": 0,
                "blocked": 0,
            },
            "timeline_progress": {},
            "productivity_score": {"score": 0, "interpretation": "No data available"},
            "top_work_areas": [],
        }

        # Validate input DataFrame
        if df is None or df.empty or "text_content" not in df.columns:
            return work_analysis

        # Combine all text for pattern analysis
        all_text = " ".join(df["text_content"].astype(str))

        if not all_text or all_text.isspace():
            return work_analysis

        # Project and work patterns with detailed documentation
        work_patterns = {
            "projects": [
                # Matches: "project website", "working on dashboard"
                r"(?:project|working on)\s+([a-zA-Z][a-zA-Z\s]{3,20})(?:\s+[.!,]|$)",
                # Matches: "building a website", "building the dashboard"
                r"building\s+(?:a\s+|the\s+)?([a-zA-Z][a-zA-Z\s]{3,20})(?:\s+[.!,]|$)",
                # Matches: "developing a system", "developing the app"
                r"developing\s+(?:a\s+|the\s+)?([a-zA-Z][a-zA-Z\s]{3,20})(?:\s+[.!,]|$)",
            ],
            "tasks": [
                # Matches: "completed the report", "finished writing"
                r"(?:completed|finished)\s+(?:the\s+)?([a-zA-Z][a-zA-Z\s]{3,25})(?:\s+[.!,]|$)",
                # Matches: "todo: fix bug", "todo:review code"
                r"todo:\s*([a-zA-Z][a-zA-Z\s]{3,25})(?:\s+[.!,]|$)",
                # Matches: "task: update docs", "task:write tests"
                r"task:\s*([a-zA-Z][a-zA-Z\s]{3,25})(?:\s+[.!,]|$)",
            ],
            "learning": [
                # Matches: "learning Python", "studying about databases"
                r"(?:learning|studying)\s+(?:about\s+)?([a-zA-Z][a-zA-Z\s]{3,20})(?:\s+[.!,]|$)",
                # Matches: "reading Python book", "reading about algorithms"
                r"reading\s+(?:about\s+)?([a-zA-Z][a-zA-Z\s]{3,20})(?:\s+book|paper|article|$)",
                # Matches: "researching machine learning"
                r"researching\s+([a-zA-Z][a-zA-Z\s]{3,20})(?:\s+[.!,]|$)",
            ],
            "goals": [
                # Matches: "goal: learn Python", "goals for the quarter"
                r"goals?\s*(?::|for)?\s*([a-zA-Z][a-zA-Z\s]{3,25})",
                # Matches: "planning to travel", "want to focus"
                r"(?:planning to|want to)\s+([a-zA-Z][a-zA-Z\s]{3,20})",
                # Matches: "focus on testing", "plan to build"
                r"(?:focus on|plan to)\s+([a-zA-Z][a-zA-Z\s]{3,20})",
            ],
        }

        work_items = {}
        for category, patterns in work_patterns.items():
            items = []
            for pattern in patterns:
                matches = re.findall(pattern, all_text.lower(), re.IGNORECASE)
                if matches:
                    logger.debug(
                        f"Pattern '{pattern[:50]}...' found {len(matches)} matches in {category}"
                    )
                items.extend([match.strip() for match in matches if match.strip()])

            if items:
                # Filter out nonsensical items and count frequency
                valid_items = [item for item in items if self._is_valid_work_item(item)]
                logger.debug(
                    f"{category}: {len(items)} raw items -> {len(valid_items)} valid items"
                )
                if valid_items:
                    item_counts = Counter(valid_items)
                    work_items[category] = [
                        {"item": item, "mentions": count}
                        for item, count in item_counts.most_common(10)
                    ]
                    logger.info(
                        f"Top {category} item: '{work_items[category][0]['item']}' ({work_items[category][0]['mentions']} mentions)"
                    )

        # Progress indicators - improved patterns
        progress_indicators = {
            "started": len(
                re.findall(
                    r"\b(?:start(?:ed|ing)|began|initiated|launched)\b",
                    all_text.lower(),
                )
            ),
            "completed": len(
                re.findall(
                    r"\b(?:complet(?:ed|ing)|finish(?:ed|ing)|done|accomplished|✅)\b",
                    all_text.lower(),
                )
            ),
            "in_progress": len(
                re.findall(
                    r"\b(?:working on|continuing|progress|ongoing|developing|building)\b",
                    all_text.lower(),
                )
            ),
            "blocked": len(
                re.findall(
                    r"\b(?:blocked|stuck|problem|issue|challenge|difficult)\b",
                    all_text.lower(),
                )
            ),
        }

        # Timeline analysis if dates available
        timeline_progress = {}
        if not df["created_date"].isna().all():
            df_with_dates = df.copy()
            df_with_dates["created_date"] = pd.to_datetime(
                df_with_dates["created_date"], errors="coerce"
            )

            # Filter out invalid dates and future dates
            current_date = pd.Timestamp.now()
            min_valid_date = pd.Timestamp("1900-01-01")

            df_with_dates = df_with_dates[
                (df_with_dates["created_date"].notna())
                & (df_with_dates["created_date"] >= min_valid_date)
                & (df_with_dates["created_date"] <= current_date)
            ]

            if df_with_dates.empty:
                return work_analysis

            df_with_dates["month"] = df_with_dates["created_date"].dt.strftime("%Y-%m")

            monthly_progress = {}
            for month in df_with_dates["month"].unique():
                if pd.notna(month):
                    month_text = " ".join(
                        df_with_dates[df_with_dates["month"] == month][
                            "text_content"
                        ].astype(str)
                    )
                    monthly_progress[month] = {
                        "started": len(
                            re.findall(r"start(ed|ing)", month_text.lower())
                        ),
                        "completed": len(
                            re.findall(r"complet(ed|ing)", month_text.lower())
                        ),
                        "document_count": len(
                            df_with_dates[df_with_dates["month"] == month]
                        ),
                    }

            timeline_progress = dict(sorted(monthly_progress.items()))

        work_analysis = {
            "work_categories": work_items,
            "progress_indicators": progress_indicators,
            "timeline_progress": timeline_progress,
            "productivity_score": self._calculate_productivity_score(
                progress_indicators
            ),
            "top_work_areas": self._identify_top_work_areas(work_items),
        }

        return work_analysis

    def _calculate_productivity_score(self, progress_indicators: Dict) -> Dict:
        """
        Calculate a productivity score based on progress indicators.

        Formula:
        --------
        score = (completed_ratio * 50 + progress_ratio * 30 - blocked_ratio * 20) * 2

        Examples:
        ---------
        - 80% completed, 10% in progress, 10% blocked = ~74 (High productivity)
        - 40% completed, 40% in progress, 20% blocked = ~52 (Medium productivity)
        - 10% completed, 20% in progress, 70% blocked = ~0 (Low productivity)

        Thresholds:
        -----------
        - High: >= 70
        - Medium: >= 40
        - Low: < 40

        Args:
            progress_indicators: Dict with keys 'started', 'completed', 'in_progress', 'blocked'

        Returns:
            Dict with score (0-100), interpretation, and rate breakdowns
        """
        # Get constants from config
        COMPLETED_WEIGHT = PRODUCTIVITY_SCORING["COMPLETED_WEIGHT"]
        IN_PROGRESS_WEIGHT = PRODUCTIVITY_SCORING["IN_PROGRESS_WEIGHT"]
        BLOCKED_PENALTY = PRODUCTIVITY_SCORING["BLOCKED_PENALTY"]
        HIGH_THRESHOLD = PRODUCTIVITY_SCORING["HIGH_THRESHOLD"]
        MEDIUM_THRESHOLD = PRODUCTIVITY_SCORING["MEDIUM_THRESHOLD"]

        total_activities = sum(progress_indicators.values())
        if total_activities == 0:
            return {
                "score": 0,
                "interpretation": "No productivity data available",
                "completion_rate": 0,
                "active_work_rate": 0,
                "blocked_rate": 0,
            }

        completed_ratio = progress_indicators["completed"] / total_activities
        progress_ratio = progress_indicators["in_progress"] / total_activities
        blocked_ratio = progress_indicators["blocked"] / total_activities

        # Score calculation (0-100)
        # Base score from completion and progress
        base_score = (
            completed_ratio * COMPLETED_WEIGHT + progress_ratio * IN_PROGRESS_WEIGHT
        )

        # Apply penalty for blocked items
        penalty = blocked_ratio * BLOCKED_PENALTY

        # Final score
        score = (base_score - penalty) * 2  # Scale to 0-100
        score = max(0, min(100, score))

        interpretation = "Low"
        if score >= HIGH_THRESHOLD:
            interpretation = "High"
        elif score >= MEDIUM_THRESHOLD:
            interpretation = "Medium"

        logger.debug(
            f"Productivity score calculation: base={base_score:.1f}, penalty={penalty:.1f}, final={score:.1f}, interpretation={interpretation}"
        )

        return {
            "score": round(score, 1),
            "interpretation": interpretation,
            "completion_rate": round(completed_ratio * 100, 1),
            "active_work_rate": round(progress_ratio * 100, 1),
            "blocked_rate": round(blocked_ratio * 100, 1),
        }

    def _identify_top_work_areas(self, work_items: Dict) -> List[Dict]:
        """Identify the top work areas based on activity."""
        top_areas = []

        for category, items in work_items.items():
            if items:
                total_mentions = sum(item["mentions"] for item in items)
                top_item = items[0]["item"] if items else "Unknown"

                top_areas.append(
                    {
                        "category": category.title(),
                        "total_activity": total_mentions,
                        "top_item": top_item,
                        "item_count": len(items),
                    }
                )

        return sorted(top_areas, key=lambda x: x["total_activity"], reverse=True)

    def _analyze_content_themes(self, df: pd.DataFrame) -> Dict:
        """Analyze emotional and thematic content beyond just topics."""
        # Initialize with default structure
        themes = {
            "emotional_themes": {},
            "life_areas": {},
            "dominant_emotion": "neutral",
            "primary_life_area": "general",
        }

        # Validate input DataFrame
        if df is None or df.empty or "text_content" not in df.columns:
            return themes

        all_text = " ".join(df["text_content"].astype(str)).lower()

        if not all_text or all_text.isspace():
            return themes

        # Emotional themes
        emotion_patterns = {
            "positive": [
                "excited",
                "happy",
                "great",
                "awesome",
                "love",
                "amazing",
                "successful",
                "accomplished",
                "proud",
                "grateful",
                "optimistic",
            ],
            "negative": [
                "frustrated",
                "angry",
                "sad",
                "disappointed",
                "worried",
                "stressed",
                "difficult",
                "challenging",
                "problem",
                "issue",
                "struggle",
            ],
            "reflective": [
                "thinking",
                "reflection",
                "consider",
                "pondering",
                "wondering",
                "introspection",
                "meditation",
                "contemplating",
                "analyzing",
            ],
            "motivated": [
                "motivated",
                "driven",
                "focused",
                "determined",
                "ambitious",
                "goal",
                "plan",
                "strategy",
                "improve",
                "better",
                "growth",
            ],
        }

        emotional_themes = {}
        for theme, words in emotion_patterns.items():
            count = sum(all_text.count(word) for word in words)
            if count > 0:
                emotional_themes[theme] = {
                    "count": count,
                    "percentage": round((count / len(all_text.split())) * 100, 2),
                }

        # Life areas
        life_area_patterns = {
            "career": ["work", "job", "career", "professional", "business", "office"],
            "personal": ["family", "friends", "relationship", "personal", "life"],
            "health": ["health", "fitness", "exercise", "doctor", "medical"],
            "learning": ["learn", "study", "course", "education", "skill", "knowledge"],
            "creativity": ["creative", "art", "music", "writing", "design", "create"],
            "travel": ["travel", "trip", "vacation", "journey", "explore", "visit"],
        }

        life_areas = {}
        for area, words in life_area_patterns.items():
            count = sum(all_text.count(word) for word in words)
            if count > 0:
                life_areas[area] = {
                    "count": count,
                    "percentage": round((count / len(all_text.split())) * 100, 2),
                }

        themes = {
            "emotional_themes": emotional_themes,
            "life_areas": life_areas,
            "dominant_emotion": (
                max(emotional_themes, key=lambda k: emotional_themes[k]["count"])
                if emotional_themes
                else "neutral"
            ),
            "primary_life_area": (
                max(life_areas, key=lambda k: life_areas[k]["count"])
                if life_areas
                else "general"
            ),
        }

        return themes

    def _filter_by_current_year(self, df: pd.DataFrame) -> Dict:
        """Filter content by current year to ensure accuracy."""
        current_year = datetime.now().year
        filtering_info = {"target_year": current_year}

        if "created_date" in df.columns:
            df_with_dates = df.copy()
            df_with_dates["created_date"] = pd.to_datetime(
                df_with_dates["created_date"], errors="coerce"
            )
            df_with_dates = df_with_dates[df_with_dates["created_date"].notna()]

            if not df_with_dates.empty:
                df_with_dates["year"] = df_with_dates["created_date"].dt.year
                current_year_data = df_with_dates[df_with_dates["year"] == current_year]

                filtering_info.update(
                    {
                        "total_documents": len(df),
                        "documents_with_dates": len(df_with_dates),
                        "current_year_documents": len(current_year_data),
                        "years_represented": sorted(
                            df_with_dates["year"].unique().tolist()
                        ),
                        "current_year_percentage": (
                            round(len(current_year_data) / len(df_with_dates) * 100, 1)
                            if len(df_with_dates) > 0
                            else 0
                        ),
                        "date_range": {
                            "earliest": str(df_with_dates["created_date"].min().date()),
                            "latest": str(df_with_dates["created_date"].max().date()),
                        },
                    }
                )

        return filtering_info

    def _is_valid_work_item(self, item: str) -> bool:
        """Validate if an extracted work item makes sense."""
        if not item or len(item) < 3:
            return False

        item_lower = item.lower().strip()

        # Filter out common false positives
        invalid_patterns = [
            r"^(the|and|or|but|with|for|of|in|on|at|to|from)$",
            r"^(a|an|this|that|these|those)$",
            r"^(is|are|was|were|be|been|being)$",
            r"^(http|https|www|com|org|net)",
            r"^(description|link|url|file|path)",
            r"^(.*\.(com|org|net|html|pdf|txt|md))",
            r"^\d+$",  # Just numbers
            r"^[^a-zA-Z]*$",  # No letters at all
            r"^.{1,2}$",  # Too short
        ]

        for pattern in invalid_patterns:
            if re.match(pattern, item_lower):
                return False

        # Must contain at least one letter
        if not re.search(r"[a-zA-Z]", item):
            return False

        # Filter out items that are mostly punctuation/symbols
        letter_count = len(re.findall(r"[a-zA-Z]", item))
        if letter_count < len(item) * 0.5:  # Less than 50% letters
            return False

        # Filter out very generic terms
        generic_terms = {
            "history",
            "description",
            "links",
            "https",
            "www",
            "next level",
            "something",
            "anything",
            "everything",
            "nothing",
            "stuff",
            "things",
            "work",
            "project",
            "task",
            "todo",
            "item",
            "list",
            "to the next level",
            "description links",
            "the next level",
        }

        # Also check for URLs and common web patterns
        if any(
            pattern in item_lower
            for pattern in ["http", "www", "://", ".com", ".org", ".net"]
        ):
            return False

        if item_lower in generic_terms:
            return False

        # Must have at least one meaningful word (not just articles/prepositions)
        words = item_lower.split()
        meaningful_words = [
            w
            for w in words
            if w
            not in {
                "a",
                "an",
                "the",
                "and",
                "or",
                "but",
                "of",
                "in",
                "on",
                "at",
                "to",
                "for",
                "with",
            }
        ]

        if len(meaningful_words) < 1:
            return False

        return True
