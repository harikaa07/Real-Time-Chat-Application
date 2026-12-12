"""
Real-Time Chat Protocol - Terminal Client
Run one copy per user/terminal.
"""
import json
import socket
import threading
from datetime import datetime

SERVER_HOST = "127.0.0.1"  # Change to server computer's LAN IP for other devices
SERVER_PORT = 5000


def send_packet(sock, packet):
    data = (json.dumps(packet, ensure_ascii=False) + "\n").encode("utf-8")
    sock.sendall(data)


def receive_messages(sock, stop_event):
    buffer = b""
    while not stop_event.is_set():
        try:
            chunk = sock.recv(4096)
            if not chunk:
                print("\n[Connection closed by server]")
                stop_event.set()
                break
            buffer += chunk
            while b"\n" in buffer:
                raw_line, buffer = buffer.split(b"\n", 1)
                if not raw_line.strip():
                    continue
                try:
                    packet = json.loads(raw_line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    print("\n[Received malformed packet]")
                    continue
                kind = packet.get("type", "unknown")
                time_text = packet.get("timestamp", "")
                if kind == "chat":
                    print(f"\n[{time_text}] {packet.get('username', '?')}: "
                          f"{packet.get('message', '')}")
                elif kind == "system":
                    print(f"\n*** {packet.get('message', '')} ***")
                elif kind == "welcome":
                    print(f"\n{packet.get('message', '')}")
                elif kind == "error":
                    print(f"\n[ERROR] {packet.get('message', 'Unknown error')}")
                print("> ", end="", flush=True)
        except OSError:
            stop_event.set()
            break


def main():
    username = input("Choose a username (1–20 characters): ").strip()
    if not username or len(username) > 20:
        print("Username must contain 1–20 characters.")
        return

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((SERVER_HOST, SERVER_PORT))
    except OSError as exc:
        print(f"Could not connect to {SERVER_HOST}:{SERVER_PORT}: {exc}")
        print("Make sure server.py is running and SERVER_HOST is correct.")
        return

    stop_event = threading.Event()
    try:
        send_packet(sock, {
            "version": 1, "type": "join", "username": username
        })
        listener = threading.Thread(
            target=receive_messages, args=(sock, stop_event), daemon=True
        )
        listener.start()
        print("Connected. Type a message and press Enter. Type /quit to exit.")
        while not stop_event.is_set():
            try:
                message = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                message = "/quit"
            if message.lower() == "/quit":
                try:
                    send_packet(sock, {"version": 1, "type": "quit"})
                except OSError:
                    pass
                stop_event.set()
                break
            if message:
                try:
                    send_packet(sock, {
                        "version": 1, "type": "chat", "message": message
                    })
                except OSError:
                    print("Message could not be sent; connection may be closed.")
                    stop_event.set()
                    break
    finally:
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        sock.close()
        print("Disconnected.")


if __name__ == "__main__":
    main()
