
import socket
import sys
import threading
import itertools
import time


# =====================================
# 1. CLIENT CONFIGURATION
# =====================================

HOST = "127.0.0.1"
PORT = 9999

client_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)


# =====================================
# 2. SPINNER
# =====================================

def spinner(stop_event):

    symbols = itertools.cycle(["|", "/", "-", "\\"])

    while not stop_event.is_set():

        sys.stdout.write(
            f"\rEstrella is thinking {next(symbols)}"
        )

        sys.stdout.flush()
        time.sleep(0.1)

    sys.stdout.write("\r" + " " * 40 + "\r")
    sys.stdout.flush()


# =====================================
# 3. TCP MESSAGE HANDLING
# =====================================

buffer = bytearray()


def receive_message():

    while b"\n" not in buffer:

        data = client_socket.recv(4096)

        if not data:
            return None

        buffer.extend(data)

    message, _, remaining = buffer.partition(b"\n")

    buffer.clear()
    buffer.extend(remaining)

    return message.decode("utf-8")


# =====================================
# 4. CONNECTION
# =====================================

try:

    try:

        client_socket.connect((HOST, PORT))

    except ConnectionRefusedError:

        print(
            f"ERREUR: Connexion refusée. "
            f"Le serveur {HOST}:{PORT} est-il lancé ?"
        )

        raise SystemExit


    print("Connected with Im7")

    # Receive welcome message
    response = receive_message()

    if response is None:
        print("The server closed the connection.")
        raise SystemExit

    parts = response.split("|", 1)

    if len(parts) == 2:
        print(f"Server: {parts[1]}")


    # =====================================
    # 5. CHAT LOOP
    # =====================================

    while True:

        question = input("\nYou: ").strip()

        if not question:
            continue

        # Send message using newline delimiter
        client_socket.sendall(
            (question + "\n").encode("utf-8")
        )

        if question.lower() == "exit":

            print("You left the conversation.")
            break


        # =====================================
        # 6. WAITING SPINNER
        # =====================================

        stop_spinner = threading.Event()

        spinner_thread = threading.Thread(
            target=spinner,
            args=(stop_spinner,)
        )

        spinner_thread.start()

        try:

            response = receive_message()

        finally:

            stop_spinner.set()
            spinner_thread.join()


        if response is None:

            print("The server closed the connection.")
            break


        # =====================================
        # 7. RESPONSE HANDLING
        # =====================================

        parts = response.split("|", 1)

        if len(parts) != 2:

            print(f"Unknown response: {response}")
            continue

        status, message = parts

        # Restore newlines escaped by the server
        message = message.replace("\\n", "\n")

        if status == "INFO":

            print(f"\n Estrella: {message}")

        elif status == "ERR":

            print(f"\nServer Error: {message}")

        else:

            print(f"\nUnknown status: {response}")


# =====================================
# 8. EXCEPTIONS
# =====================================

except (ConnectionResetError, BrokenPipeError):

    print("\nERROR: Connection lost.")

except KeyboardInterrupt:

    print("\nInterrupted by user.")

except Exception as error:

    print(f"\nUnexpected error: {error}")


# =====================================
# 9. CLEANUP
# =====================================

finally:

    print("\nClosing client socket.")
    client_socket.close()
