import socket
import threading
import json
import os
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000

FILES_DIR = "files"
USERS = {
    "student": "1234"
}

os.makedirs(FILES_DIR, exist_ok=True)

file_history = {}


def add_history(filename, operation):
    if filename not in file_history:
        file_history[filename] = []

    moment = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    file_history[filename].append(f"{moment} - {operation}")


def send_json(conn, data):
    message = json.dumps(data).encode("utf-8")
    conn.sendall(message)


def receive_json(conn):
    data = conn.recv(100000).decode("utf-8")
    if not data:
        return None
    return json.loads(data)


def handle_client(conn, addr):
    print(f"Client conectat: {addr}")
    logged_in = False

    try:
        while True:
            request = receive_json(conn)

            if request is None:
                break

            command = request.get("command")

            if command == "login":
                username = request.get("username")
                password = request.get("password")

                if username in USERS and USERS[username] == password:
                    logged_in = True
                    send_json(conn, {
                        "status": "success",
                        "message": "Autentificare reusita."
                    })
                else:
                    send_json(conn, {
                        "status": "error",
                        "message": "Username sau parola gresita."
                    })

            elif not logged_in:
                send_json(conn, {
                    "status": "error",
                    "message": "Trebuie sa te autentifici mai intai."
                })

            elif command == "upload":
                filename = request.get("filename")
                content = request.get("content")

                path = os.path.join(FILES_DIR, filename)

                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)

                add_history(filename, "Fisier incarcat pe server")

                send_json(conn, {
                    "status": "success",
                    "message": f"Fisierul {filename} a fost incarcat."
                })

            elif command == "create_file":
                filename = request.get("filename")
                content = request.get("content")

                path = os.path.join(FILES_DIR, filename)

                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)

                add_history(filename, "Fisier creat pe server")

                send_json(conn, {
                    "status": "success",
                    "message": f"Fisierul {filename} a fost creat."
                })

            elif command == "list_files":
                files = os.listdir(FILES_DIR)

                send_json(conn, {
                    "status": "success",
                    "files": files
                })

            elif command == "rename_file":
                old_name = request.get("old_name")
                new_name = request.get("new_name")

                old_path = os.path.join(FILES_DIR, old_name)
                new_path = os.path.join(FILES_DIR, new_name)

                if not os.path.exists(old_path):
                    send_json(conn, {
                        "status": "error",
                        "message": "Fisierul vechi nu exista."
                    })
                elif os.path.exists(new_path):
                    send_json(conn, {
                        "status": "error",
                        "message": "Exista deja un fisier cu noul nume."
                    })
                else:
                    os.rename(old_path, new_path)

                    if old_name in file_history:
                        file_history[new_name] = file_history.pop(old_name)
                    else:
                        file_history[new_name] = []

                    add_history(new_name, f"Fisier redenumit din {old_name} in {new_name}")

                    send_json(conn, {
                        "status": "success",
                        "message": "Fisier redenumit cu succes."
                    })

            elif command == "read_file":
                filename = request.get("filename")
                path = os.path.join(FILES_DIR, filename)

                if not os.path.exists(path):
                    send_json(conn, {
                        "status": "error",
                        "message": "Fisierul nu exista."
                    })
                else:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()

                    add_history(filename, "Fisier citit")

                    send_json(conn, {
                        "status": "success",
                        "content": content
                    })

            elif command == "download":
                filename = request.get("filename")
                path = os.path.join(FILES_DIR, filename)

                if not os.path.exists(path):
                    send_json(conn, {
                        "status": "error",
                        "message": "Fisierul nu exista."
                    })
                else:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()

                    add_history(filename, "Fisier descarcat")

                    send_json(conn, {
                        "status": "success",
                        "filename": filename,
                        "content": content
                    })

            elif command == "edit_file":
                filename = request.get("filename")
                new_content = request.get("content")

                path = os.path.join(FILES_DIR, filename)

                if not os.path.exists(path):
                    send_json(conn, {
                        "status": "error",
                        "message": "Fisierul nu exista."
                    })
                else:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(new_content)

                    add_history(filename, "Fisier editat")

                    send_json(conn, {
                        "status": "success",
                        "message": "Fisier editat cu succes."
                    })

            elif command == "see_file_operation_history":
                filename = request.get("filename")

                if filename not in file_history or len(file_history[filename]) == 0:
                    send_json(conn, {
                        "status": "success",
                        "history": ["Nu exista istoric pentru acest fisier."]
                    })
                else:
                    send_json(conn, {
                        "status": "success",
                        "history": file_history[filename]
                    })

            elif command == "logout":
                send_json(conn, {
                    "status": "success",
                    "message": "Deconectare reusita."
                })
                break

            else:
                send_json(conn, {
                    "status": "error",
                    "message": "Comanda necunoscuta."
                })

    except Exception as e:
        print("Eroare:", e)

    finally:
        conn.close()
        print(f"Client deconectat: {addr}")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Server pornit pe {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()


if __name__ == "__main__":
    start_server()