from locust import HttpUser, task, between, events
import time
from datetime import datetime


class SSEStreamUser(HttpUser):
    """Simulates a user connecting to the SSE endpoint."""
    host = "http://localhost:8000"
    wait_time = between(1, 2)  # Wait 1-2 seconds between requests
    
    @task
    def stream_events(self):
        """Connect to the /events endpoint and consume the stream."""
        start_time = time.time()
        event_count = 0
        user_id = id(self) % 1000  # Simple user ID
        
        print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] User {user_id}: Connecting...")
        
        with self.client.get("/events", stream=True, catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Failed with status {response.status_code}")
                return
            
            print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] User {user_id}: Connected ✓")
            
            # Read the SSE stream
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith('data:'):
                        event_count += 1
                        
                    # Stop after receiving 'done' event
                    if '"ok": true' in decoded_line:
                        duration = time.time() - start_time
                        print(f"[{datetime.now().strftime('%H:%M:%S.%f')[:-3]}] "
                              f"User {user_id}: Completed in {duration:.2f}s ({event_count} events)")
                        response.success()
                        break
