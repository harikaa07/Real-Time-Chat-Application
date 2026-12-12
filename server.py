"""
Real-Time Chat Protocol - Server
Application-layer protocol: JSON messages, one JSON object per newline.
Transport: TCP. Each connected client is handled by a separate thread.
"""
import json
import socket
import threading
from datetime import datetime

HOST = "0.0.0.0"  # Listen on all network interfaces
PORT = 5000
MAX_LINE_BYTES = 16_384

clients = {}  # socket -> username
clients_lock = threading.Lock()


def timestamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def send_packet(sock, packet):
    """Encode one protocol packet as UTF-8 JSON terminated by newline."""
    data = (json.dumps(packet, ensure_ascii=False) + "\n").encode("utf-8")
    sock.sendall(data)


def broadcast(packet, exclude=None):
    """Send a packet to all connected clients except an optional socket."""
    with clients_lock:
        recipients = list(clients.keys())
    dead = []
    for client_sock in recipients:
        if client_sock is exclude:
            continue
        try:
            send_packet(client_sock, packet)
        except OSError:
            dead.append(client_sock)
    for client_sock in dead:
        remove_client(client_sock)


def remove_client(client_sock):
    with clients_lock:
        username = clients.pop(client_sock, None)
    try:
        client_sock.close()
    except OSError:
        pass
    if username:
        print(f"[-] {username} disconnected")
        broadcast({
            "version": 1,
            "type": "system",
            "timestamp": timestamp(),
            "message": f"{username} left the chat."
        })


def handle_client(client_sock, address):
    username = None
    buffer = b""
    print(f"[+] Connection from {address}")
    try:
        while True:
            chunk = client_sock.recv(4096)
            if not chunk:
                break
            buffer += chunk
            if len(buffer) > MAX_LINE_BYTES and b"\n" not in buffer:
                send_packet(client_sock, {
                    "version": 1, "type": "error",
                    "message": "Protocol frame too large."
                })
                break

            while b"\n" in buffer:
                raw_line, buffer = buffer.split(b"\n", 1)
                if not raw_line.strip():
                    continue
                try:
                    packet = json.loads(raw_line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    send_packet(client_sock, {
                        "version": 1, "type": "error",
                        "message": "Invalid JSON packet."
                    })
                    continue

                if not isinstance(packet, dict) or packet.get("version") != 1:
                    send_packet(client_sock, {
                        "version": 1, "type": "error",
                        "message": "Unsupported or invalid protocol version."
                    })
                    continue

                packet_type = packet.get("type")

                if packet_type == "join":
                    requested = str(packet.get("username", "")).strip()
                    if not requested or len(requested) > 20:
                        send_packet(client_sock, {
                            "version": 1, "type": "error",
                            "message": "Username must contain 1–20 characters."
                        })
                        continue
                    with clients_lock:
                        taken = requested.casefold() in {
                            name.casefold() for name in clients.values()
                        }
                        if not taken and username is None:
                            username = requested
                            clients[client_sock] = username
                    if taken:
                        send_packet(client_sock, {
                            "version": 1, "type": "error",
                            "message": "That username is already in use."
                        })
                        continue
                    if username:
                        send_packet(client_sock, {
                            "version": 1, "type": "welcome",
                            "timestamp": timestamp(),
                            "username": username,
                            "message": f"Welcome, {username}! Type /quit to leave."
                        })
                        print(f"[+] {username} joined")
                        broadcast({
                            "version": 1, "type": "system",
                            "timestamp": timestamp(),
                            "message": f"{username} joined the chat."
                        }, exclude=client_sock)

                elif packet_type == "chat":
                    if username is None:
                        send_packet(client_sock, {
                            "version": 1, "type": "error",
                            "message": "Send a join packet before chatting."
                        })
                        continue
                    message = str(packet.get("message", "")).strip()
                    if not message:
                        continue
                    if len(message) > 2000:
                        send_packet(client_sock, {
                            "version": 1, "type": "error",
                            "message": "Message must be at most 2000 characters."
                        })
                        continue
                    outgoing = {
                        "version": 1, "type": "chat",
                        "timestamp": timestamp(),
                        "username": username,
                        "message": message
                    }
                    print(f"[CHAT] {username}: {message}")
                    broadcast(outgoing)

                elif packet_type == "quit":
                    break
                else:
                    send_packet(client_sock, {
                        "version": 1, "type": "error",
                        "message": "Unknown packet type."
                    })
    except (ConnectionResetError, OSError):
        pass
    finally:
        remove_client(client_sock)


def main():
    print("=" * 52)
    print(" REAL-TIME CHAT PROTOCOL SERVER")
    print(f" Listening on {HOST}:{PORT}")
    print(" Press Ctrl+C to stop the server.")
    print("=" * 52)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, PORT))
        server.listen(20)
        while True:
            client_sock, address = server.accept()
            thread = threading.Thread(
                target=handle_client, args=(client_sock, address), daemon=True
            )
            thread.start()
    except KeyboardInterrupt:
        print("\nServer shutting down.")
    finally:
        server.close()
        with clients_lock:
            active = list(clients.keys())
        for client_sock in active:
            try:
                client_sock.close()
            except OSError:
                pass


if __name__ == "__main__":
    main()
