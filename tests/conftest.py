import pytest
import asyncio

@pytest.fixture(scope="session")
def event_loop():
    try:
        policy = asyncio.get_event_loop_policy()
        loop = policy.new_event_loop()
        yield loop
    finally:
        loop.close()