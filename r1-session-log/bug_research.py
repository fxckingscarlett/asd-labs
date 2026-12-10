# stack basic model #freepotato
from test import *
import time
import sys


def main():
    stack = list()  #stack realization
    if_login = 0 #0 - user's logout, 1 - user's login btw
    number_of_line = 0 #counter for printing line's number (for output file)

    order_violation = "order_violation" #try to delete not the last element

    logout_without_login = "logout_without_login" #read the value...

    bad_event = "bad_event"  #not login and not logout or bad nickname(?)

    session_not_closed = "session_not_closed"  #stack has unclosed session
    session_counter = 0 #All errors were done, so, we have counters for statistic and text errors to output (only for tests in process)

    good_sessions = 0 #counter for good sessions

    params = sys.argv[1:] #first param ([0]) - input file, second ([1]) - output file

    if len(params) < 2:  #safe launch: we need both input and output paths
        print("usage: freepotato.py <input_file> <output_file>", file=sys.stderr)
        return 1

    with open(f"{params[0]}", 'r', encoding='utf-8') as file, open(f"{params[1]}", 'w', encoding='utf-8') as f:
        start = time.perf_counter()
        for session in file:
            session = session.strip().split()
            number_of_line += 1

            if len(session) != 0:
                if 'LOGIN' in session and len(session) == 2:
                    if_login = 1
                    adding(stack, [session[-1], if_login, number_of_line])  # push session back to our stack w\ my func (its realization in test.py)

                if 'LOGOUT' in session and len(session) == 2:
                    if session[-1] not in [stack[i][0] for i in range(len(stack))]:  # checking for logout without login (stack would be empty)
                        print("ERROR", number_of_line, logout_without_login, file=f)  # there I worked not in stack rules, but it works...

                    if len(stack) > 0:  # validation
                        if stack[-1][0] in session:  # end of session, deletion of last element in stack
                            if_login = 0
                            stack = popit(stack)  # deleting w\ my func (its realization also in test.py)
                            good_sessions += 1

                        if session[-1] in [stack[i][0] for i in range(0, len(stack))]:  # tried to delete not the last element
                            print("ERROR", number_of_line, order_violation, file=f)

                if (('LOGIN' not in session) and ('LOGOUT' not in session)) or ('LOGIN' in session and len(session) != 2) or (
                        'LOGOUT' in session and len(session) != 2) and (len(session) >= 0):  # empty or bad strings
                    print("ERROR", number_of_line, bad_event, file=f)

        if len(stack) != 0:
            for s in stack:
                print("ERROR", s[2], session_not_closed, file=f)  # s[2] — номер строки LOGIN
                session_counter += 1

        print("SESSIONS", good_sessions, file=f)


    elapsed = time.perf_counter() - start
    print(f"Время выполнения: {elapsed:.4f} сек")
    return 0


if __name__ == "__main__":
    sys.exit(main())