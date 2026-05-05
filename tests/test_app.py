"""
Tests for the FastAPI application using AAA (Arrange-Act-Assert) pattern.

This module contains comprehensive tests for all endpoints in the Mergington High School API.
"""

import pytest
from fastapi.testclient import TestClient


class TestRootEndpoint:
    """Tests for the root endpoint (GET /)."""

    def test_root_redirects_to_static_index(self, client: TestClient):
        """Test that root endpoint redirects to static index.html."""
        # Arrange - No special setup needed

        # Act - Make GET request to root
        response = client.get("/")

        # Assert - Check redirect response
        assert response.status_code == 307  # Temporary redirect
        assert response.headers["location"] == "/static/index.html"


class TestActivitiesEndpoint:
    """Tests for the activities endpoint (GET /activities)."""

    def test_get_all_activities_returns_data(self, client: TestClient):
        """Test that GET /activities returns all activity data."""
        # Arrange - No special setup needed

        # Act - Make GET request to activities endpoint
        response = client.get("/activities")

        # Assert - Check response structure and content
        assert response.status_code == 200
        data = response.json()

        # Verify we have the expected activities
        expected_activities = [
            "Chess Club", "Programming Class", "Gym Class", "Basketball Team",
            "Tennis Club", "Art Studio", "Drama Club", "Debate Club", "Science Olympiad"
        ]

        for activity in expected_activities:
            assert activity in data
            assert "description" in data[activity]
            assert "schedule" in data[activity]
            assert "max_participants" in data[activity]
            assert "participants" in data[activity]
            assert isinstance(data[activity]["participants"], list)

    def test_activities_have_correct_structure(self, client: TestClient):
        """Test that each activity has the required fields with correct types."""
        # Arrange - No special setup needed

        # Act - Make GET request to activities endpoint
        response = client.get("/activities")

        # Assert - Check data structure
        assert response.status_code == 200
        data = response.json()

        # Check one activity as example
        chess_club = data["Chess Club"]
        assert isinstance(chess_club["description"], str)
        assert isinstance(chess_club["schedule"], str)
        assert isinstance(chess_club["max_participants"], int)
        assert isinstance(chess_club["participants"], list)
        assert all(isinstance(email, str) for email in chess_club["participants"])


class TestSignupEndpoint:
    """Tests for the signup endpoint (POST /activities/{activity_name}/signup)."""

    def test_successful_signup_for_activity(self, client: TestClient):
        """Test successful signup for an existing activity."""
        # Arrange - Prepare signup data
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"

        # Act - Make POST request to signup endpoint
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert - Check successful response
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]

    def test_signup_for_nonexistent_activity_returns_404(self, client: TestClient):
        """Test that signing up for a non-existent activity returns 404."""
        # Arrange - Use non-existent activity name
        activity_name = "NonExistent Activity"
        email = "student@mergington.edu"

        # Act - Make POST request to signup endpoint
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert - Check 404 error response
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "Activity not found" in data["detail"]

    def test_duplicate_signup_returns_400_error(self, client: TestClient):
        """Test that signing up twice with same email returns 400 error."""
        # Arrange - First signup
        activity_name = "Programming Class"
        email = "duplicatestudent@mergington.edu"

        # Act - First signup (should succeed)
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert - First signup succeeds
        assert response1.status_code == 200

        # Act - Second signup with same email (should fail)
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert - Second signup fails with 400
        assert response2.status_code == 400
        data = response2.json()
        assert "detail" in data
        assert "Student already registered" in data["detail"]

    def test_signup_with_special_characters_in_activity_name(self, client: TestClient):
        """Test signup with activity name containing spaces."""
        # Arrange - Activity name with spaces
        activity_name = "Art Studio"
        email = "artstudent@mergington.edu"

        # Act - Make POST request to signup endpoint
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert - Check successful response
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]