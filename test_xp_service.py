"""Run against the service in a separate terminal."""

import zmq

from xp_service import ADDRESS


TEST_CASES = [('Add XP',
  {'action': 'add', 'current_xp': 100, 'earned_xp': 50},
  {'status': 'success', 'new_xp': 150}),
 ('Zero earned',
  {'action': 'add', 'current_xp': 100, 'earned_xp': 0},
  {'status': 'success', 'new_xp': 100}),
 ('Below threshold',
  {'action': 'check', 'current_xp': 100, 'required_xp': 200},
  {'status': 'success', 'can_level_up': False, 'xp_needed': 100}),
 ('Exact threshold',
  {'action': 'check', 'current_xp': 200, 'required_xp': 200},
  {'status': 'success', 'can_level_up': True, 'xp_needed': 0}),
 ('Above threshold',
  {'action': 'check', 'current_xp': 250, 'required_xp': 200},
  {'status': 'success', 'can_level_up': True, 'xp_needed': 0}),
 ('Missing', {'action': 'add'}, {'status': 'error'}),
 ('Negative',
  {'action': 'add', 'current_xp': 0, 'earned_xp': -1},
  {'status': 'error'}),
 ('Decimal',
  {'action': 'add', 'current_xp': 1.5, 'earned_xp': 1},
  {'status': 'error'}),
 ('Boolean',
  {'action': 'add', 'current_xp': True, 'earned_xp': 1},
  {'status': 'error'}),
 ('Invalid threshold',
  {'action': 'check', 'current_xp': 0, 'required_xp': 0},
  {'status': 'error'}),
 ('Unknown action', {'action': 'other'}, {'status': 'error'}),
 ('Non-object request', [], {'status': 'error'})]

def run_test(context, name, request, expected):
    socket = context.socket(zmq.REQ)
    socket.setsockopt(zmq.RCVTIMEO, 2000)
    socket.setsockopt(zmq.SNDTIMEO, 2000)
    try:
        socket.connect(ADDRESS)
        socket.send_json(request)
        response = socket.recv_json()
        passed = all(response.get(key) == value for key, value in expected.items())
        if expected["status"] == "error":
            passed = passed and bool(response.get("message"))
        print(name, "PASS" if passed else "FAIL", response)
        return passed
    except zmq.ZMQError as error:
        print(name, "FAIL", error)
        return False
    finally:
        socket.close(0)


def main():
    context = zmq.Context()
    try:
        passed = sum(run_test(context, *case) for case in TEST_CASES)
    finally:
        context.term()
    print(f"Passed: {passed}/{len(TEST_CASES)}")
    return passed == len(TEST_CASES)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
