# -*- coding: utf-8 -*-
"""
Spyder Editor

This is a temporary script file.
"""
import socket
import threading

# Configuration
HOST = '127.0.0.1'
PORT = 65432

# Data structures to keep track of connections
clients = {}      # {username: socket_object}
active_chats = {} # {socket_a: socket_b}

def handle_client(client_socket, address):
    """Manages the lifecycle of a single client connection."""
    username = None
    try:
        # 1. Identity Phase: Get the username
        username = client_socket.recv(1024).decode('utf-8')
        if not username: return
        clients[username] = client_socket
        print(f"[LOG] {username} connected from {address}")

        # 2. Setup Phase: Ask who they want to talk to
        client_socket.send("ENTER_TARGET_NAME".encode('utf-8'))
        target_name = client_socket.recv(1024).decode('utf-8')

        if target_name in clients:
            target_socket = clients[target_name]
            # Create a bidirectional link in the dictionary
            active_chats[client_socket] = target_socket
            active_chats[target_socket] = client_socket
            
            client_socket.send(f"[SYSTEM] Connected to {target_name}".encode('utf-8'))
            target_socket.send(f"[SYSTEM] {username} joined the chat".encode('utf-8'))
        else:
            client_socket.send("ERROR: User not found".encode('utf-8'))
            return

        # 3. Communication Phase: Relay messages between the two clients
        while True:
            data = client_socket.recv(1024)
            if not data: break
            
            if client_socket in active_chats:
                active_chats[client_socket].send(data)

    except Exception as e:
        print(f"[ERROR] Connection lost with {username}: {e}")
    finally:
        # Cleanup when client leaves
        if username in clients: del clients[username]
        if client_socket in active_chats:
            partner = active_chats[client_socket]
            try:
                partner.send(f"[SYSTEM] {username} disconnected.".encode('utf-8'))
                del active_chats[partner]
            except: pass
            del active_chats[client_socket]
        client_socket.close()

def main():
    """Starts the TCP server."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5) # Support up to 5 queued connections
    print(f"[SERVER STARTED] Listening on {HOST}:{PORT}...")
    
    while True:
        conn, addr = server.accept()
        # Multi-threading allows handling multiple clients at once
        thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        thread.start()

if __name__ == "__main__":
    main()
