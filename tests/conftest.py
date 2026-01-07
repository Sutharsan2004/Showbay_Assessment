import pytest
import asyncio

# This fixture forces the test session to use ONE event loop.
# This prevents the "NoneType object has no attribute send" error 
# by ensuring the DB engine doesn't get detached.
@pytest.fixture(scope="session")
def event_loop():
    try:
        policy = asyncio.get_event_loop_policy()
        loop = policy.new_event_loop()
        yield loop
    finally:
        loop.close()