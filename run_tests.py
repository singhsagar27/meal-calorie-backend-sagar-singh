#!/usr/bin/env python3
"""
Comprehensive test runner for the Meal Calorie API
"""
import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*60}")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.stdout:
        print("STDOUT:")
        print(result.stdout)
    
    if result.stderr:
        print("STDERR:")
        print(result.stderr)
    
    if result.returncode == 0:
        print(f"✅ {description} - PASSED")
        return True
    else:
        print(f"❌ {description} - FAILED (exit code: {result.returncode})")
        return False


def main():
    """Run all tests and checks"""
    print("🧪 Meal Calorie API - Comprehensive Test Suite")
    print("=" * 60)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    results = []
    
    # 1. Linting
    results.append(run_command(
        "python -m flake8 app tests --max-line-length=100 --ignore=E203,W503",
        "Code Linting (flake8)"
    ))
    
    # 2. Type checking
    results.append(run_command(
        "python -m mypy app --ignore-missing-imports",
        "Type Checking (mypy)"
    ))
    
    # 3. Security check
    results.append(run_command(
        "python -m bandit -r app -f json -o bandit-report.json",
        "Security Analysis (bandit)"
    ))
    
    # 4. Unit tests
    results.append(run_command(
        "python -m pytest tests/ -v --tb=short --cov=app --cov-report=html --cov-report=term",
        "Unit Tests with Coverage"
    ))
    
    # 5. Performance tests
    results.append(run_command(
        "python -m pytest tests/test_performance.py -v --tb=short",
        "Performance Tests"
    ))
    
    # 6. Security tests
    results.append(run_command(
        "python -m pytest tests/test_security.py -v --tb=short",
        "Security Tests"
    ))
    
    # 7. Validation tests
    results.append(run_command(
        "python -m pytest tests/test_validation.py -v --tb=short",
        "Validation Tests"
    ))
    
    # 8. Integration tests
    results.append(run_command(
        "python -m pytest tests/test_auth.py tests/test_calories.py -v --tb=short",
        "Integration Tests"
    ))
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 TEST SUMMARY")
    print(f"{'='*60}")
    
    passed = sum(results)
    total = len(results)
    
    test_names = [
        "Code Linting",
        "Type Checking", 
        "Security Analysis",
        "Unit Tests",
        "Performance Tests",
        "Security Tests",
        "Validation Tests",
        "Integration Tests"
    ]
    
    for i, (name, result) in enumerate(zip(test_names, results)):
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{i+1:2d}. {name:<20} {status}")
    
    print(f"\nOverall: {passed}/{total} test suites passed")
    
    if passed == total:
        print("🎉 All tests passed! Your code quality score: 100%")
        return 0
    else:
        print(f"⚠️  {total - passed} test suite(s) failed. Code quality score: {(passed/total)*100:.1f}%")
        return 1


if __name__ == "__main__":
    sys.exit(main())
