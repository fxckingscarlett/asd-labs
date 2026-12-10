# stack hard model #freepotato
import time
import sys


def adding(first_arr, element):
    first_arr.insert(len(first_arr), element)
    return first_arr


def popit(first_arr):
    if len(first_arr) == 0:
        return None
    top = first_arr[-1]
    del first_arr[-1]
    return top


def detect_mode(path):
    #testing file opener for detecting dialect (2 or 3 tokens per event)
    has_time = None  #none - not defined, false - base dialect, true - timestamps dialect

    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            tokens = line.strip().split()
            if not tokens:
                continue

            log = tokens[0]
            if log not in ('LOGIN', 'LOGOUT'):
                continue

            if len(tokens) not in (2, 3):
                continue

            if has_time is None:
                has_time = (len(tokens) == 3)
                break

    if has_time == None:
        has_time = False
    return has_time


def detect_model(path, has_time):
    #testing file opener for detecting session model (base nested or cross overlap)
    #cross if >= 2 crosses (LOGOUT not on top, but name in)
    has_time = 0
    if has_time:
        event_len = 3 
    else:
        event_len =2
    test = []  #fake stack
    cross_hits = 0

    with open(path, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            tokens = line.strip().split()
            if not tokens:
                continue

            log = tokens[0]
            if log not in ('LOGIN', 'LOGOUT'):
                continue
            if len(tokens) != event_len:
                continue

            name = tokens[1]
            if log == 'LOGIN':
                adding(test, name)
            else:  #LOGOUT
                if not test:
                    continue
                if test[-1] == name:
                    popit(test)
                elif name in test:
                    cross_hits += 1
                    if cross_hits >= 2:
                        return "cross"

    return "base"


def main():
    params = sys.argv[1:]  #first param ([0]) - input file, second ([1]) - output file

    if len(params) < 2:  #safe launch: we need both input and output inputs
        print("usage: hard_ver.py <input_file> <output_file>", file=sys.stderr)
        return 1

    #searching of dialect, then - model
    has_time = detect_mode(params[0])

    #in timestamps always cross
    if has_time:
        model = "cross"
    else:
        model = detect_model(params[0], has_time)

    by_user = {}     #dict of stacks for cross model
    base_stack = []  #base model

    if_login = 0  #0 - user's logout, 1 - user's login btw
    number_of_line = 0  #counter for printing line's number (for output file)

    logout_without_login = "logout_without_login"  #read the value...
    bad_event = "bad_event"  #not login and not logout
    order_violation = "order_violation"  #LOGOUT close not the last session (base model)
    session_not_closed = "session_not_closed"  #stack has unclosed session

    active_counter = 0
    peak_sessions = 0
    peak_line = 0
    total_duration = 0        #sum of successful sessions
    closed_sessions = 0       #mid closed sessions

    good_sessions = 0  #counter for good sessions

    with open(f"{params[0]}", 'r', encoding='utf-8', errors='replace') as file, open(f"{params[1]}", 'w', encoding='utf-8', errors='replace'    ) as f:
        start = time.perf_counter()

        if has_time:
            event_len = 3
        else:
            event_len = 2

        for session in file:
            session = session.strip().split()  #here session is <LOG(in/out) name (timer)>
            number_of_line += 1

            if len(session) == 0:
                continue

            #LOGIN x time
            if session[0] == 'LOGIN' and len(session) == event_len:
                if has_time:
                    if not session[2].isdigit():
                        print("ERROR", number_of_line, bad_event, file=f)
                        continue
                    time_value = int(session[2])
                else:
                    time_value = 0

                if_login = 1
                record = [session[1], if_login, time_value, number_of_line]

                if model == "cross":
                    user_stack = by_user.setdefault(session[1], [])  #personal stack
                    adding(user_stack, record)
                else:
                    adding(base_stack, record)  #stack

                active_counter += 1
                if active_counter > peak_sessions:
                    peak_sessions = active_counter
                    peak_line = number_of_line
                continue

            #LOGOUT x time
            if session[0] == 'LOGOUT' and len(session) == event_len:
                if has_time:
                    if not session[2].isdigit():
                        print("ERROR", number_of_line, bad_event, file=f)
                        continue

                if model == "cross":
                    user_stack = by_user.get(session[1])
                    if not user_stack:
                        print("ERROR", number_of_line, logout_without_login, file=f)
                        continue
                    top = popit(user_stack)  #top of its stack
                    if not user_stack:
                        del by_user[session[1]]  #clean empty stack
                else:
                    if not base_stack:
                        print("ERROR", number_of_line, logout_without_login, file=f)
                        continue
                    if base_stack[-1][0] != session[1]:
                        #not that top
                        print("ERROR", number_of_line, order_violation, file=f)
                        continue
                    top = popit(base_stack)

                good_sessions += 1
                closed_sessions += 1
                active_counter -= 1
                if has_time:
                    total_duration += int(session[2]) - top[2]
                continue

            print("ERROR", number_of_line, bad_event, file=f)

        #end of file: unclosed sessions
        if model == "cross":
            for st in by_user.values():
                for s in st:
                    if s[1] == 1:
                        print("ERROR", s[3], session_not_closed, file=f)
        else:
            for s in base_stack:
                if s[1] == 1:
                    print("ERROR", s[3], session_not_closed, file=f)

        print("SESSIONS", good_sessions, file=f)

        #stat for timestamps dialect
        if has_time:
            #sys.stdout.write("PEAK", peak_sessions, peak_line)
            if closed_sessions > 0:
                avg = total_duration / closed_sessions
                #sys.stdout.write("AVG_DURATION", td)
            #else:
               # sys.stdout.write("AVG_DURATION undefined")

    elapsed = time.perf_counter() - start
    print(f"Время выполнения: {elapsed:.4f} сек")
    return 0


if __name__ == "__main__":
    sys.exit(main())