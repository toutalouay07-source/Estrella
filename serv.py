
import socket
import uuid

from agent import ask_agent


# =====================================
# 1. SERVER CONFIGURATION
# =====================================

HOST = "127.0.0.1"
PORT = 9999

serveur_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

serveur_socket.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)


# =====================================
# 2. MESSAGE HANDLING
# =====================================

def receive_message(client_socket, buffer):
    """
    Receives one complete message.
    TCP uses a stream, so we use newline as delimiter.
    """

    while b"\n" not in buffer:

        data = client_socket.recv(4096)

        if not data:
            return None

        buffer.extend(data)

    message, _, remaining = buffer.partition(b"\n")

    buffer.clear()
    buffer.extend(remaining)

    return message.decode("utf-8").strip()


def send_message(client_socket, status, message):
    """
    Sends a protocol message to the client.
    Newlines in the response are escaped to preserve framing.
    """

    safe_message = str(message).replace("\r", "").replace("\n", "\\n")

    response = f"{status}|{safe_message}\n"

    client_socket.sendall(response.encode("utf-8"))


# =====================================
# 3. SERVER START
# =====================================

try:

    serveur_socket.bind((HOST, PORT))
    serveur_socket.listen(5)

    print("[Serveur]: Agent im7 is listening...")


    # =====================================
    # 4. CLIENT CONNECTION LOOP
    # =====================================

    while True:

        client_socket, address = serveur_socket.accept()

        print(f"\n[Nouvelle Connexion] Client {address} connecté.")

        # Unique memory ID for this client connection.
        thread_id = str(uuid.uuid4())

        # TCP receive buffer.
        buffer = bytearray()

        try:

            # Welcome message
            send_message(
                client_socket,
                "INFO",
                "Hi! I'm Estrella. How can I help you?"
            )


            # =====================================
            # 5. DISCUSSION LOOP
            # =====================================

            while True:

                try:

                    message = receive_message(
                        client_socket,
                        buffer
                    )

                    if message is None:
                        print(f"[Déconnexion] Client {address}")
                        break

                    if not message:
                        continue

                    print(f"[Client {address}] {message}")

                    # Exit command
                    if message.lower() == "exit":
                        print(f"[Info] Client {address} requested exit.")
                        break


                    # =====================================
                    # 6. LANGGRAPH AGENT
                    # =====================================

                    print("[Estrella] Thinking...")

                    try:

                        response = ask_agent(
                            user_message=message,
                            thread_id=thread_id
                        )

                        send_message(
                            client_socket,
                            "INFO",
                            response
                        )

                        print("[Estrella] Response sent.")

                    except Exception as error:

                        print(f"[Agent Error] {error}")

                        send_message(
                            client_socket,
                            "ERR",
                            "The AI agent encountered an error."
                        )


                except (ConnectionResetError, BrokenPipeError):

                    print(f"[Erreur] Connexion perdue avec {address}.")
                    break

                except UnicodeDecodeError:

                    send_message(
                        client_socket,
                        "ERR",
                        "Invalid UTF-8 encoding."
                    )


        finally:

            print(f"[Nettoyage] Fermeture de {address}.")
            client_socket.close()


except KeyboardInterrupt:

    print("\n[Serveur] Arrêt demandé par Ctrl+C.")


except Exception as error:

    print(f"\n[Erreur Fatale] {error}")


finally:

    print("[Serveur] Fermeture du socket principal.")
    serveur_socket.close()
