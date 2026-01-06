#!/usr/bin/env python3
"""
Deployment Readiness Testing Script
Re-test backend after query projections changes.

Focus:
1) GET /api/progress/overview?user_id=demo and a no-attempt user -> ensure fields are correct.
2) GET /api/learning-path?user_id=demo -> ensure still works.
3) Basic smoke: /api/plays, /api/quizzes/generate.
"""

import asyncio
import json
import sys
from typing import Any, Dict, List

import aiohttp


# Backend URL from frontend/.env
BACKEND_URL = "https://play-scholar-1.preview.emergentagent.com/api"

class DeploymentTester:
    def __init__(self):
        self.session = None
        self.test_results = []
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def log_test(self, test_name: str, passed: bool, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
        if details:
            print(f"   Details: {details}")
        self.test_results.append({
            "test": test_name,
            "passed": passed,
            "details": details
        })
    
    async def test_progress_overview_demo_user(self):
        """Test GET /api/progress/overview?user_id=demo - user with attempts"""
        try:
            url = f"{BACKEND_URL}/progress/overview"
            params = {"user_id": "demo"}
            
            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    self.log_test("Progress Overview - Demo User", False, f"Status: {response.status}")
                    return
                
                data = await response.json()
                
                # Check required fields structure after query projections changes
                required_fields = ["user_id", "badges", "streak", "stats"]
                missing_fields = [f for f in required_fields if f not in data]
                if missing_fields:
                    self.log_test("Progress Overview - Demo User", False, f"Missing fields: {missing_fields}")
                    return
                
                # Check streak structure
                streak = data.get("streak", {})
                if not isinstance(streak, dict) or "current" not in streak or "best" not in streak:
                    self.log_test("Progress Overview - Demo User", False, "Invalid streak structure")
                    return
                
                # Check stats structure
                stats = data.get("stats", {})
                required_stats = ["attempts", "avg_score", "best_score", "avg_time_sec", "by_level"]
                missing_stats = [f for f in required_stats if f not in stats]
                if missing_stats:
                    self.log_test("Progress Overview - Demo User", False, f"Missing stats: {missing_stats}")
                    return
                
                # Check by_level structure
                by_level = stats.get("by_level", {})
                for level in ["1", "2", "3"]:
                    if level not in by_level:
                        self.log_test("Progress Overview - Demo User", False, f"Missing level {level} in by_level")
                        return
                    level_data = by_level[level]
                    required_level_fields = ["attempts", "avg_score", "accuracy"]
                    missing_level_fields = [f for f in required_level_fields if f not in level_data]
                    if missing_level_fields:
                        self.log_test("Progress Overview - Demo User", False, f"Missing level {level} fields: {missing_level_fields}")
                        return
                
                # Check data types
                if not isinstance(data["badges"], list):
                    self.log_test("Progress Overview - Demo User", False, "badges should be a list")
                    return
                
                if not isinstance(streak["current"], int) or not isinstance(streak["best"], int):
                    self.log_test("Progress Overview - Demo User", False, "streak values should be integers")
                    return
                
                # Verify query projections are working - check that we have the expected fields
                # The query projection should include: score, question_ids, duration_sec, level
                attempts_count = stats.get("attempts", 0)
                avg_score = stats.get("avg_score", 0.0)
                best_score = stats.get("best_score", 0)
                avg_time = stats.get("avg_time_sec", 0.0)
                
                self.log_test("Progress Overview - Demo User", True, 
                             f"All fields correct after query projections. Attempts: {attempts_count}, "
                             f"Avg Score: {avg_score:.1f}, Best: {best_score}, Avg Time: {avg_time:.1f}s")
                
        except Exception as e:
            self.log_test("Progress Overview - Demo User", False, f"Exception: {str(e)}")
    
    async def test_progress_overview_new_user(self):
        """Test GET /api/progress/overview?user_id=new_user_xyz - user with no attempts"""
        try:
            url = f"{BACKEND_URL}/progress/overview"
            params = {"user_id": "new_user_deployment_test"}
            
            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    self.log_test("Progress Overview - New User", False, f"Status: {response.status}")
                    return
                
                data = await response.json()
                
                # Check that new user has default values
                stats = data.get("stats", {})
                expected_defaults = {
                    "attempts": 0,
                    "avg_score": 0.0,
                    "best_score": 0,
                    "avg_time_sec": 0.0
                }
                
                for field, expected_value in expected_defaults.items():
                    actual_value = stats.get(field)
                    if actual_value != expected_value:
                        self.log_test("Progress Overview - New User", False, f"{field}: expected {expected_value}, got {actual_value}")
                        return
                
                # Check streak defaults
                streak = data.get("streak", {})
                if streak.get("current") != 0 or streak.get("best") != 0:
                    self.log_test("Progress Overview - New User", False, f"Expected streak 0/0, got {streak.get('current')}/{streak.get('best')}")
                    return
                
                # Check by_level defaults
                by_level = stats.get("by_level", {})
                for level in ["1", "2", "3"]:
                    level_data = by_level.get(level, {})
                    if level_data.get("attempts") != 0 or level_data.get("avg_score") != 0.0 or level_data.get("accuracy") != 0.0:
                        self.log_test("Progress Overview - New User", False, f"Level {level} should have default values")
                        return
                
                self.log_test("Progress Overview - New User", True, "All default values correct for new user after query projections")
                
        except Exception as e:
            self.log_test("Progress Overview - New User", False, f"Exception: {str(e)}")
    
    async def test_learning_path_demo_user(self):
        """Test GET /api/learning-path?user_id=demo - ensure still works after query projections"""
        try:
            url = f"{BACKEND_URL}/learning-path"
            params = {"user_id": "demo"}
            
            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    self.log_test("Learning Path - Demo User", False, f"Status: {response.status}")
                    return
                
                data = await response.json()
                
                # Check required fields
                required_fields = ["user_id", "current_level", "next_steps"]
                missing_fields = [f for f in required_fields if f not in data]
                if missing_fields:
                    self.log_test("Learning Path - Demo User", False, f"Missing fields: {missing_fields}")
                    return
                
                # Check current_level is valid
                current_level = data.get("current_level")
                if not isinstance(current_level, int) or current_level not in [1, 2, 3]:
                    self.log_test("Learning Path - Demo User", False, f"Invalid current_level: {current_level}")
                    return
                
                # Check next_steps structure
                next_steps = data.get("next_steps", [])
                if not isinstance(next_steps, list) or len(next_steps) == 0:
                    self.log_test("Learning Path - Demo User", False, "next_steps should be a non-empty list")
                    return
                
                # Validate each step
                for i, step in enumerate(next_steps):
                    if "type" not in step or "title" not in step or "reason" not in step:
                        self.log_test("Learning Path - Demo User", False, f"Step {i} missing required fields")
                        return
                    
                    step_type = step.get("type")
                    if step_type == "learn":
                        if "play_id" not in step:
                            self.log_test("Learning Path - Demo User", False, f"Learn step {i} missing play_id")
                            return
                    elif step_type == "quiz":
                        if "level" not in step or "mode" not in step:
                            self.log_test("Learning Path - Demo User", False, f"Quiz step {i} missing level or mode")
                            return
                        # Check if it's a theme quiz
                        if step.get("mode") == "theme" and "category" not in step:
                            self.log_test("Learning Path - Demo User", False, f"Theme quiz step {i} missing category")
                            return
                
                # Verify query projections are working - the endpoint uses projections for quiz_attempts
                # Projection: {"level": 1, "score": 1, "category": 1, "created_at": 1}
                self.log_test("Learning Path - Demo User", True, 
                             f"Learning path working correctly after query projections. "
                             f"Current level: {current_level}, Steps: {len(next_steps)}")
                
        except Exception as e:
            self.log_test("Learning Path - Demo User", False, f"Exception: {str(e)}")
    
    async def test_plays_endpoint_smoke(self):
        """Test GET /api/plays - basic smoke test"""
        try:
            url = f"{BACKEND_URL}/plays"
            
            async with self.session.get(url) as response:
                if response.status != 200:
                    self.log_test("Plays Endpoint Smoke", False, f"Status: {response.status}")
                    return
                
                data = await response.json()
                
                # Check structure
                if "plays" not in data:
                    self.log_test("Plays Endpoint Smoke", False, "Missing 'plays' field")
                    return
                
                plays = data.get("plays", [])
                if not isinstance(plays, list) or len(plays) == 0:
                    self.log_test("Plays Endpoint Smoke", False, "plays should be a non-empty list")
                    return
                
                # Check first play structure
                first_play = plays[0]
                required_fields = ["_id", "category", "name", "title", "objective"]
                missing_fields = [f for f in required_fields if f not in first_play]
                if missing_fields:
                    self.log_test("Plays Endpoint Smoke", False, f"First play missing fields: {missing_fields}")
                    return
                
                self.log_test("Plays Endpoint Smoke", True, f"Smoke test passed - {len(plays)} plays retrieved")
                
        except Exception as e:
            self.log_test("Plays Endpoint Smoke", False, f"Exception: {str(e)}")
    
    async def test_quiz_generate_smoke(self):
        """Test GET /api/quizzes/generate - basic smoke test"""
        try:
            url = f"{BACKEND_URL}/quizzes/generate"
            params = {"level": 1, "limit": 10}
            
            async with self.session.get(url, params=params) as response:
                if response.status != 200:
                    self.log_test("Quiz Generate Smoke", False, f"Status: {response.status}")
                    return
                
                data = await response.json()
                
                # Check structure
                if "quiz" not in data:
                    self.log_test("Quiz Generate Smoke", False, "Missing 'quiz' field")
                    return
                
                quiz = data.get("quiz", {})
                if "level" not in quiz or "questions" not in quiz:
                    self.log_test("Quiz Generate Smoke", False, "Quiz missing level or questions")
                    return
                
                questions = quiz.get("questions", [])
                if not isinstance(questions, list) or len(questions) != 10:
                    self.log_test("Quiz Generate Smoke", False, f"Expected 10 questions, got {len(questions)}")
                    return
                
                # Check first question structure
                if questions:
                    first_q = questions[0]
                    required_fields = ["_id", "level", "type", "play_name", "prompt"]
                    missing_fields = [f for f in required_fields if f not in first_q]
                    if missing_fields:
                        self.log_test("Quiz Generate Smoke", False, f"First question missing fields: {missing_fields}")
                        return
                    
                    # Ensure answer field is not exposed
                    if "answer" in first_q:
                        self.log_test("Quiz Generate Smoke", False, "Answer field should not be exposed in quiz generation")
                        return
                
                self.log_test("Quiz Generate Smoke", True, f"Smoke test passed - quiz generated with {len(questions)} questions")
                
        except Exception as e:
            self.log_test("Quiz Generate Smoke", False, f"Exception: {str(e)}")
    
    async def run_deployment_tests(self):
        """Run deployment readiness tests after query projections changes"""
        print("🚀 Deployment Readiness Testing - Query Projections Follow-up")
        print("=" * 70)
        print("Focus: Re-test backend after query projections changes")
        print()
        
        # 1. Progress overview tests (main focus - query projections impact)
        print("1️⃣ Testing Progress Overview with Query Projections")
        await self.test_progress_overview_demo_user()
        await self.test_progress_overview_new_user()
        
        # 2. Learning path test (uses query projections)
        print("\n2️⃣ Testing Learning Path with Query Projections")
        await self.test_learning_path_demo_user()
        
        # 3. Basic smoke tests
        print("\n3️⃣ Basic Smoke Tests")
        await self.test_plays_endpoint_smoke()
        await self.test_quiz_generate_smoke()
        
        # Summary
        print("\n" + "=" * 70)
        print("📊 DEPLOYMENT READINESS SUMMARY")
        print("=" * 70)
        
        passed = sum(1 for result in self.test_results if result["passed"])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        
        if total - passed > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["passed"]:
                    print(f"  - {result['test']}: {result['details']}")
        else:
            print("\n✅ ALL TESTS PASSED - DEPLOYMENT READY!")
        
        success_rate = (passed / total * 100) if total > 0 else 0
        print(f"\nSuccess Rate: {success_rate:.1f}%")
        
        return passed == total


async def main():
    """Main test runner for deployment readiness"""
    async with DeploymentTester() as tester:
        success = await tester.run_deployment_tests()
        return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)