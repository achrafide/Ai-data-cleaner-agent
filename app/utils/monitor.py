# app/utils/monitor.py

import time
from threading import Event

class Monitor:
    def __init__(self, max_errors=3):
        self.error_count = 0
        self.max_errors = max_errors
        self.infinite_loop_detected = False
        self.stop_event = Event()
    
    def increment_errors(self):
        """
        Increment error counter when something fails.
        """
        self.error_count += 1
        print(f"[MONITOR] Error count increased: {self.error_count}")

    def should_stop(self):
        """
        Decide if execution should stop.
        """
        if self.error_count >= self.max_errors:
            print("[MONITOR] Too many errors. Stopping execution.")
            return True
        
        if self.infinite_loop_detected:
            print("[MONITOR] Infinite loop detected. Stopping execution.")
            return True

        return False

    def start_monitoring(self):
        """
        Optional background monitoring (not required for your loop)
        """
        print("Monitor started...")
        while not self.stop_event.is_set():
            self.check_errors()
            self.detect_infinite_loops()
            time.sleep(1)
        print("Monitor stopped.")

    def check_errors(self):
        if self.error_count > 0:
            print(f"[MONITOR] Errors detected: {self.error_count}")

    def detect_infinite_loops(self):
        """
        Placeholder for advanced loop detection
        """
        pass

    def stop_unsafe_execution(self):
        print("[MONITOR] Unsafe execution detected. Stopping...")
        self.stop_event.set()

    def reset_monitor(self):
        self.error_count = 0
        self.infinite_loop_detected = False
        self.stop_event.clear()