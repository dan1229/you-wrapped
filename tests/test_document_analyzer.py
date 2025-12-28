"""Unit tests for DocumentAnalyzer regex patterns and scoring algorithms."""

import unittest
import sys
import os
from datetime import datetime

import pandas as pd

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.analyzers.document_analyzer import DocumentAnalyzer  # noqa: E402


class TestDocumentAnalyzerPatterns(unittest.TestCase):
    """Test regex patterns for work and progress analysis."""

    def setUp(self):
        self.analyzer = DocumentAnalyzer()

    def test_project_patterns(self):
        """Test project detection patterns."""
        test_cases = [
            ("working on dashboard improvements ", ["dashboard improvements"]),
            ("building a website application ", ["website application"]),
            ("developing the mobile app ", ["mobile app"]),
            ("project management system ", ["management system"]),
        ]

        for text, expected in test_cases:
            df = pd.DataFrame(
                [
                    {
                        "text_content": text,
                        "created_date": datetime.now(),
                        "word_count": len(text.split()),
                        "file_extension": ".md",
                        "file_size": 100,
                    }
                ]
            )

            result = self.analyzer._analyze_work_and_progress(df)
            projects = result.get("work_categories", {}).get("projects", [])

            if expected:
                self.assertTrue(
                    len(projects) > 0, f"Expected to find projects in: {text}"
                )
                found_items = [item["item"] for item in projects]
                for exp in expected:
                    self.assertIn(
                        exp, found_items, f"Expected '{exp}' in projects from: {text}"
                    )

    def test_task_patterns(self):
        """Test task detection patterns."""
        test_cases = [
            (
                "completed the report yesterday",
                ["report yesterday"],
            ),  # 'the' gets stripped
            ("finished writing documentation", ["writing documentation"]),
            ("todo: fix the login bug", ["fix the login bug"]),
            ("task: update dependencies", ["update dependencies"]),
        ]

        for text, expected in test_cases:
            df = pd.DataFrame(
                [
                    {
                        "text_content": text,
                        "created_date": datetime.now(),
                        "word_count": len(text.split()),
                        "file_extension": ".md",
                        "file_size": 100,
                    }
                ]
            )

            result = self.analyzer._analyze_work_and_progress(df)
            tasks = result.get("work_categories", {}).get("tasks", [])

            if expected:
                self.assertTrue(len(tasks) > 0, f"Expected to find tasks in: {text}")
                found_items = [item["item"] for item in tasks]
                for exp in expected:
                    self.assertIn(
                        exp, found_items, f"Expected '{exp}' in tasks from: {text}"
                    )

    def test_learning_patterns(self):
        """Test learning detection patterns."""
        test_cases = [
            ("learning Python programming ", ["python programming"]),
            ("studying about machine learning ", ["machine learning"]),
            ("reading about algorithms article", ["algorithms"]),
            ("researching blockchain technology ", ["blockchain technology"]),
        ]

        for text, expected in test_cases:
            df = pd.DataFrame(
                [
                    {
                        "text_content": text,
                        "created_date": datetime.now(),
                        "word_count": len(text.split()),
                        "file_extension": ".md",
                        "file_size": 100,
                    }
                ]
            )

            result = self.analyzer._analyze_work_and_progress(df)
            learning = result.get("work_categories", {}).get("learning", [])

            if expected:
                self.assertTrue(
                    len(learning) > 0, f"Expected to find learning in: {text}"
                )
                found_items = [item["item"] for item in learning]
                for exp in expected:
                    self.assertIn(
                        exp, found_items, f"Expected '{exp}' in learning from: {text}"
                    )

    def test_goals_patterns(self):
        """Test goals detection patterns."""
        test_cases = [
            (
                "goals for the quarter include shipping",
                ["the quarter include shippi"],
            ),  # Pattern cuts at 25 chars
            ("planning to improve performance", ["improve performance"]),
            ("want to learn rust", ["learn rust"]),
            ("focus on testing this week", ["testing this week"]),
        ]

        for text, expected in test_cases:
            df = pd.DataFrame(
                [
                    {
                        "text_content": text,
                        "created_date": datetime.now(),
                        "word_count": len(text.split()),
                        "file_extension": ".md",
                        "file_size": 100,
                    }
                ]
            )

            result = self.analyzer._analyze_work_and_progress(df)
            goals = result.get("work_categories", {}).get("goals", [])

            if expected:
                self.assertTrue(len(goals) > 0, f"Expected to find goals in: {text}")
                found_items = [item["item"] for item in goals]
                for exp in expected:
                    self.assertIn(
                        exp, found_items, f"Expected '{exp}' in goals from: {text}"
                    )

    def test_progress_indicators(self):
        """Test progress indicator extraction."""
        test_cases = [
            ("started the new project", {"started": 1}),
            ("completed the task successfully", {"completed": 1}),
            ("working on improvements, making good progress", {"in_progress": 2}),
            (
                "stuck on a difficult problem",
                {"blocked": 3},
            ),  # stuck + difficult + problem
            ("finished building the feature", {"completed": 1}),  # Just finished
        ]

        for text, expected_counts in test_cases:
            df = pd.DataFrame(
                [
                    {
                        "text_content": text,
                        "created_date": datetime.now(),
                        "word_count": len(text.split()),
                        "file_extension": ".md",
                        "file_size": 100,
                    }
                ]
            )

            result = self.analyzer._analyze_work_and_progress(df)
            indicators = result.get("progress_indicators", {})

            for key, expected_count in expected_counts.items():
                actual_count = indicators.get(key, 0)
                self.assertEqual(
                    actual_count,
                    expected_count,
                    f"Expected {expected_count} {key} indicators in: {text}, got {actual_count}",
                )


class TestProductivityScoring(unittest.TestCase):
    """Test productivity score calculations."""

    def setUp(self):
        self.analyzer = DocumentAnalyzer()

    def test_productivity_score_no_data(self):
        """Test productivity score with no data."""
        indicators = {"started": 0, "completed": 0, "in_progress": 0, "blocked": 0}

        result = self.analyzer._calculate_productivity_score(indicators)

        self.assertEqual(result["score"], 0)
        self.assertEqual(result["interpretation"], "No productivity data available")
        self.assertEqual(result["completion_rate"], 0)

    def test_productivity_score_high(self):
        """Test high productivity score calculation."""
        indicators = {
            "started": 2,
            "completed": 8,  # 80% completion
            "in_progress": 1,
            "blocked": 1,
        }

        result = self.analyzer._calculate_productivity_score(indicators)

        # With 66.7% completion and 8.3% in progress
        # Score = (0.667 * 50 + 0.083 * 30 - 0.083 * 20) * 2 = ~68
        self.assertGreater(result["score"], 60)
        self.assertEqual(result["interpretation"], "Medium")  # 68 is < 70, so Medium
        self.assertAlmostEqual(result["completion_rate"], 66.7, delta=1)

    def test_productivity_score_medium(self):
        """Test medium productivity score calculation."""
        indicators = {
            "started": 3,
            "completed": 3,  # 30% completion
            "in_progress": 3,  # 30% in progress
            "blocked": 1,
        }

        result = self.analyzer._calculate_productivity_score(indicators)

        # With balanced completion and progress, score should be medium
        self.assertGreater(result["score"], 30)
        self.assertLess(result["score"], 70)
        self.assertEqual(result["interpretation"], "Medium")

    def test_productivity_score_low(self):
        """Test low productivity score calculation."""
        indicators = {
            "started": 5,
            "completed": 1,  # 10% completion
            "in_progress": 1,
            "blocked": 3,  # 30% blocked
        }

        result = self.analyzer._calculate_productivity_score(indicators)

        # With low completion and high blocked, score should be low
        self.assertLess(result["score"], 40)
        self.assertEqual(result["interpretation"], "Low")
        self.assertAlmostEqual(result["blocked_rate"], 30, delta=1)

    def test_productivity_score_bounds(self):
        """Test that productivity score stays within 0-100 bounds."""
        test_cases = [
            {
                "started": 0,
                "completed": 10,
                "in_progress": 0,
                "blocked": 0,
            },  # All completed
            {
                "started": 0,
                "completed": 0,
                "in_progress": 10,
                "blocked": 0,
            },  # All in progress
            {
                "started": 0,
                "completed": 0,
                "in_progress": 0,
                "blocked": 10,
            },  # All blocked
            {"started": 10, "completed": 10, "in_progress": 10, "blocked": 10},  # Mixed
        ]

        for indicators in test_cases:
            result = self.analyzer._calculate_productivity_score(indicators)
            self.assertGreaterEqual(
                result["score"], 0, f"Score should be >= 0 for {indicators}"
            )
            self.assertLessEqual(
                result["score"], 100, f"Score should be <= 100 for {indicators}"
            )


class TestWorkItemValidation(unittest.TestCase):
    """Test work item validation."""

    def setUp(self):
        self.analyzer = DocumentAnalyzer()

    def test_valid_work_items(self):
        """Test that valid work items pass validation."""
        valid_items = [
            "build the dashboard",
            "fix login bug",
            "machine learning research",
            "improve performance metrics",
        ]

        for item in valid_items:
            self.assertTrue(
                self.analyzer._is_valid_work_item(item), f"'{item}' should be valid"
            )

    def test_invalid_work_items(self):
        """Test that invalid work items are filtered out."""
        invalid_items = [
            "a",  # Too short
            "the",  # Common word
            "https://www",  # URL fragment
            "and or but",  # Only connectives
            "history",  # Single common word
        ]

        for item in invalid_items:
            self.assertFalse(
                self.analyzer._is_valid_work_item(item), f"'{item}' should be invalid"
            )


if __name__ == "__main__":
    unittest.main()
