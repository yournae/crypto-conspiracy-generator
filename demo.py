#!/usr/bin/env python3
"""
Demo script for Crypto Conspiracy Theory Generator.
Tests core functionality without running full test suite.
"""

import os
import sys
import time
import subprocess
import requests
import json

os.environ["MOCK_MODE"] = "true"

def start_server():
    """Start the FastAPI server"""
    print("🚀 Starting server...")
    proc = subprocess.Popen(
        ["uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)
    return proc


def test_health():
    """Test health endpoint"""
    print("\n📋 Testing health check...")
    try:
        response = requests.get("http://127.0.0.1:8000/health")
        assert response.status_code == 200
        print(f"✅ Health check: {response.json()}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False
    return True


def test_generate():
    """Test conspiracy generation"""
    print("\n🎭 Testing conspiracy generation...")
    try:
        response = requests.post(
            "http://127.0.0.1:8000/conspiracies/generate",
            json={"category": "satoshi"}
        )
        assert response.status_code == 200
        data = response.json()
        print(f"✅ Generated: {data['title']}")
        print(f"   Category: {data['category']}")
        print(f"   Confidence: {data['confidence']}")
        print(f"   Predictions: {len(data.get('predictions', []))}")
        print(f"   Evidence: {len(data.get('evidence', []))}")
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return False
    return True


def test_list():
    """Test list conspiracies"""
    print("\n📚 Testing list conspiracies...")
    try:
        response = requests.get("http://127.0.0.1:8000/conspiracies")
        assert response.status_code == 200
        data = response.json()
        print(f"✅ Found {len(data)} conspiracies")
    except Exception as e:
        print(f"❌ List failed: {e}")
        return False
    return True


def test_stats():
    """Test statistics"""
    print("\n📊 Testing statistics...")
    try:
        response = requests.get("http://127.0.0.1:8000/stats")
        assert response.status_code == 200
        data = response.json()
        print(f"✅ Total conspiracies: {data['total_conspiracies']}")
        print(f"   Total predictions: {data['total_predictions']}")
        print(f"   Pending: {data['pending_predictions']}")
        print(f"   Resolved: {data['resolved_predictions']}")
    except Exception as e:
        print(f"❌ Stats failed: {e}")
        return False
    return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("🎭 CRYPTO CONSPIRACY THEORY GENERATOR - DEMO")
    print("=" * 60)
    
    proc = start_server()
    
    try:
        tests = [
            test_health,
            test_generate,
            test_list,
            test_stats
        ]
        
        results = []
        for test in tests:
            results.append(test())
        
        print("\n" + "=" * 60)
        passed = sum(results)
        total = len(results)
        print(f"✅ DEMO COMPLETE: {passed}/{total} tests passed")
        print("=" * 60)
        
        return 0 if all(results) else 1
    
    finally:
        print("\n🛑 Stopping server...")
        proc.terminate()
        proc.wait()


if __name__ == "__main__":
    sys.exit(main())
