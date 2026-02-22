"""
Test script to verify all API features and identify issues.
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_analytics():
    """Test analytics endpoints"""
    print("\n" + "="*60)
    print("Testing Analytics Features...")
    print("="*60)
    
    endpoints = [
        "/api/analytics/full",
        "/api/analytics/trends",
        "/api/analytics/categories",
        "/api/analytics/hourly",
        "/api/analytics/severity",
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            print(f"\n[OK] {endpoint}: Status {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Data keys: {list(data.keys())}")
            else:
                print(f"  ERROR: {response.text}")
        except Exception as e:
            print(f"\n[FAIL] {endpoint}: FAILED - {e}")

def test_predictions():
    """Test prediction endpoints"""
    print("\n" + "="*60)
    print("Testing Prediction Features...")
    print("="*60)
    
    # Test model training
    print("\n1. Testing Train Model...")
    try:
        response = requests.post(f"{BASE_URL}/api/predictions/train")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   [FAIL]: {e}")
    
    # Test prediction generation
    print("\n2. Testing Generate Predictions...")
    try:
        params = {
            "hours_ahead": 24,
            "center_lng": 73.8567,
            "center_lat": 18.5204,
            "radius_deg": 0.05,
            "grid_resolution": 0.01
        }
        response = requests.get(f"{BASE_URL}/api/predictions/generate", params=params)
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Predictions count: {data.get('predictions_count', 0)}")
        print(f"   Model trained: {data.get('model_trained', False)}")
    except Exception as e:
        print(f"   [FAIL]: {e}")
    
    # Test active predictions
    print("\n3. Testing Active Predictions...")
    try:
        response = requests.get(f"{BASE_URL}/api/predictions/active")
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Active predictions: {data.get('count', 0)}")
    except Exception as e:
        print(f"   [FAIL]: {e}")
    
    # Test risk zones
    print("\n4. Testing Risk Zones...")
    try:
        response = requests.get(f"{BASE_URL}/api/predictions/zones")
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Risk zones: {data.get('count', 0)}")
    except Exception as e:
        print(f"   [FAIL]: {e}")

def test_chatbot():
    """Test chatbot endpoint"""
    print("\n" + "="*60)
    print("Testing Chatbot Feature...")
    print("="*60)
    
    test_messages = [
        "Give me a crime summary",
        "Where should I deploy patrols tonight?",
        "What are the current crime trends?",
    ]
    
    for msg in test_messages:
        print(f"\nQuery: \"{msg}\"")
        try:
            payload = {
                "message": msg,
                "conversation_history": []
            }
            response = requests.post(
                f"{BASE_URL}/api/chat/",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                reply = data.get("reply", "")
                print(f"   Reply preview: {reply[:150]}...")
                print(f"   Context used: {data.get('context_used', {})}")
            else:
                print(f"   ERROR: {response.text}")
        except Exception as e:
            print(f"   ✗ FAILED: {e}")

def test_crimes():
    """Test crimes endpoints"""
    print("\n" + "="*60)
    print("Testing Crimes Endpoints...")
    print("="*60)
    
    # Test get crimes
    print("\n1. Get Crimes (with filters)...")
    try:
        params = {
            "limit": 10,
            "category": "theft"
        }
        response = requests.get(f"{BASE_URL}/api/crimes/", params=params)
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Crimes returned: {data.get('count', 0)}")
    except Exception as e:
        print(f"   ✗ FAILED: {e}")
    
    # Test stats
    print("\n2. Get Stats...")
    try:
        response = requests.get(f"{BASE_URL}/api/crimes/stats")
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Total crimes: {data.get('total_crimes', 0)}")
        print(f"   Last 24h: {data.get('crimes_last_24h', 0)}")
    except Exception as e:
        print(f"   ✗ FAILED: {e}")

def main():
    print("\n" + "="*60)
    print("API COMPREHENSIVE TEST")
    print("="*60)
    
    # Test health
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"\n[OK] Backend is UP - Health: {response.json()}")
    except:
        print("\n[FAIL] Backend is DOWN!")
        return
    
    # Run all tests
    test_crimes()
    test_analytics()
    test_predictions()
    test_chatbot()
    
    print("\n" + "="*60)
    print("TESTS COMPLETED")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
