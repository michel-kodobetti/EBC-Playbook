#!/usr/bin/env python3
"""
Backend API Testing for Basketball Playbook App - Phase B Quiz
Tests quiz generation, quiz attempts, and quiz history endpoints
"""

import json
import os
import requests
import sys
import uuid
from typing import Dict, List, Any

# Get the backend URL from frontend .env file
def get_backend_url():
    """Get backend URL from frontend .env file"""
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('EXPO_PUBLIC_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except FileNotFoundError:
        print("❌ Frontend .env file not found")
        return None
    return None

BACKEND_URL = get_backend_url()
if not BACKEND_URL:
    print("❌ Could not find EXPO_PUBLIC_BACKEND_URL in frontend/.env")
    sys.exit(1)

API_BASE = f"{BACKEND_URL}/api"
print(f"🔗 Testing backend at: {API_BASE}")

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
        
    def success(self, test_name: str):
        self.passed += 1
        print(f"✅ {test_name}")
        
    def failure(self, test_name: str, error: str):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        print(f"❌ {test_name}: {error}")
        
    def summary(self):
        total = self.passed + self.failed
        print(f"\n📊 Test Summary: {self.passed}/{total} passed")
        if self.errors:
            print("\n🚨 Failed Tests:")
            for error in self.errors:
                print(f"  - {error}")
        return self.failed == 0

def test_root_endpoint(results: TestResults):
    """Test 6: Vérifie que l'endpoint racine /api/ renvoie message."""
    try:
        response = requests.get(f"{API_BASE}/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "message" in data:
                results.success("Root endpoint returns message")
            else:
                results.failure("Root endpoint", "Response missing 'message' field")
        else:
            results.failure("Root endpoint", f"Status code {response.status_code}")
    except Exception as e:
        results.failure("Root endpoint", f"Request failed: {str(e)}")

def test_plays_list(results: TestResults):
    """Test 1: GET /api/plays retourne {plays:[...]} avec au moins 12 items."""
    try:
        response = requests.get(f"{API_BASE}/plays", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "plays" in data and isinstance(data["plays"], list):
                plays_count = len(data["plays"])
                if plays_count >= 12:
                    results.success(f"Plays list returns {plays_count} items (≥12)")
                    return data["plays"]  # Return for further testing
                else:
                    results.failure("Plays list count", f"Only {plays_count} plays, expected ≥12")
            else:
                results.failure("Plays list format", "Response missing 'plays' array")
        else:
            results.failure("Plays list", f"Status code {response.status_code}")
    except Exception as e:
        results.failure("Plays list", f"Request failed: {str(e)}")
    return []

def test_play_structure(results: TestResults, plays: List[Dict]):
    """Test 2: Vérifie que chaque play a _id (string), category, name, title, objective, key_rules, roles, keywords, source.videoUrl."""
    if not plays:
        results.failure("Play structure", "No plays to test")
        return
    
    required_fields = ["_id", "category", "name", "title", "objective", "key_rules", "roles", "keywords", "source"]
    
    for i, play in enumerate(plays[:3]):  # Test first 3 plays for structure
        missing_fields = []
        for field in required_fields:
            if field not in play:
                missing_fields.append(field)
        
        if missing_fields:
            results.failure(f"Play {i+1} structure", f"Missing fields: {missing_fields}")
        else:
            # Check _id is string
            if not isinstance(play["_id"], str):
                results.failure(f"Play {i+1} _id type", f"_id is {type(play['_id'])}, expected string")
            
            # Check source.videoUrl exists
            if "source" in play and isinstance(play["source"], dict):
                if "videoUrl" not in play["source"]:
                    results.failure(f"Play {i+1} source", "Missing source.videoUrl")
                else:
                    results.success(f"Play {i+1} has all required fields including source.videoUrl")
            else:
                results.failure(f"Play {i+1} source", "Missing or invalid source object")

def test_category_filters(results: TestResults):
    """Test 3: GET /api/plays?category=defense/offense/inbound filtre correctement."""
    categories = ["defense", "offense", "inbound"]
    
    for category in categories:
        try:
            response = requests.get(f"{API_BASE}/plays?category={category}", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "plays" in data:
                    plays = data["plays"]
                    if plays:
                        # Check all plays have the correct category
                        wrong_category = [p for p in plays if p.get("category") != category]
                        if wrong_category:
                            results.failure(f"Category filter {category}", f"Found {len(wrong_category)} plays with wrong category")
                        else:
                            results.success(f"Category filter '{category}' works correctly ({len(plays)} plays)")
                    else:
                        results.failure(f"Category filter {category}", "No plays returned")
                else:
                    results.failure(f"Category filter {category}", "Response missing 'plays' array")
            else:
                results.failure(f"Category filter {category}", f"Status code {response.status_code}")
        except Exception as e:
            results.failure(f"Category filter {category}", f"Request failed: {str(e)}")

def test_play_detail(results: TestResults, plays: List[Dict]):
    """Test 4: GET /api/plays/{id} avec un id valide retourne play."""
    if not plays:
        results.failure("Play detail", "No plays available for testing")
        return
    
    # Test with first play's ID
    play_id = plays[0].get("_id")
    if not play_id:
        results.failure("Play detail", "First play has no _id")
        return
    
    try:
        response = requests.get(f"{API_BASE}/plays/{play_id}", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "play" in data:
                play = data["play"]
                if play.get("_id") == play_id:
                    results.success(f"Play detail for ID {play_id} returns correct play")
                else:
                    results.failure("Play detail", f"Returned play has different ID: {play.get('_id')}")
            else:
                results.failure("Play detail", "Response missing 'play' object")
        else:
            results.failure("Play detail", f"Status code {response.status_code}")
    except Exception as e:
        results.failure("Play detail", f"Request failed: {str(e)}")

def test_error_handling(results: TestResults):
    """Test 5: Erreurs: GET /api/plays/INVALID_ID -> 400, GET /api/plays/{valid_but_missing} -> 404."""
    
    # Test invalid ID format (should return 400)
    try:
        response = requests.get(f"{API_BASE}/plays/INVALID_ID", timeout=10)
        if response.status_code == 400:
            results.success("Invalid ID returns 400 error")
        else:
            results.failure("Invalid ID error", f"Expected 400, got {response.status_code}")
    except Exception as e:
        results.failure("Invalid ID error", f"Request failed: {str(e)}")
    
    # Test valid but non-existent ID (should return 404)
    # Using a valid ObjectId format that doesn't exist
    fake_id = "507f1f77bcf86cd799439011"
    try:
        response = requests.get(f"{API_BASE}/plays/{fake_id}", timeout=10)
        if response.status_code == 404:
            results.success("Non-existent valid ID returns 404 error")
        else:
            results.failure("Non-existent ID error", f"Expected 404, got {response.status_code}")
    except Exception as e:
        results.failure("Non-existent ID error", f"Request failed: {str(e)}")

def main():
    """Run all backend tests for Phase A playbook API."""
    print("🏀 Starting Backend API Tests - Phase A Playbook")
    print("=" * 60)
    
    results = TestResults()
    
    # Test 6: Root endpoint
    test_root_endpoint(results)
    
    # Test 1: Get plays list
    plays = test_plays_list(results)
    
    # Test 2: Play structure validation
    test_play_structure(results, plays)
    
    # Test 3: Category filtering
    test_category_filters(results)
    
    # Test 4: Play detail endpoint
    test_play_detail(results, plays)
    
    # Test 5: Error handling
    test_error_handling(results)
    
    print("\n" + "=" * 60)
    success = results.summary()
    
    if success:
        print("🎉 All backend tests passed!")
        return 0
    else:
        print("💥 Some backend tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)