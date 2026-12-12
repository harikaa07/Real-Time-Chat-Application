# Real-Time Chat Application Using a Custom Application-Layer Protocol

## Requirements
- Python 3.9 or newer
- No third-party packages required
- Two or more terminal windows for client testing

## Files
- `server.py` — accepts clients, validates protocol packets, and broadcasts messages.
- `client.py` — connects to the server, sends chat messages, and displays incoming messages.
- `Project_Report.docx` — editable report for submission.

## Run on one computer
1. Extract the project folder.
2. Open a terminal in the folder and run: `python server.py`
3. Open another terminal and run: `python client.py`
4. Open a third terminal and run `python client.py` again.
5. Enter different usernames and exchange messages.
6. Type `/quit` in a client to leave. Press Ctrl+C in the server terminal to stop it.

If `python` does not work on Windows, try `py server.py` and `py client.py`.

## Run on two computers on the same Wi-Fi/LAN
1. Start `server.py` on the host computer.
2. Find the host computer's private IPv4 address (`ipconfig` on Windows; `ip addr` on Linux).
3. In `client.py`, change `SERVER_HOST = "127.0.0.1"` to the host computer's private IPv4 address.
4. Allow Python or TCP port 5000 through the host computer's firewall if prompted.
5. Run the client on the other computer. Both computers must be on a network that permits device-to-device connections.

Do not expose this demo server directly to the public internet. It does not provide encryption or authentication.

## Protocol specification (RTCP/1)
This is a student-designed protocol for this project, not an existing Internet standard.
- Transport: TCP over IPv4.
- Encoding: UTF-8.
- Framing: one JSON object per line, terminated by `\n`.
- Every packet includes `version: 1` and a `type` field.
- Packet types:
  - `join`: client requests a username (`username`)
  - `welcome`: server confirms join (`username`, `message`, optional `timestamp`)
  - `chat`: client sends `message`; server broadcasts `username`, `message`, `timestamp`
  - `system`: server broadcasts join/leave notification (`message`, `timestamp`)
  - `error`: server reports invalid request (`message`)
  - `quit`: client requests disconnect
- Username limit: 1–20 characters. Chat message limit: 2,000 characters.
- TCP delivers a byte stream, not individual application messages; newline framing separates the JSON packets.

## Troubleshooting
- `Connection refused`: start the server first and confirm host/port.
- `Address already in use`: stop any previous server or change the port in both files.
- Other devices cannot connect: confirm both devices share the same LAN, use the server's LAN IP, and check firewall settings.
- Duplicate username: choose another username.
