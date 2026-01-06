#!/usr/bin/env python3
"""
Backend API Testing for Basketball Playbook App - Badge and Theme Quiz Testing
Tests quiz generation by theme, quiz attempts with badges, and progress tracking
"""

import json
import os
import requests
import sys
import uuid
from datetime import datetime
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

def test_progress_overview_with_existing_user(results: TestResults):
    """Test Phase D.1: GET /api/progress/overview?user_id=demo -> 200 with non-null fields"""
    print("\n=== Testing Progress Overview - Existing User ===")
    
    try:
        response = requests.get(f"{API_BASE}/progress/overview?user_id=demo", timeout=10)
        
        if response.status_code != 200:
            results.failure("Progress overview existing user", f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        
        # Check required fields exist and are not null
        required_fields = ['user_id', 'badges', 'streak', 'stats']
        for field in required_fields:
            if field not in data:
                results.failure("Progress overview existing user", f"Missing field '{field}'")
                return
                
        # Check streak structure and integer types
        streak = data.get('streak', {})
        if 'current' not in streak or 'best' not in streak:
            results.failure("Progress overview existing user", "streak missing 'current' or 'best' fields")
            return
            
        # Verify streak values are integers
        if not isinstance(streak['current'], int) or not isinstance(streak['best'], int):
            results.failure("Progress overview existing user", f"streak.current ({type(streak['current'])}) and streak.best ({type(streak['best'])}) must be integers")
            return
            
        # Check stats structure
        stats = data.get('stats', {})
        required_stats = ['attempts', 'avg_score', 'best_score', 'avg_time_sec', 'by_level']
        for stat in required_stats:
            if stat not in stats:
                results.failure("Progress overview existing user", f"Missing stats field '{stat}'")
                return
                
        # Check by_level structure
        by_level = stats.get('by_level', {})
        if not isinstance(by_level, dict):
            results.failure("Progress overview existing user", "by_level should be a dict")
            return
            
        results.success(f"Progress overview existing user - 200 status, all required fields present, streak types are int")
        
    except Exception as e:
        results.failure("Progress overview existing user", f"Request failed: {str(e)}")

def test_progress_overview_new_user(results: TestResults):
    """Test Phase D.2: GET /api/progress/overview?user_id=new_user -> 200 with default values"""
    print("\n=== Testing Progress Overview - New User ===")
    
    try:
        # Use a unique user ID that shouldn't exist
        new_user_id = f"test_user_no_attempts_{uuid.uuid4().hex[:8]}"
        response = requests.get(f"{API_BASE}/progress/overview?user_id={new_user_id}", timeout=10)
        
        if response.status_code != 200:
            results.failure("Progress overview new user", f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        
        # Check default values for new user
        stats = data.get('stats', {})
        streak = data.get('streak', {})
        
        # Verify default values
        if stats.get('attempts') != 0:
            results.failure("Progress overview new user", f"Expected attempts=0, got {stats.get('attempts')}")
            return
            
        if stats.get('avg_score') != 0.0:
            results.failure("Progress overview new user", f"Expected avg_score=0.0, got {stats.get('avg_score')}")
            return
            
        if stats.get('best_score') != 0:
            results.failure("Progress overview new user", f"Expected best_score=0, got {stats.get('best_score')}")
            return
            
        if stats.get('avg_time_sec') != 0.0:
            results.failure("Progress overview new user", f"Expected avg_time_sec=0.0, got {stats.get('avg_time_sec')}")
            return
            
        # Verify streak values are integers and default to 0
        if not isinstance(streak.get('current'), int) or streak.get('current') != 0:
            results.failure("Progress overview new user", f"Expected streak.current=0 (int), got {streak.get('current')} ({type(streak.get('current'))})")
            return
            
        if not isinstance(streak.get('best'), int) or streak.get('best') != 0:
            results.failure("Progress overview new user", f"Expected streak.best=0 (int), got {streak.get('best')} ({type(streak.get('best'))})")
            return
            
        results.success("Progress overview new user - 200 status, all default values correct, streak types are int")
        
    except Exception as e:
        results.failure("Progress overview new user", f"Request failed: {str(e)}")

def test_streak_integer_types(results: TestResults):
    """Test Phase D.3: Verify streak.current and streak.best are integers"""
    print("\n=== Testing Streak Integer Types ===")
    
    try:
        response = requests.get(f"{API_BASE}/progress/overview?user_id=demo", timeout=10)
        
        if response.status_code != 200:
            results.failure("Streak integer types", "Could not get data for type check")
            return
            
        data = response.json()
        streak = data.get('streak', {})
        
        current_type = type(streak.get('current'))
        best_type = type(streak.get('best'))
        
        if current_type != int:
            results.failure("Streak integer types", f"streak.current is {current_type}, expected int")
            return
            
        if best_type != int:
            results.failure("Streak integer types", f"streak.best is {best_type}, expected int")
            return
            
        results.success(f"Streak integer types - streak.current and streak.best are both integers")
        
    except Exception as e:
        results.failure("Streak integer types", f"Request failed: {str(e)}")

def test_smoke_test_attempts_consistency(results: TestResults):
    """Test Phase D.4: Smoke test - compare attempts count with GET /api/quiz-attempts"""
    print("\n=== Testing Attempts Count Consistency ===")
    
    try:
        # Get progress overview
        progress_response = requests.get(f"{API_BASE}/progress/overview?user_id=demo", timeout=10)
        if progress_response.status_code != 200:
            results.failure("Attempts consistency", "Could not get progress overview")
            return
            
        progress_data = progress_response.json()
        progress_attempts = progress_data.get('stats', {}).get('attempts', 0)
        
        # Get quiz attempts
        attempts_response = requests.get(f"{API_BASE}/quiz-attempts?user_id=demo", timeout=10)
        if attempts_response.status_code != 200:
            results.failure("Attempts consistency", "Could not get quiz attempts")
            return
            
        attempts_data = attempts_response.json()
        actual_attempts = len(attempts_data.get('attempts', []))
        
        if progress_attempts != actual_attempts:
            results.failure("Attempts consistency", f"Attempts count mismatch - progress: {progress_attempts}, actual: {actual_attempts}")
            return
            
        results.success(f"Attempts consistency - progress overview and quiz attempts count match ({progress_attempts})")
        
    except Exception as e:
        results.failure("Attempts consistency", f"Request failed: {str(e)}")

# ===== PHASE C LEARNING PATH TESTS =====

def test_learning_path_new_user(results: TestResults):
    """Test Phase C.1: GET /api/learning-path?user_id=new_user_xyz (sans tentatives) -> 200 avec current_level=1 et next_steps contient learn + quiz."""
    print("\n=== Testing Learning Path - New User ===")
    
    test_name = "Learning path new user"
    
    try:
        response = requests.get(f"{API_BASE}/learning-path?user_id=new_user_xyz", timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        
        # Check current_level = 1
        if data.get("current_level") != 1:
            results.failure(test_name, f"Expected current_level=1, got {data.get('current_level')}")
            return
        
        # Check next_steps contains learn + quiz
        next_steps = data.get("next_steps", [])
        if len(next_steps) < 2:
            results.failure(test_name, f"Expected at least 2 next_steps, got {len(next_steps)}")
            return
            
        step_types = [step.get("type") for step in next_steps]
        if "learn" not in step_types:
            results.failure(test_name, f"Expected 'learn' step in next_steps, got types: {step_types}")
            return
        if "quiz" not in step_types:
            results.failure(test_name, f"Expected 'quiz' step in next_steps, got types: {step_types}")
            return
            
        results.success(f"{test_name} - 200 status, current_level=1, next_steps contains learn + quiz")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_learning_path_user_with_attempts(results: TestResults):
    """Test Phase C.2: GET /api/learning-path?user_id=demo (avec tentatives) -> 200 et next_steps contient learn + quiz theme."""
    print("\n=== Testing Learning Path - User with Attempts ===")
    
    test_name = "Learning path user with attempts"
    
    try:
        response = requests.get(f"{API_BASE}/learning-path?user_id=demo", timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        
        # Check next_steps contains learn + quiz
        next_steps = data.get("next_steps", [])
        if len(next_steps) < 2:
            results.failure(test_name, f"Expected at least 2 next_steps, got {len(next_steps)}")
            return
            
        step_types = [step.get("type") for step in next_steps]
        if "learn" not in step_types:
            results.failure(test_name, f"Expected 'learn' step in next_steps, got types: {step_types}")
            return
        if "quiz" not in step_types:
            results.failure(test_name, f"Expected 'quiz' step in next_steps, got types: {step_types}")
            return
            
        results.success(f"{test_name} - 200 status, next_steps contains learn + quiz")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_quiz_step_fields(results: TestResults):
    """Test Phase C.3: Vérifie que le champ quiz contient level, category (si mode=theme) et mode."""
    print("\n=== Testing Quiz Step Fields ===")
    
    test_name = "Quiz step required fields"
    
    try:
        # Test with new user first
        response = requests.get(f"{API_BASE}/learning-path?user_id=new_user_xyz", timeout=10)
        if response.status_code == 200:
            data = response.json()
            next_steps = data.get("next_steps", [])
            quiz_steps = [step for step in next_steps if step.get("type") == "quiz"]
            
            if quiz_steps:
                quiz_step = quiz_steps[0]
                
                # Check required fields
                if "level" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'level' field")
                    return
                if "mode" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'mode' field")
                    return
        
        # Test with user with attempts (should have theme mode)
        response = requests.get(f"{API_BASE}/learning-path?user_id=demo", timeout=10)
        if response.status_code == 200:
            data = response.json()
            next_steps = data.get("next_steps", [])
            quiz_steps = [step for step in next_steps if step.get("type") == "quiz"]
            
            if quiz_steps:
                quiz_step = quiz_steps[0]
                
                # Check required fields
                if "level" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'level' field")
                    return
                if "mode" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'mode' field")
                    return
                    
                # If mode is theme, category should be present
                if quiz_step.get("mode") == "theme" and "category" not in quiz_step:
                    results.failure(test_name, "Quiz step with mode=theme missing 'category' field")
                    return
        
        results.success(f"{test_name} - Quiz steps have level, mode, and category (when mode=theme)")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_learning_path_missing_user_id(results: TestResults):
    """Test Phase C.4: Vérifie erreurs: user_id manquant -> 400."""
    print("\n=== Testing Learning Path - Missing User ID ===")
    
    test_name = "Learning path missing user_id error"
    
    try:
        response = requests.get(f"{API_BASE}/learning-path", timeout=10)
        
        if response.status_code != 400:
            results.failure(test_name, f"Expected 400, got {response.status_code}")
            return
            
        results.success(f"{test_name} - Missing user_id correctly returns 400")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

# ===== NEW BADGE AND THEME TESTING FUNCTIONS =====

def test_quiz_generation_by_theme(results: TestResults):
    """Test 1: Quiz generation by theme for all categories and levels"""
    print("\n=== Testing Quiz Generation by Theme ===")
    
    categories = ["defense", "offense", "inbound"]
    levels = [1, 2, 3]
    
    for category in categories:
        for level in levels:
            test_name = f"Quiz theme {category} level {level}"
            
            try:
                url = f"{API_BASE}/quizzes/generate?level={level}&category={category}&mode=theme"
                response = requests.get(url, timeout=10)
                
                if response.status_code != 200:
                    results.failure(test_name, f"Status {response.status_code}: {response.text}")
                    continue
                
                data = response.json()
                
                # Verify response structure
                if "quiz" not in data:
                    results.failure(test_name, "Missing 'quiz' in response")
                    continue
                
                quiz = data["quiz"]
                questions = quiz.get("questions", [])
                
                # Verify exactly 10 questions
                if len(questions) != 10:
                    results.failure(test_name, f"Expected 10 questions, got {len(questions)}")
                    continue
                
                # Verify all questions have unique play_category matching the requested category
                categories_found = set()
                all_same_category = True
                
                for q in questions:
                    q_category = q.get("play_category")
                    if q_category != category:
                        all_same_category = False
                        break
                    categories_found.add(q_category)
                
                if not all_same_category:
                    results.failure(test_name, f"Not all questions have play_category={category}")
                    continue
                
                if len(categories_found) != 1 or category not in categories_found:
                    results.failure(test_name, f"Expected unique category {category}, found {categories_found}")
                    continue
                
                # Verify required fields in questions
                required_fields = ["_id", "level", "type", "play_name", "prompt"]
                all_valid = True
                
                for q in questions:
                    for field in required_fields:
                        if field not in q:
                            results.failure(test_name, f"Missing field '{field}' in question")
                            all_valid = False
                            break
                    
                    # Verify no answer field is exposed
                    if "answer" in q:
                        results.failure(test_name, "Answer field should not be present in questions")
                        all_valid = False
                        break
                    
                    if not all_valid:
                        break
                
                if all_valid:
                    results.success(f"{test_name} - 10 questions, all {category} category, proper structure")
                    
            except Exception as e:
                results.failure(test_name, f"Request failed: {str(e)}")

def get_correct_answers(question_ids: List[str]) -> Dict[str, Any]:
    """Get correct answers for questions using the reveal endpoint"""
    correct_answers = {}
    
    for qid in question_ids:
        try:
            payload = {"question_id": qid}
            response = requests.post(f"{API_BASE}/questions/reveal", json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                correct_answers[qid] = data.get("correct_answer")
            else:
                # Fallback to a reasonable guess
                correct_answers[qid] = "A"  # Default for MCQ
        except:
            correct_answers[qid] = "A"  # Default fallback
    
    return correct_answers

def test_quiz_attempts_with_category(results: TestResults):
    """Test 2: Quiz attempts with category parameter"""
    print("\n=== Testing Quiz Attempts with Category ===")
    
    test_name = "Quiz attempt with category=defense level=3"
    
    try:
        # Get a quiz first
        url = f"{API_BASE}/quizzes/generate?level=3&category=defense&mode=theme"
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Failed to get quiz: {response.status_code}")
            return None
        
        quiz_data = response.json()
        questions = quiz_data["quiz"]["questions"]
        question_ids = [q["_id"] for q in questions]
        
        # Create answers - try to get correct answers
        correct_answers = get_correct_answers(question_ids)
        
        answers = []
        for qid in question_ids:
            correct_answer = correct_answers.get(qid, "A")
            answers.append({
                "question_id": qid,
                "value": correct_answer
            })
        
        # Generate test user ID
        user_id = f"test_badges_user_{uuid.uuid4().hex[:8]}"
        
        # Submit quiz attempt
        payload = {
            "user_id": user_id,
            "level": 3,
            "category": "defense",
            "question_ids": question_ids,
            "answers": answers,
            "duration_sec": 120
        }
        
        response = requests.post(f"{API_BASE}/quiz-attempts", json=payload, timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Status {response.status_code}: {response.text}")
            return None
        
        # Verify response structure
        data = response.json()
        if "result" not in data:
            results.failure(test_name, "Missing 'result' in response")
            return None
        
        result = data["result"]
        required_fields = ["score", "total", "duration_sec", "streak", "new_badges", "corrections"]
        
        for field in required_fields:
            if field not in result:
                results.failure(test_name, f"Missing field '{field}' in result")
                return None
        
        results.success(f"{test_name} - Score: {result['score']}/{result['total']}, Streak: {result['streak']}")
        return user_id
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")
        return None

def test_victory_badges(results: TestResults):
    """Test 3: Victory badges after 3 successful quizzes"""
    print("\n=== Testing Victory x3 Badge ===")
    
    test_name = "Victory x3 badge after 3 successful quizzes"
    user_id = f"test_victory_badges_{uuid.uuid4().hex[:8]}"
    
    try:
        # Make 3 successful quiz attempts
        for attempt in range(3):
            # Get a quiz
            response = requests.get(f"{API_BASE}/quizzes/generate?level=1&category=defense&mode=theme", timeout=10)
            
            if response.status_code != 200:
                results.failure(test_name, f"Failed to get quiz for attempt {attempt+1}")
                return
            
            quiz_data = response.json()
            questions = quiz_data["quiz"]["questions"]
            question_ids = [q["_id"] for q in questions]
            
            # Force at least 7/10 correct (70% pass threshold)
            correct_answers = get_correct_answers(question_ids)
            
            answers = []
            for i, qid in enumerate(question_ids):
                if i < 7:  # First 7 correct
                    correct_answer = correct_answers.get(qid, "A")
                    answers.append({"question_id": qid, "value": correct_answer})
                else:  # Rest wrong
                    wrong_answer = "WRONG"
                    answers.append({"question_id": qid, "value": wrong_answer})
            
            # Submit quiz attempt
            payload = {
                "user_id": user_id,
                "level": 1,
                "category": "defense",
                "question_ids": question_ids,
                "answers": answers,
                "duration_sec": 90
            }
            
            response = requests.post(f"{API_BASE}/quiz-attempts", json=payload, timeout=10)
            
            if response.status_code != 200:
                results.failure(test_name, f"Failed quiz attempt {attempt+1}: {response.status_code}")
                return
            
            result = response.json()["result"]
            
            # Check for badge on 3rd attempt
            if attempt == 2:  # 3rd attempt (0-indexed)
                new_badges = result.get("new_badges", [])
                if "Victoires x3" in new_badges:
                    results.success(f"{test_name} - Badge 'Victoires x3' awarded after 3 successful quizzes")
                    return
        
        # If we get here, badge wasn't awarded
        results.failure(test_name, "Badge 'Victoires x3' not awarded after 3 successful attempts")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_boss_badges(results: TestResults):
    """Test 4: Boss badges after 2 successful level 3 quizzes in same category"""
    print("\n=== Testing Boss Badges ===")
    
    categories_to_test = [("defense", "Boss Défense"), ("offense", "Boss Attaque"), ("inbound", "Boss Remises")]
    
    for category, expected_badge in categories_to_test:
        test_name = f"Boss badge '{expected_badge}' for category {category}"
        user_id = f"test_boss_{category}_{uuid.uuid4().hex[:8]}"
        
        try:
            # Make 2 successful level 3 attempts in this category
            for attempt in range(2):
                # Get a level 3 quiz for this category
                response = requests.get(f"{API_BASE}/quizzes/generate?level=3&category={category}&mode=theme", timeout=10)
                
                if response.status_code != 200:
                    results.failure(test_name, f"Failed to get level 3 {category} quiz")
                    break
                
                quiz_data = response.json()
                questions = quiz_data["quiz"]["questions"]
                question_ids = [q["_id"] for q in questions]
                
                # Force at least 7/10 correct answers
                correct_answers = get_correct_answers(question_ids)
                
                answers = []
                for i, qid in enumerate(question_ids):
                    if i < 7:  # First 7 correct
                        correct_answer = correct_answers.get(qid, "A")
                        answers.append({"question_id": qid, "value": correct_answer})
                    else:  # Rest wrong
                        wrong_answer = "WRONG"
                        answers.append({"question_id": qid, "value": wrong_answer})
                
                # Submit quiz attempt
                payload = {
                    "user_id": user_id,
                    "level": 3,
                    "category": category,
                    "question_ids": question_ids,
                    "answers": answers,
                    "duration_sec": 150
                }
                
                response = requests.post(f"{API_BASE}/quiz-attempts", json=payload, timeout=10)
                
                if response.status_code != 200:
                    results.failure(test_name, f"Failed boss quiz attempt {attempt+1}")
                    break
                
                # Check for badge on 2nd attempt
                if attempt == 1:  # 2nd attempt (0-indexed)
                    result = response.json()["result"]
                    new_badges = result.get("new_badges", [])
                    if expected_badge in new_badges:
                        results.success(f"{test_name} - Badge '{expected_badge}' awarded after 2 boss {category} quizzes")
                        break
            else:
                # If we completed both attempts without getting the badge
                results.failure(test_name, f"Badge '{expected_badge}' not awarded after 2 boss {category} attempts")
                
        except Exception as e:
            results.failure(test_name, f"Request failed: {str(e)}")

def test_progress_counters_update(results: TestResults):
    """Test 5: Verify progress counters are updated correctly"""
    print("\n=== Testing Progress Counters Update ===")
    
    test_name = "Progress counters verification"
    user_id = f"test_progress_{uuid.uuid4().hex[:8]}"
    
    try:
        # Make a quiz attempt first
        response = requests.get(f"{API_BASE}/quizzes/generate?level=2&category=offense&mode=theme", timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, "Failed to get quiz for progress test")
            return
        
        quiz_data = response.json()
        questions = quiz_data["quiz"]["questions"]
        question_ids = [q["_id"] for q in questions]
        
        # Make a successful attempt
        correct_answers = get_correct_answers(question_ids)
        answers = []
        for i, qid in enumerate(question_ids):
            if i < 8:  # 8/10 correct (80%)
                correct_answer = correct_answers.get(qid, "A")
                answers.append({"question_id": qid, "value": correct_answer})
            else:
                answers.append({"question_id": qid, "value": "WRONG"})
        
        payload = {
            "user_id": user_id,
            "level": 2,
            "category": "offense",
            "question_ids": question_ids,
            "answers": answers,
            "duration_sec": 100
        }
        
        response = requests.post(f"{API_BASE}/quiz-attempts", json=payload, timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Failed to submit quiz attempt: {response.status_code}")
            return
        
        # Now check progress overview
        response = requests.get(f"{API_BASE}/progress/overview?user_id={user_id}", timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Failed to get progress overview: {response.status_code}")
            return
        
        data = response.json()
        
        # Verify structure
        required_fields = ["user_id", "badges", "streak", "stats"]
        for field in required_fields:
            if field not in data:
                results.failure(test_name, f"Missing field '{field}' in progress overview")
                return
        
        stats = data["stats"]
        
        # Verify we have the attempt recorded
        if stats.get("attempts", 0) == 0:
            results.failure(test_name, "No quiz attempts recorded in progress")
            return
        
        # Verify by_level stats
        by_level = stats.get("by_level", {})
        level_2_stats = by_level.get("2", {})
        
        if level_2_stats.get("attempts", 0) == 0:
            results.failure(test_name, "Level 2 attempts not recorded in by_level stats")
            return
        
        results.success(f"{test_name} - Progress counters updated: {stats['attempts']} attempts, level 2: {level_2_stats.get('attempts', 0)} attempts")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

# ===== PHASE C LEARNING PATH TESTS =====

def test_learning_path_new_user(results: TestResults):
    """Test Phase C.1: GET /api/learning-path?user_id=new_user_xyz (sans tentatives) -> 200 avec current_level=1 et next_steps contient learn + quiz."""
    print("\n=== Testing Learning Path - New User ===")
    
    test_name = "Learning path new user"
    
    try:
        response = requests.get(f"{API_BASE}/learning-path?user_id=new_user_xyz", timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        
        # Check current_level = 1
        if data.get("current_level") != 1:
            results.failure(test_name, f"Expected current_level=1, got {data.get('current_level')}")
            return
        
        # Check next_steps contains learn + quiz
        next_steps = data.get("next_steps", [])
        if len(next_steps) < 2:
            results.failure(test_name, f"Expected at least 2 next_steps, got {len(next_steps)}")
            return
            
        step_types = [step.get("type") for step in next_steps]
        if "learn" not in step_types:
            results.failure(test_name, f"Expected 'learn' step in next_steps, got types: {step_types}")
            return
        if "quiz" not in step_types:
            results.failure(test_name, f"Expected 'quiz' step in next_steps, got types: {step_types}")
            return
            
        results.success(f"{test_name} - 200 status, current_level=1, next_steps contains learn + quiz")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_learning_path_user_with_attempts(results: TestResults):
    """Test Phase C.2: GET /api/learning-path?user_id=demo (avec tentatives) -> 200 et next_steps contient learn + quiz theme."""
    print("\n=== Testing Learning Path - User with Attempts ===")
    
    test_name = "Learning path user with attempts"
    
    try:
        response = requests.get(f"{API_BASE}/learning-path?user_id=demo", timeout=10)
        
        if response.status_code != 200:
            results.failure(test_name, f"Status code {response.status_code}, response: {response.text}")
            return
            
        data = response.json()
        
        # Check next_steps contains learn + quiz
        next_steps = data.get("next_steps", [])
        if len(next_steps) < 2:
            results.failure(test_name, f"Expected at least 2 next_steps, got {len(next_steps)}")
            return
            
        step_types = [step.get("type") for step in next_steps]
        if "learn" not in step_types:
            results.failure(test_name, f"Expected 'learn' step in next_steps, got types: {step_types}")
            return
        if "quiz" not in step_types:
            results.failure(test_name, f"Expected 'quiz' step in next_steps, got types: {step_types}")
            return
            
        results.success(f"{test_name} - 200 status, next_steps contains learn + quiz")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_quiz_step_fields(results: TestResults):
    """Test Phase C.3: Vérifie que le champ quiz contient level, category (si mode=theme) et mode."""
    print("\n=== Testing Quiz Step Fields ===")
    
    test_name = "Quiz step required fields"
    
    try:
        # Test with new user first
        response = requests.get(f"{API_BASE}/learning-path?user_id=new_user_xyz", timeout=10)
        if response.status_code == 200:
            data = response.json()
            next_steps = data.get("next_steps", [])
            quiz_steps = [step for step in next_steps if step.get("type") == "quiz"]
            
            if quiz_steps:
                quiz_step = quiz_steps[0]
                
                # Check required fields
                if "level" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'level' field")
                    return
                if "mode" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'mode' field")
                    return
        
        # Test with user with attempts (should have theme mode)
        response = requests.get(f"{API_BASE}/learning-path?user_id=demo", timeout=10)
        if response.status_code == 200:
            data = response.json()
            next_steps = data.get("next_steps", [])
            quiz_steps = [step for step in next_steps if step.get("type") == "quiz"]
            
            if quiz_steps:
                quiz_step = quiz_steps[0]
                
                # Check required fields
                if "level" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'level' field")
                    return
                if "mode" not in quiz_step:
                    results.failure(test_name, "Quiz step missing 'mode' field")
                    return
                    
                # If mode is theme, category should be present
                if quiz_step.get("mode") == "theme" and "category" not in quiz_step:
                    results.failure(test_name, "Quiz step with mode=theme missing 'category' field")
                    return
        
        results.success(f"{test_name} - Quiz steps have level, mode, and category (when mode=theme)")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def test_learning_path_missing_user_id(results: TestResults):
    """Test Phase C.4: Vérifie erreurs: user_id manquant -> 400."""
    print("\n=== Testing Learning Path - Missing User ID ===")
    
    test_name = "Learning path missing user_id error"
    
    try:
        response = requests.get(f"{API_BASE}/learning-path", timeout=10)
        
        if response.status_code != 400:
            results.failure(test_name, f"Expected 400, got {response.status_code}")
            return
            
        results.success(f"{test_name} - Missing user_id correctly returns 400")
        
    except Exception as e:
        results.failure(test_name, f"Request failed: {str(e)}")

def main():
    """Run all backend tests including Phase C learning path functionality."""
    print("🏀 Starting Backend API Tests - Phase C Learning Path Testing")
    print("=" * 60)
    
    results = TestResults()
    
    # PHASE C TESTS - Learning Path (as requested in review)
    print("\n🟡 PHASE C TESTS - Learning Path Adaptive")
    test_learning_path_new_user(results)
    test_learning_path_user_with_attempts(results)
    test_quiz_step_fields(results)
    test_learning_path_missing_user_id(results)
    
    # Original Phase B Tests
    print("\n🔵 PHASE B TESTS - Quiz Functionality")
    test_quiz_generation_levels(results)
    test_category_filter(results)
    user_id = test_quiz_attempts_nominal(results)
    test_quiz_attempts_errors(results)
    test_quiz_attempts_list(results, user_id)
    
    # Original Phase D Tests
    print("\n🟢 PHASE D TESTS - Progress Overview")
    test_progress_overview_with_existing_user(results)
    test_progress_overview_new_user(results)
    test_streak_integer_types(results)
    test_smoke_test_attempts_consistency(results)
    
    # Badge and Theme Tests
    print("\n🏆 BADGE AND THEME TESTS")
    test_quiz_generation_by_theme(results)
    category_user_id = test_quiz_attempts_with_category(results)
    test_victory_badges(results)
    test_boss_badges(results)
    test_progress_counters_update(results)
    
    print("\n" + "=" * 60)
    success = results.summary()
    
    if success:
        print("🎉 All backend tests passed including Phase C learning path functionality!")
        return 0
    else:
        print("💥 Some backend tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)