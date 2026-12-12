import json
import socket
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5000
BG, PANEL, PANEL2 = "#0b1220", "#111c2e", "#17243a"
ACCENT, TEXT, MUTED = "#5eead4", "#edf2f7", "#9aabc2"
GREEN, RED = "#34d399", "#fb7185"


class ChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RTCP/1 | Real-Time Chat")
        self.root.geometry("1000x720")
        self.root.minsize(760, 560)
        self.root.configure(bg=BG)
        self.sock = None
        self.username = ""
        self.connected = False
        self.closing = False
        self.send_lock = threading.Lock()
        self.build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
        self.root.after(250, self.ask_username)

    def build_ui(self):
        header = tk.Frame(self.root, bg=PANEL, padx=22, pady=16)
        header.pack(side="top", fill="x")
        tk.Label(header, text="●", fg=ACCENT, bg=PANEL,
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=(0, 10))
        title = tk.Frame(header, bg=PANEL)
        title.pack(side="left")
        tk.Label(title, text="RTCP/1", fg=TEXT, bg=PANEL,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(title, text="REAL-TIME CHAT PROTOCOL", fg=MUTED, bg=PANEL,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.status = tk.Label(header, text="● Connecting…", fg="#fbbf24", bg=PANEL,
                               font=("Segoe UI", 10, "bold"))
        self.status.pack(side="right")

        body = tk.Frame(self.root, bg=BG, padx=18, pady=18)
        body.pack(side="top", fill="both", expand=True)
        side = tk.Frame(body, bg=PANEL, width=205, padx=16, pady=18)
        side.pack(side="left", fill="y", padx=(0, 14))
        side.pack_propagate(False)
        tk.Label(side, text="YOUR SESSION", fg=MUTED, bg=PANEL,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.avatar = tk.Label(side, text="?", fg=BG, bg=ACCENT, width=3,
                               font=("Segoe UI", 18, "bold"), pady=8)
        self.avatar.pack(anchor="w", pady=(18, 10))
        self.name_label = tk.Label(side, text="Not connected", fg=TEXT, bg=PANEL,
                                   font=("Segoe UI", 12, "bold"), wraplength=165)
        self.name_label.pack(anchor="w")
        tk.Label(side, text="Group room", fg=ACCENT, bg=PANEL,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(28, 5))
        tk.Label(side, text="Messages are broadcast\nto everyone connected.",
                 fg=MUTED, bg=PANEL, justify="left", font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(side, text="NETWORK", fg=MUTED, bg=PANEL,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(30, 8))
        tk.Label(side, text=f"TCP • {SERVER_HOST}:{SERVER_PORT}",
                 fg=TEXT, bg=PANEL, font=("Consolas", 9)).pack(anchor="w")
        tk.Label(side, text="JSON packets • UTF-8", fg=MUTED, bg=PANEL,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(5, 0))

        chat = tk.Frame(body, bg=PANEL, padx=16, pady=14)
        chat.pack(side="left", fill="both", expand=True)
        top = tk.Frame(chat, bg=PANEL)
        top.pack(side="top", fill="x", pady=(0, 12))
        tk.Label(top, text="Group conversation", fg=TEXT, bg=PANEL,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Label(top, text="Messages appear live", fg=MUTED, bg=PANEL,
                 font=("Segoe UI", 9)).pack(side="right")

        # IMPORTANT: pack the composer at the bottom before the expanding text area.
        composer = tk.Frame(chat, bg=PANEL, pady=8)
        composer.pack(side="bottom", fill="x", pady=(12, 0))
        self.entry = tk.Entry(composer, bg=PANEL2, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 10))
        self.entry.insert(0, "Write a message…")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<Return>", self.send_message)
        self.send_btn = tk.Button(composer, text="Send  ➤", command=self.send_message,
                                  bg=ACCENT, fg="#06211e", activebackground="#99f6e4",
                                  relief="flat", padx=18, pady=10,
                                  font=("Segoe UI", 10, "bold"), cursor="hand2",
                                  state="disabled")
        self.send_btn.pack(side="right")

        self.messages = tk.Text(chat, bg=BG, fg=TEXT, insertbackground=TEXT,
                                relief="flat", wrap="word", padx=14, pady=12,
                                font=("Segoe UI", 10), state="disabled")
        self.messages.pack(side="top", fill="both", expand=True)
        self.messages.tag_configure("system", foreground=ACCENT)
        self.messages.tag_configure("meta", foreground=MUTED)
        self.messages.tag_configure("sender", foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        self.messages.tag_configure("body", foreground=TEXT)
        self.messages.tag_configure("mine", foreground="#c4b5fd", font=("Segoe UI", 10, "bold"))
        self.messages.tag_configure("error", foreground=RED)
        tk.Label(self.root, text="Educational prototype • TCP transport • RTCP/1 application-layer message format",
                 bg=BG, fg="#70819a", font=("Segoe UI", 8), pady=7).pack(side="bottom", fill="x")

    def clear_placeholder(self, _event=None):
        if self.entry.get() == "Write a message…":
            self.entry.delete(0, "end")

    def ask_username(self):
        name = simpledialog.askstring("Join RTCP/1", "Choose a username (1–20 characters):",
                                      parent=self.root)
        if name is None:
            self.root.destroy()
            return
        name = name.strip()
        if not name or len(name) > 20:
            messagebox.showerror("Invalid username", "Username must contain 1–20 characters.")
            self.root.after(100, self.ask_username)
            return
        self.username = name
        self.name_label.config(text=name)
        self.avatar.config(text=name[0].upper())
        threading.Thread(target=self.connect, daemon=True).start()

    def send_packet(self, packet):
        data = (json.dumps(packet, ensure_ascii=False) + "\n").encode("utf-8")
        with self.send_lock:
            self.sock.sendall(data)

    def connect(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((SERVER_HOST, SERVER_PORT))
            self.sock = sock
            self.send_packet({"version": 1, "type": "join", "username": self.username})
            self.connected = True
            self.root.after(0, self.set_connected, True)
            threading.Thread(target=self.receive_loop, daemon=True).start()
        except OSError as exc:
            self.root.after(0, self.connection_error, str(exc))

    def receive_loop(self):
        buffer = b""
        try:
            while not self.closing:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk
                while b"\n" in buffer:
                    raw, buffer = buffer.split(b"\n", 1)
                    if not raw.strip():
                        continue
                    try:
                        packet = json.loads(raw.decode("utf-8"))
                    except (UnicodeDecodeError, json.JSONDecodeError):
                        self.root.after(0, self.append_system, "Received malformed packet.", True)
                        continue
                    self.root.after(0, self.handle_packet, packet)
        except OSError:
            pass
        finally:
            self.connected = False
            if not self.closing:
                self.root.after(0, self.set_connected, False)

    def handle_packet(self, packet):
        kind = packet.get("type", "unknown")
        if kind in ("chat", "message"):
            username = packet.get("username", packet.get("from", "?"))
            timestamp = packet.get("timestamp", "")
            time_text = timestamp[11:19] if len(timestamp) >= 19 else timestamp
            self.messages.configure(state="normal")
            if time_text:
                self.messages.insert("end", f"{time_text}  ", "meta")
            self.messages.insert("end", f"{username}: ",
                                 "mine" if username == self.username else "sender")
            self.messages.insert("end", packet.get("message", packet.get("text", "")) + "\n", "body")
            self.messages.configure(state="disabled")
            self.messages.see("end")
        elif kind in ("system", "welcome"):
            self.append_system(packet.get("message", packet.get("text", "Connected.")))
        elif kind == "error":
            self.append_system("Error: " + packet.get("message", "Unknown error"), True)

    def append_system(self, message, error=False):
        self.messages.configure(state="normal")
        self.messages.insert("end", ("⚠ " if error else "• ") + message + "\n",
                             "error" if error else "system")
        self.messages.configure(state="disabled")
        self.messages.see("end")

    def set_connected(self, connected):
        self.status.config(text="● Connected" if connected else "● Disconnected",
                           fg=GREEN if connected else RED)
        self.send_btn.config(state="normal" if connected else "disabled")
        if connected:
            self.append_system("Connected to chat server.")

    def connection_error(self, error):
        self.set_connected(False)
        messagebox.showerror("Could not connect",
            f"Could not connect to {SERVER_HOST}:{SERVER_PORT}.\n\n"
            "Make sure server.py is running in VS Code, then restart this client.\n\n"
            f"Details: {error}")

    def send_message(self, _event=None):
        message = self.entry.get().strip()
        if not message or message == "Write a message…" or not self.connected:
            return
        if len(message) > 2000:
            messagebox.showwarning("Message too long", "Messages must be at most 2000 characters.")
            return
        try:
            self.send_packet({"version": 1, "type": "chat", "message": message})
            self.entry.delete(0, "end")
            self.entry.focus_set()
        except OSError:
            self.append_system("Message could not be sent; connection closed.", True)
            self.set_connected(False)

    def close_app(self):
        if self.closing:
            return
        self.closing = True
        try:
            if self.sock:
                try:
                    self.send_packet({"version": 1, "type": "quit"})
                except OSError:
                    pass
                self.sock.close()
        except OSError:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApp(root)
    root.mainloop()
