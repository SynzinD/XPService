"""Experience Point Service: receive JSON requests and return JSON responses."""

import zmq


ADDRESS = "tcp://127.0.0.1:5556"


def error(message):
    return {"status": "error", "message": message}


def add_xp(current_xp: object, earned_xp: object):
    # Make sure both XP values are integers.
    if type(current_xp) is not int or type(earned_xp) is not int:
        return error("XP values must be nonnegative whole numbers.")

    # Make sure neither XP value is negative.
    if current_xp < 0 or earned_xp < 0:
        return error("XP values must be nonnegative whole numbers.")

    return {"status": "success", "new_xp": current_xp + earned_xp}


def check_level(current_xp: object, required_xp: object):
    # Make sure both XP values are integers.
    if type(current_xp) is not int or type(required_xp) is not int:
        return error("Current XP must be nonnegative and required XP positive.")

    # Make sure the XP values are within the allowed range.
    if current_xp < 0 or required_xp <= 0:
        return error("Current XP must be nonnegative and required XP positive.")

    # Determine whether the character can level up.
    return {
        "status": "success",
        "can_level_up": current_xp >= required_xp,
        "xp_needed": max(0, required_xp - current_xp),
    }


def process_request(request):
    if not isinstance(request, dict):
        return error("Expected a JSON object.")
    action = request.get("action")
    current_xp = request.get("current_xp")
    if action == "add":
        return add_xp(current_xp, request.get("earned_xp"))
    if action == "check":
        return check_level(current_xp, request.get("required_xp"))
    return error("Unknown action.")


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    try:
        socket.bind(ADDRESS)
        print("Experience Point Service running at", ADDRESS)
        while True:
            try:
                request = socket.recv_json()
            except (ValueError, UnicodeError):
                response = error("Invalid JSON request.")
            else:
                response = process_request(request)
            socket.send_json(response)
    except KeyboardInterrupt:
        print("Service stopped.")
    finally:
        socket.close(0)
        context.term()


if __name__ == "__main__":
    main()
