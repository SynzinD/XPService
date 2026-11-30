# Experience Point Service

This microservice uses ZeroMQ REQ/REP and JSON for the Character Tracker project.

## Setup and testing

Install dependencies: `python -m pip install -r requirements.txt`.

Run `python xp_service.py` in one terminal. In another terminal run `python test_xp_service.py`. Stop the service with Ctrl+C.

## Communication contract

Connect to `tcp://127.0.0.1:5556` using a ZeroMQ REQ socket. Send one JSON request and receive one JSON reply before sending another request.

Add: `{"action":"add","current_xp":100,"earned_xp":50}` returns `{"status":"success","new_xp":150}`. Check: `{"action":"check","current_xp":100,"required_xp":200}` returns `{"status":"success","can_level_up":false,"xp_needed":100}`. XP is nonnegative integer; threshold is positive. Zero earned XP is allowed. No automatic level-up or XP reset.

Errors return `{"status":"error","message":"description of problem"}`.

## Example client

```python
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.setsockopt(zmq.RCVTIMEO, 2000)
socket.setsockopt(zmq.SNDTIMEO, 2000)
try:
    socket.connect("tcp://127.0.0.1:5556")
    socket.send_json({'action': 'add', 'current_xp': 100, 'earned_xp': 50})
    print(socket.recv_json())
finally:
    socket.close(0)
    context.term()
```

The main program owns character data. Only save successful results. The service does not modify character files.
