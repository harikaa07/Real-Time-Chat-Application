# Real-Time Chat Application Using a Custom Application Protocol

A real-time group chat application developed using Python, demonstrating TCP socket programming and client-server communication.

## Project Overview

This project implements a real-time group chat system in which multiple clients can connect to a central server and exchange messages.

It demonstrates how networking concepts can be applied to build a practical communication application using Python.

## Features

- Real-time group messaging
- Multiple client connections
- TCP-based client-server communication
- JSON-based message exchange
- Multithreading for handling communication
- Graphical user interface using Tkinter
- Username-based participation

## Technologies Used

- **Python** – Application development
- **TCP Sockets** – Network communication
- **JSON** – Structured message exchange
- **Threading** – Concurrent communication handling
- **Tkinter** – Graphical user interface

## Project Structure

```text
Real-Time-Chat-Application/
│
├── server.py
├── client.py
├── client_gui_fixed.py
└── README.md
```

## System Architecture

The application follows a client-server architecture.

1. The server listens for incoming client connections.
2. Clients connect to the server using TCP sockets.
3. Messages are exchanged using JSON-formatted data.
4. The server handles connected clients and distributes group messages.
5. The graphical client provides an interface for users to send and receive messages.

## How to Run the Project

### Prerequisites

- Python 3 installed on your computer.
- Basic knowledge of running Python programs.

### Step 1: Clone the Repository

```bash
git clone https://github.com/harikaa07/Real-Time-Chat-Application.git
```

### Step 2: Open the Project Folder

```bash
cd Real-Time-Chat-Application
```

### Step 3: Start the Server

Open a terminal and execute:

```bash
python server.py
```

### Step 4: Start the GUI Client

Open another terminal in the same project folder and execute:

```bash
python client_gui_fixed.py
```

You can launch multiple clients to test group communication.

**Note:** The default local connection is intended for testing on the same computer. For communication across different computers, configure the client to connect to the server computer's network IP address.

## Learning Outcomes

Through this project, we gained practical experience with:

- TCP socket programming
- Client-server architecture
- Network communication
- JSON-based data exchange
- Multithreading
- GUI application development

## Future Enhancements

- Private messaging between users
- User authentication
- File sharing
- Message encryption
- Improved user interface

## Contributors

Developed as a group project as part of the Computer Networks coursework.

## 👥 Team Members

1. **Harika Kumma**
2. **Eswar Pakkurthi**

## License

This project is available for educational and learning purposes.

## 📸 Project Screenshots

### 1. Main Chat Interface
![Main Chat Interface](./03-chat-interface.png)

### 2. Group Chat – Message Exchange
![Group Chat](./01-group-chat.png)

### 3. Server Terminal
![Server Terminal](./02-server-terminal.png)
