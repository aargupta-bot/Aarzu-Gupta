import socket
import json
from Crypto.PublicKey import RSA  # optional for E2EE placeholder
import threading

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 5050

def main():
    username = input("Enter your username: ")

    # Generate RSA keys (optional, placeholder for E2EE)
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()
    print(f"[KEY] Generated keys for {username}")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_HOST, SERVER_PORT))

    # Send username to server as JSON
    sock.send(json.dumps({"username": username}).encode())

    # Background thread to receive messages from server
    def receive_messages():
        while True:
            try:
                msg = sock.recv(1024).decode()
                if msg:
                    try:
                        data = json.loads(msg)
                        if data["type"] == "info":
                            print(f"[SERVER]: {data['content']}")
                        elif data["type"] == "message":
                            print(f"[{data['username']}]: {data['content']}")
                    except:
                        print(f"[RAW MESSAGE]: {msg}")
            except:
                break

    threading.Thread(target=receive_messages, daemon=True).start()

    # Send chat messages
    while True:
        msg = input()
        if msg.lower() == "quit":
            print("Exiting chat...")
            sock.close()
            break
        sock.send(json.dumps({"type": "message", "content": msg}).encode())

if __name__ == "__main__":
    main()
