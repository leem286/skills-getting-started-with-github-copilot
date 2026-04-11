"""
Test suite for the Mergington High School Activities API
Uses AAA (Arrange-Act-Assert) pattern for test structure
"""

import pytest
from src.app import activities


class TestGetActivities:
    """Tests for GET /activities endpoint"""

    def test_get_activities_returns_all_activities(self, client, reset_activities):
        """
        Test: GET /activities returns all activities
        
        Arrange: No setup needed - activities already loaded via fixture
        Act: Make GET request to /activities
        Assert: Status 200 and all activities returned
        """
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "Chess Club" in data
        assert "Test Activity" in data
        assert len(data) == 2

    def test_get_activities_includes_activity_details(self, client, reset_activities):
        """
        Test: GET /activities returns activity details correctly
        
        Arrange: No setup needed
        Act: Make GET request to /activities
        Assert: Activity contains all required fields
        """
        # Act
        response = client.get("/activities")
        
        # Assert
        data = response.json()
        activity = data["Chess Club"]
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity
        assert activity["max_participants"] == 12
        assert len(activity["participants"]) == 2


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""

    def test_signup_for_activity_success(self, client, reset_activities):
        """
        Test: Student can successfully sign up for an activity
        
        Arrange: New student email and test activity
        Act: POST to signup endpoint
        Assert: Status 200, email added to participants
        """
        # Arrange
        email = "new.student@mergington.edu"
        activity_name = "Test Activity"
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert
        assert response.status_code == 200
        assert f"Signed up {email}" in response.json()["message"]
        assert email in activities[activity_name]["participants"]

    def test_signup_duplicate_registration_fails(self, client, reset_activities):
        """
        Test: Student cannot register twice for the same activity
        
        Arrange: Student already registered in Chess Club
        Act: Attempt to sign up with same email again
        Assert: Status 400 with appropriate error message
        """
        # Arrange
        email = "michael@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]
        # Verify participant count unchanged
        assert activities[activity_name]["participants"].count(email) == 1

    def test_signup_invalid_activity_fails(self, client, reset_activities):
        """
        Test: Cannot sign up for non-existent activity
        
        Arrange: Non-existent activity name
        Act: POST to signup endpoint for invalid activity
        Assert: Status 404 with appropriate error message
        """
        # Arrange
        email = "student@mergington.edu"
        activity_name = "Non Existent Activity"
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_adds_to_participants_list(self, client, reset_activities):
        """
        Test: Signup correctly adds email to activity's participants list
        
        Arrange: Test activity with empty participants, new student email
        Act: Sign up for activity
        Assert: Email is in participants list at correct position
        """
        # Arrange
        email = "alice@mergington.edu"
        activity_name = "Test Activity"
        initial_count = len(activities[activity_name]["participants"])
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert
        assert response.status_code == 200
        assert len(activities[activity_name]["participants"]) == initial_count + 1
        assert activities[activity_name]["participants"][-1] == email

    def test_signup_multiple_students_different_activities(self, client, reset_activities):
        """
        Test: Multiple students can sign up for different activities
        
        Arrange: Two different students and two activities
        Act: Sign up each student to different activity
        Assert: Both signups succeed, each activity has correct participants
        """
        # Arrange
        email1 = "student1@mergington.edu"
        email2 = "student2@mergington.edu"
        
        # Act
        response1 = client.post(f"/activities/Chess Club/signup?email={email1}")
        response2 = client.post(f"/activities/Test Activity/signup?email={email2}")
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert email1 in activities["Chess Club"]["participants"]
        assert email2 in activities["Test Activity"]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""

    def test_unregister_success(self, client, reset_activities):
        """
        Test: Student can successfully unregister from activity
        
        Arrange: Student registered in Chess Club
        Act: DELETE from unregister endpoint
        Assert: Status 200, email removed from participants
        """
        # Arrange
        email = "michael@mergington.edu"
        activity_name = "Chess Club"
        initial_count = len(activities[activity_name]["participants"])
        
        # Act
        response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        
        # Assert
        assert response.status_code == 200
        assert f"Unregistered {email}" in response.json()["message"]
        assert email not in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == initial_count - 1

    def test_unregister_not_registered_fails(self, client, reset_activities):
        """
        Test: Cannot unregister student who is not registered
        
        Arrange: Student not registered for activity
        Act: Attempt to unregister
        Assert: Status 400 with appropriate error message
        """
        # Arrange
        email = "not.registered@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        
        # Assert
        assert response.status_code == 400
        assert "not registered" in response.json()["detail"]

    def test_unregister_invalid_activity_fails(self, client, reset_activities):
        """
        Test: Cannot unregister from non-existent activity
        
        Arrange: Non-existent activity name
        Act: DELETE from unregister endpoint for invalid activity
        Assert: Status 404 with appropriate error message
        """
        # Arrange
        email = "michael@mergington.edu"
        activity_name = "Non Existent Activity"
        
        # Act
        response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unregister_removes_from_participants(self, client, reset_activities):
        """
        Test: Unregister correctly removes email from participants list
        
        Arrange: Two students registered, unregister one
        Act: DELETE for one student
        Assert: Only that student removed, other remains
        """
        # Arrange
        email_to_remove = "michael@mergington.edu"
        email_to_keep = "daniel@mergington.edu"
        activity_name = "Chess Club"
        
        # Act
        response = client.delete(f"/activities/{activity_name}/unregister?email={email_to_remove}")
        
        # Assert
        assert response.status_code == 200
        assert email_to_remove not in activities[activity_name]["participants"]
        assert email_to_keep in activities[activity_name]["participants"]


class TestEdgeCases:
    """Tests for edge cases and boundary conditions"""

    def test_empty_participants_activity(self, client, reset_activities):
        """
        Test: Activities with no participants are handled correctly
        
        Arrange: Test Activity has empty participants list
        Act: Get activities
        Assert: Empty participants list is preserved
        """
        # Arrange
        activity_name = "Test Activity"
        
        # Act
        response = client.get("/activities")
        
        # Assert
        data = response.json()
        assert data[activity_name]["participants"] == []
        assert len(data[activity_name]["participants"]) == 0

    def test_signup_to_nearly_full_activity(self, client, reset_activities):
        """
        Test: Can sign up to activity that is near capacity
        
        Arrange: Test Activity has max 2 participants, 0 currently registered
        Act: Sign up one student
        Assert: Signup succeeds, 1 spot left remains available
        """
        # Arrange
        email = "first.student@mergington.edu"
        activity_name = "Test Activity"
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert
        assert response.status_code == 200
        remaining = activities[activity_name]["max_participants"] - len(activities[activity_name]["participants"])
        assert remaining == 1

    def test_signup_and_unregister_sequence(self, client, reset_activities):
        """
        Test: Sign up and unregister in sequence works correctly
        
        Arrange: New student, test activity
        Act: Sign up, then unregister same student
        Assert: Both operations succeed, participant count returns to 0
        """
        # Arrange
        email = "sequence.test@mergington.edu"
        activity_name = "Test Activity"
        
        # Act - Sign up
        signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert - Sign up succeeded
        assert signup_response.status_code == 200
        assert email in activities[activity_name]["participants"]
        
        # Act - Unregister
        unregister_response = client.delete(f"/activities/{activity_name}/unregister?email={email}")
        
        # Assert - Unregister succeeded
        assert unregister_response.status_code == 200
        assert email not in activities[activity_name]["participants"]
        assert len(activities[activity_name]["participants"]) == 0

    def test_special_characters_in_email(self, client, reset_activities):
        """
        Test: Emails with special characters are handled correctly
        
        Arrange: Email with dots (common in real emails)
        Act: Sign up with special character email
        Assert: Signup succeeds with valid email
        """
        # Arrange
        email = "student.test.email@mergington.edu"
        activity_name = "Test Activity"
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup?email={email}")
        
        # Assert
        assert response.status_code == 200
        assert email in activities[activity_name]["participants"]
