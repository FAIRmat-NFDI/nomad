# SPDX-FileCopyrightText: The NOMAD Authors <support@nomad-lab.eu>
#
# SPDX-License-Identifier: Apache-2.0

import contextlib
import threading
from contextvars import copy_context

from temporalio import activity


@contextlib.contextmanager
def activity_heartbeat(delay: float):
    """
    A context manager that sends temporal heartbeats in a background thread.

    This is used to wrap long-running, synchronous code blocks that are executed
    within a temporal activity. It prevents the activity from timing out by
    periodically sending heartbeats to the temporal server while the main thread
    is busy.

    The heartbeating stops automatically when the context is exited.

    Args:
        delay (float): The time in seconds between heartbeat calls. This should
            be set to a value less than the temporal activity's heartbeat
            timeout.
    """

    stop_event = threading.Event()
    # Copy context to preserve Temporal activity context vars in the new thread
    ctx = copy_context()

    def _heartbeat_loop():
        elapsed = 0
        # Check every 1s for responsiveness
        check_interval = 1
        while not stop_event.is_set():
            if elapsed >= delay:
                if activity.in_activity():
                    activity.heartbeat()
                elapsed = 0

            if stop_event.wait(timeout=check_interval):
                break
            elapsed += check_interval

    heartbeat_thread = threading.Thread(
        target=lambda: ctx.run(_heartbeat_loop), daemon=True
    )
    heartbeat_thread.start()

    try:
        yield
    finally:
        stop_event.set()
        heartbeat_thread.join(timeout=delay + 1)
