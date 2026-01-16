#!/usr/bin/env python3
"""
Integration test script for Steerlly SDK.

Prerequisites:
1. API running locally: cd apps/api && uvicorn src.main:app --reload
2. Valid API key from the database

Usage:
    python test_integration.py --api-key sk_live_xxx --base-url http://localhost:8000
"""

import argparse
import sys
from pathlib import Path

# Add the SDK to path for local testing
sys.path.insert(0, str(Path(__file__).parent))

from steerlly import Steerlly, AsyncSteerlly
from steerlly.exceptions import AuthenticationError, APIError


def test_sync_client(api_key: str, base_url: str, feature: str, user_id: str):
    """Test synchronous client."""
    print("\n" + "=" * 50)
    print("🧪 Testing SYNC client")
    print("=" * 50)
    
    client = Steerlly(api_key=api_key, base_url=base_url, timeout=300.0)
    
    try:
        # 1. Create session
        print("\n📌 Creating session...")
        session = client.sessions.create(feature=feature, user_id=user_id)
        print(f"   ✅ Session created: {session.id}")
        print(f"   - Feature: {session.feature_id}")
        print(f"   - Status: {session.status}")
        
        # 2. Get session
        print("\n📌 Getting session...")
        session_details = client.sessions.get(session.id)
        print(f"   ✅ Session retrieved: {session_details.id}")
        
        # 3. List sessions
        print("\n📌 Listing sessions...")
        sessions = client.sessions.list(feature=feature, user_id=user_id)
        print(f"   ✅ Found {len(sessions)} session(s)")
        
        # 4. Send message (streaming)
        print("\n📌 Sending message (streaming)...")
        print("   Response: ", end="", flush=True)
        for event in client.messages.stream(session.id, "Bonjour, qui es-tu ?"):
            if event.type.value == "chunk":
                print(event.content, end="", flush=True)
            elif event.type.value == "tool_call_start":
                print(f"\n   🔧 Tool: {event.tool_name}", end="", flush=True)
            elif event.type.value == "error":
                print(f"\n   ❌ Error: {event.error_message}")
        print("\n   ✅ Stream complete")
        
        # 5. Get history
        print("\n📌 Getting message history...")
        messages = client.messages.history(session.id)
        print(f"   ✅ Found {len(messages)} message(s)")
        for msg in messages:
            role_icon = "👤" if msg.role == "user" else "🤖"
            content_preview = msg.content[:50] + "..." if len(msg.content) > 50 else msg.content
            print(f"   {role_icon} {msg.role}: {content_preview}")
        
        # 6. Send message (non-streaming)
        print("\n📌 Sending message (non-streaming)...")
        response = client.messages.send(session.id, "Réponds en une phrase.")
        print(f"   ✅ Response: {response.content[:100]}...")
        print(f"   - Tokens: {response.tokens}")
        
        print("\n" + "=" * 50)
        print("✅ All SYNC tests passed!")
        print("=" * 50)
        return True
        
    except AuthenticationError as e:
        print(f"\n❌ Authentication failed: {e}")
        return False
    except APIError as e:
        print(f"\n❌ API error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {type(e).__name__}: {e}")
        return False
    finally:
        client.close()


async def test_async_client(api_key: str, base_url: str, feature: str, user_id: str):
    """Test asynchronous client."""
    print("\n" + "=" * 50)
    print("🧪 Testing ASYNC client")
    print("=" * 50)
    
    async with AsyncSteerlly(api_key=api_key, base_url=base_url) as client:
        try:
            # 1. Create session
            print("\n📌 Creating session...")
            session = await client.sessions.create(feature=feature, user_id=user_id)
            print(f"   ✅ Session created: {session.id}")
            
            # 2. Send message (streaming)
            print("\n📌 Sending message (streaming)...")
            print("   Response: ", end="", flush=True)
            async for event in client.messages.stream(session.id, "Dis bonjour !"):
                if event.type.value == "chunk":
                    print(event.content, end="", flush=True)
            print("\n   ✅ Stream complete")
            
            # 3. Get history
            print("\n📌 Getting message history...")
            messages = await client.messages.history(session.id)
            print(f"   ✅ Found {len(messages)} message(s)")
            
            print("\n" + "=" * 50)
            print("✅ All ASYNC tests passed!")
            print("=" * 50)
            return True
            
        except AuthenticationError as e:
            print(f"\n❌ Authentication failed: {e}")
            return False
        except APIError as e:
            print(f"\n❌ API error: {e}")
            return False
        except Exception as e:
            print(f"\n❌ Unexpected error: {type(e).__name__}: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(description="Test Steerlly SDK integration")
    parser.add_argument("--api-key", required=True, help="Your API key (sk_live_xxx)")
    parser.add_argument("--base-url", default="http://localhost:8000", help="API base URL")
    parser.add_argument("--feature", default="support-client", help="Feature slug to test")
    parser.add_argument("--user-id", default="test_user_123", help="Test user ID")
    parser.add_argument("--async-only", action="store_true", help="Only run async tests")
    parser.add_argument("--sync-only", action="store_true", help="Only run sync tests")
    
    args = parser.parse_args()
    
    print("\n🚀 Steerlly SDK Integration Test")
    print(f"   API: {args.base_url}")
    print(f"   Feature: {args.feature}")
    print(f"   User: {args.user_id}")
    
    results = []
    
    # Sync tests
    if not args.async_only:
        results.append(("SYNC", test_sync_client(
            args.api_key, args.base_url, args.feature, args.user_id
        )))
    
    # Async tests
    if not args.sync_only:
        import asyncio
        results.append(("ASYNC", asyncio.run(test_async_client(
            args.api_key, args.base_url, args.feature, args.user_id
        ))))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 SUMMARY")
    print("=" * 50)
    all_passed = True
    for name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"   {name}: {status}")
        if not passed:
            all_passed = False
    
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
