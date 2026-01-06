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

def test_quiz_generation_levels(results: TestResults):
    """Test 1: GET /api/quizzes/generate?level=1,2,3 -> 200, correct level, exactly 10 questions, expected fields, NO answer field"""
    print("\n=== Testing Quiz Generation for All Levels ===")
    
    for level in [1, 2, 3]:
        print(f"\nTesting level {level}...")
        try:
            response = requests.get(f"{API_BASE}/quizzes/generate?level={level}", timeout=10)
            
            if response.status_code != 200:
                results.failure(f"Quiz generation level {level}", f"Status code {response.status_code}, response: {response.text}")
                continue
                
            data = response.json()
            
            # Check structure
            if "quiz" not in data:
                results.failure(f"Quiz generation level {level}", "Missing 'quiz' field in response")
                continue
                
            quiz = data["quiz"]
            
            # Check level is correct
            if quiz.get("level") != level:
                results.failure(f"Quiz generation level {level}", f"Expected level {level}, got {quiz.get('level')}")
                continue
            
            # Check exactly 10 questions by default
            questions = quiz.get("questions", [])
            if len(questions) != 10:
                results.failure(f"Quiz generation level {level}", f"Expected 10 questions, got {len(questions)}")
                continue
            
            # Check expected fields and NO answer field
            all_questions_valid = True
            for i, question in enumerate(questions):
                required_fields = ["_id", "level", "type", "play_name", "prompt"]
                missing_fields = [field for field in required_fields if field not in question]
                if missing_fields:
                    results.failure(f"Quiz generation level {level}", f"Question {i+1} missing fields: {missing_fields}")
                    all_questions_valid = False
                    break
                    
                # Critical: Check NO answer field
                if "answer" in question:
                    results.failure(f"Quiz generation level {level}", f"Question {i+1} contains 'answer' field (should be hidden)")
                    all_questions_valid = False
                    break
            
            if all_questions_valid:
                results.success(f"Quiz generation level {level} - 200 status, correct level, 10 questions, required fields, NO answer field")
                
        except Exception as e:
            results.failure(f"Quiz generation level {level}", f"Request failed: {str(e)}")

def test_category_filter(results: TestResults):
    """Test 2: GET /api/quizzes/generate?level=1&category=defense -> all questions have play_category=defense"""
    print("\n=== Testing Category Filter ===")
    
    try:
        # Use limit=5 since there are only 5 defense questions available
        response = requests.get(f"{API_BASE}/quizzes/generate?level=1&category=defense&limit=5", timeout=10)
        
        if response.status_code != 200:
            results.failure("Category filter defense", f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        quiz = data.get("quiz", {})
        questions = quiz.get("questions", [])
        
        if len(questions) == 0:
            results.failure("Category filter defense", "No questions returned")
            return
        
        # Check all questions have play_category=defense
        defense_questions = [q for q in questions if q.get("play_category") == "defense"]
        if len(defense_questions) == len(questions):
            results.success(f"Category filter defense - all {len(questions)} questions have play_category=defense")
        else:
            results.failure("Category filter defense", f"Only {len(defense_questions)}/{len(questions)} questions have play_category=defense")
            
    except Exception as e:
        results.failure("Category filter defense", f"Request failed: {str(e)}")

def test_quiz_attempts_nominal(results: TestResults):
    """Test 3.1: POST /api/quiz-attempts nominal case -> 200, returns score/total/corrections/streak/new_badges"""
    print("\n=== Testing Quiz Attempts - Nominal Case ===")
    
    # First, get a quiz to have valid question IDs
    try:
        response = requests.get(f"{API_BASE}/quizzes/generate?level=1", timeout=10)
        if response.status_code != 200:
            results.failure("Quiz attempts nominal", f"Cannot get quiz for testing: {response.status_code}")
            return None
            
        quiz_data = response.json()
        questions = quiz_data["quiz"]["questions"]
        question_ids = [q["_id"] for q in questions]  # Use _id instead of id
        
        # Generate test user ID
        user_id = f"test_user_{uuid.uuid4().hex[:8]}"
        
        # Generate random answers
        answers = []
        for q in questions:
            if q.get("type") == "mcq":
                # Random MCQ answer (A, B, C, D)
                answers.append({"question_id": q["_id"], "value": "A"})
            else:
                # True/False question
                answers.append({"question_id": q["_id"], "value": True})
        
        attempt_payload = {
            "user_id": user_id,
            "level": 1,
            "question_ids": question_ids,
            "answers": answers,
            "duration_sec": 120
        }
        
        response = requests.post(f"{API_BASE}/quiz-attempts", json=attempt_payload, timeout=10)
        
        if response.status_code != 200:
            results.failure("Quiz attempts nominal", f"Status code {response.status_code}, response: {response.text}")
            return None
            
        data = response.json()
        result = data.get("result", {})
        
        # Check required fields in response
        required_fields = ["score", "total", "streak", "new_badges", "corrections"]
        missing_fields = [field for field in required_fields if field not in result]
        if missing_fields:
            results.failure("Quiz attempts nominal", f"Missing fields in result: {missing_fields}")
            return user_id
        
        # Check corrections have correct_answer
        corrections = result.get("corrections", [])
        if corrections:
            first_correction = corrections[0]
            if "correct_answer" not in first_correction:
                results.failure("Quiz attempts nominal", "Corrections missing correct_answer field")
                return user_id
        
        results.success(f"Quiz attempts nominal - 200 status, score: {result.get('score')}/{result.get('total')}, streak: {result.get('streak')}, corrections with correct_answer")
        return user_id
        
    except Exception as e:
        results.failure("Quiz attempts nominal", f"Request failed: {str(e)}")
        return None

def test_quiz_attempts_errors(results: TestResults):
    """Test 3.2 & 3.3: POST /api/quiz-attempts error cases -> 400"""
    print("\n=== Testing Quiz Attempts - Error Cases ===")
    
    # Get valid question IDs for testing
    try:
        response = requests.get(f"{API_BASE}/quizzes/generate?level=1", timeout=10)
        if response.status_code != 200:
            results.failure("Quiz attempts errors setup", "Cannot get quiz for error testing")
            return
            
        quiz_data = response.json()
        questions = quiz_data["quiz"]["questions"]
        question_ids = [q["_id"] for q in questions]  # Use _id instead of id
        answers = [{"question_id": q["_id"], "value": "A"} for q in questions]
        
        user_id = f"test_user_{uuid.uuid4().hex[:8]}"
        
        # Test 3.2: Error case - invalid level=9
        invalid_level_payload = {
            "user_id": user_id,
            "level": 9,  # Invalid level
            "question_ids": question_ids,
            "answers": answers,
            "duration_sec": 120
        }
        
        response = requests.post(f"{API_BASE}/quiz-attempts", json=invalid_level_payload, timeout=10)
        
        if response.status_code == 400:
            results.success("Quiz attempts error level=9 - correctly returns 400")
        else:
            results.failure("Quiz attempts error level=9", f"Expected 400, got {response.status_code}")
        
        # Test 3.3: Error case - invalid question_id
        invalid_qid_payload = {
            "user_id": user_id,
            "level": 1,
            "question_ids": ["invalid_question_id_123"],
            "answers": [{"question_id": "invalid_question_id_123", "value": "A"}],
            "duration_sec": 120
        }
        
        response = requests.post(f"{API_BASE}/quiz-attempts", json=invalid_qid_payload, timeout=10)
        
        if response.status_code == 400:
            results.success("Quiz attempts error invalid question_id - correctly returns 400")
        else:
            results.failure("Quiz attempts error invalid question_id", f"Expected 400, got {response.status_code}")
            
    except Exception as e:
        results.failure("Quiz attempts errors", f"Request failed: {str(e)}")

def test_quiz_attempts_list(results: TestResults, user_id: str):
    """Test 4: GET /api/quiz-attempts?user_id=... -> 200, returns attempts sorted desc"""
    print("\n=== Testing Quiz Attempts List ===")
    
    if not user_id:
        results.failure("Quiz attempts list", "No user_id available for testing")
        return
    
    try:
        response = requests.get(f"{API_BASE}/quiz-attempts?user_id={user_id}", timeout=10)
        
        if response.status_code != 200:
            results.failure("Quiz attempts list", f"Status code {response.status_code}, response: {response.text}")
            return
        
        data = response.json()
        attempts = data.get("attempts", [])
        
        if len(attempts) == 0:
            results.failure("Quiz attempts list", "No attempts returned")
            return
        
        # Check if sorted by created_at desc (most recent first)
        if len(attempts) > 1:
            first_date = attempts[0].get("created_at")
            second_date = attempts[1].get("created_at")
            if first_date and second_date and first_date >= second_date:
                results.success(f"Quiz attempts list - 200 status, {len(attempts)} attempts sorted desc by created_at")
            else:
                results.failure("Quiz attempts list", "Attempts not properly sorted by created_at desc")
        else:
            # Check structure of the attempt
            first_attempt = attempts[0]
            required_fields = ["user_id", "level", "created_at", "score", "duration_sec"]
            missing_fields = [field for field in required_fields if field not in first_attempt]
            if missing_fields:
                results.failure("Quiz attempts list", f"Attempt missing fields: {missing_fields}")
            else:
                results.success(f"Quiz attempts list - 200 status, {len(attempts)} attempt with required fields")
        
    except Exception as e:
        results.failure("Quiz attempts list", f"Request failed: {str(e)}")

def main():
    """Run all backend tests for Phase B Quiz functionality."""
    print("🏀 Starting Backend API Tests - Phase B Quiz")
    print("=" * 60)
    
    results = TestResults()
    
    # Test 1: Quiz generation for all levels
    test_quiz_generation_levels(results)
    
    # Test 2: Category filter
    test_category_filter(results)
    
    # Test 3.1: Quiz attempts nominal case
    user_id = test_quiz_attempts_nominal(results)
    
    # Test 3.2 & 3.3: Quiz attempts error cases
    test_quiz_attempts_errors(results)
    
    # Test 4: Quiz attempts list
    test_quiz_attempts_list(results, user_id)
    
    print("\n" + "=" * 60)
    success = results.summary()
    
    if success:
        print("🎉 All Phase B backend tests passed!")
        return 0
    else:
        print("💥 Some Phase B backend tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)