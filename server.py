import socket
import threading
import json

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5050
clients = {}  # conn: username

# Broadcast a message to all clients except the sender
def broadcast(message, sender_conn):
    for conn in clients:
        if conn != sender_conn:
            try:
                conn.send(message.encode())
            except:
                conn.close()
                del clients[conn]

# Handle each connected client
def handle_client(conn, addr):
    print(f"[+] New connection from {addr}")
    try:
        # First message should be the username
        data = conn.recv(1024).decode().strip()
        if not data:
            print(f"[ERROR] Empty data from {addr}")
            conn.close()
            return
        try:
            user_data = json.loads(data)
            username = user_data.get("username", "Unknown")
            clients[conn] = username
            print(f"[SERVER] Username: {username} connected")
            conn.send(json.dumps({"type": "info", "content": f"Welcome {username}!"}).encode())
        except json.JSONDecodeError:
            print(f"[ERROR] Invalid JSON from {addr}: {data}")
            conn.close()
            return

        # Listen for messages
        while True:
            msg = conn.recv(1024).decode().strip()
            if not msg:
                break
            try:
                msg_data = json.loads(msg)
            except json.JSONDecodeError:
                continue  # ignore invalid messages
            if msg_data.get("type") == "message":
                content = msg_data.get("content", "")
                print(f"[{username}] {content}")
                broadcast(json.dumps({"type": "message", "username": username, "content": content}), conn)

    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        print(f"[-] {clients.get(conn, 'Unknown')} disconnected")
        if conn in clients:
            del clients[conn]
        conn.close()

# Start the server
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((SERVER_HOST, SERVER_PORT))
    server.listen(5)
    print(f"[SERVER] Running on {SERVER_HOST}:{SERVER_PORT}")

    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    start_server()
