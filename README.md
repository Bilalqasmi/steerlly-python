# Steerlly Python SDK

Official Python SDK for the [Steerlly](https://steerlly.com) Agent Orchestration Platform.

## Installation

```bash
pip install steerlly
```

## Quick Start

```python
from steerlly import Steerlly

# Initialize the client
client = Steerlly(api_key="sk_live_xxx")

# Create a session
session = client.sessions.create(
    feature="support-client",  # Your feature slug
    user_id="user_123",        # Your user's ID
)

# Send a message and stream the response
for event in client.messages.stream(session.id, "Hello! I need help."):
    print(event.content, end="", flush=True)
```

## Async Support

```python
from steerlly import AsyncSteerlly

async def main():
    async with AsyncSteerlly(api_key="sk_live_xxx") as client:
        session = await client.sessions.create(
            feature="support-client",
            user_id="user_123",
        )
        
        async for event in client.messages.stream(session.id, "Hello!"):
            print(event.content, end="", flush=True)

import asyncio
asyncio.run(main())
```

## API Reference

### Sessions

```python
# Create a new session
session = client.sessions.create(feature="support", user_id="user_123")

# Get session details
session = client.sessions.get(session_id="sess_xxx")

# List user's sessions
sessions = client.sessions.list(feature="support", user_id="user_123")
```

### Messages

```python
# Stream response (recommended)
for event in client.messages.stream(session.id, "Your message"):
    if event.type == "chunk":
        print(event.content, end="")
    elif event.type == "tool_call_start":
        print(f"\n🔧 Calling {event.tool_name}...")

# Non-streaming (waits for complete response)
response = client.messages.send(session.id, "Your message")
print(response.content)

# Get conversation history
messages = client.messages.history(session.id)
for msg in messages:
    print(f"{msg.role}: {msg.content}")
```

### Stream Event Types

| Type | Description |
|------|-------------|
| `chunk` | Text chunk from the agent |
| `message_complete` | Full response complete |
| `tool_call_start` | Agent is calling a tool |
| `tool_call_end` | Tool execution finished |
| `error` | An error occurred |

## Error Handling

```python
from steerlly import Steerlly, AuthenticationError, RateLimitError, APIError

client = Steerlly(api_key="sk_live_xxx")

try:
    response = client.messages.send(session.id, "Hello")
except AuthenticationError:
    print("Invalid API key")
except RateLimitError as e:
    print(f"Rate limited. Retry after {e.retry_after} seconds")
except APIError as e:
    print(f"API error: {e.message} (HTTP {e.status_code})")
```

## Configuration

```python
client = Steerlly(
    api_key="sk_live_xxx",
    base_url="https://api.steerlly.com",  # Custom API URL
    timeout=30.0,                          # Request timeout in seconds
)
```

## License

MIT
