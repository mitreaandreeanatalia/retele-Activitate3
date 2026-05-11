import socket
import json
import os

HOST = "127.0.0.1"
PORT = 5000

LOCAL_DIR = "local_files"
os.makedirs(LOCAL_DIR, exist_ok=True)


def send_json(sock, data):
    message = json.dumps(data).encode("utf-8")
    sock.sendall(message)


def receive_json(sock):
    data = sock.recv(100000).decode("utf-8")
    return json.loads(data)


def login(sock):
    username = input("Username: ")
    password = input("Parola: ")

    send_json(sock, {
        "command": "login",
        "username": username,
        "password": password
    })

    response = receive_json(sock)
    print(response["message"])

    return response["status"] == "success"


def create_file_local():
    filename = input("Numele fisierului local: ")
    content = input("Continutul fisierului: ")

    path = os.path.join(LOCAL_DIR, filename)

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Fisierul {filename} a fost creat local.")


def upload(sock):
    filename = input("Numele fisierului local de incarcat: ")
    path = os.path.join(LOCAL_DIR, filename)

    if not os.path.exists(path):
        print("Fisierul nu exista local.")
        return

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    send_json(sock, {
        "command": "upload",
        "filename": filename,
        "content": content
    })

    response = receive_json(sock)
    print(response["message"])


def create_file_server(sock):
    filename = input("Numele fisierului de creat pe server: ")
    content = input("Continutul fisierului: ")

    send_json(sock, {
        "command": "create_file",
        "filename": filename,
        "content": content
    })

    response = receive_json(sock)
    print(response["message"])


def list_files(sock):
    send_json(sock, {
        "command": "list_files"
    })

    response = receive_json(sock)

    if response["status"] == "success":
        files = response["files"]

        if len(files) == 0:
            print("Nu exista fisiere pe server.")
        else:
            print("Fisiere pe server:")
            for index, file in enumerate(files, start=1):
                print(f"{index}. {file}")

        return files

    print(response["message"])
    return []


def choose_file(sock):
    files = list_files(sock)

    if len(files) == 0:
        return None

    try:
        option = int(input("Alege numarul fisierului: "))

        if option < 1 or option > len(files):
            print("Optiune invalida.")
            return None

        return files[option - 1]

    except ValueError:
        print("Trebuie sa introduci un numar.")
        return None


def rename_file(sock):
    old_name = input("Numele actual al fisierului: ")
    new_name = input("Noul nume al fisierului: ")

    send_json(sock, {
        "command": "rename_file",
        "old_name": old_name,
        "new_name": new_name
    })

    response = receive_json(sock)
    print(response["message"])


def read_file(sock):
    filename = choose_file(sock)

    if filename is None:
        return

    send_json(sock, {
        "command": "read_file",
        "filename": filename
    })

    response = receive_json(sock)

    if response["status"] == "success":
        print("\nContinut fisier:")
        print(response["content"])
    else:
        print(response["message"])


def download(sock):
    filename = choose_file(sock)

    if filename is None:
        return

    send_json(sock, {
        "command": "download",
        "filename": filename
    })

    response = receive_json(sock)

    if response["status"] == "success":
        path = os.path.join(LOCAL_DIR, response["filename"])

        with open(path, "w", encoding="utf-8") as f:
            f.write(response["content"])

        print(f"Fisierul a fost descarcat in folderul {LOCAL_DIR}.")
    else:
        print(response["message"])


def edit_file(sock):
    filename = choose_file(sock)

    if filename is None:
        return

    print("Scrie noul continut al fisierului:")
    new_content = input("> ")

    send_json(sock, {
        "command": "edit_file",
        "filename": filename,
        "content": new_content
    })

    response = receive_json(sock)
    print(response["message"])


def see_file_operation_history(sock):
    filename = choose_file(sock)

    if filename is None:
        return

    send_json(sock, {
        "command": "see_file_operation_history",
        "filename": filename
    })

    response = receive_json(sock)

    if response["status"] == "success":
        print("\nIstoric operatii:")
        for item in response["history"]:
            print("-", item)
    else:
        print(response["message"])


def logout(sock):
    send_json(sock, {
        "command": "logout"
    })

    response = receive_json(sock)
    print(response["message"])


def menu():
    print("\n===== MENIU CLIENT FTP =====")
    print("1. Login")
    print("2. Creeaza fisier local")
    print("3. Upload fisier")
    print("4. Creeaza fisier pe server")
    print("5. Redenumeste fisier")
    print("6. Citeste fisier")
    print("7. Download fisier")
    print("8. Editeaza fisier")
    print("9. Vezi istoric fisier")
    print("10. Listeaza fisiere")
    print("0. Exit")


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))

    logged_in = False

    while True:
        menu()
        option = input("Alege optiunea: ")

        if option == "1":
            logged_in = login(sock)

        elif option == "2":
            create_file_local()

        elif not logged_in:
            print("Trebuie sa faci login mai intai.")

        elif option == "3":
            upload(sock)

        elif option == "4":
            create_file_server(sock)

        elif option == "5":
            rename_file(sock)

        elif option == "6":
            read_file(sock)

        elif option == "7":
            download(sock)

        elif option == "8":
            edit_file(sock)

        elif option == "9":
            see_file_operation_history(sock)

        elif option == "10":
            list_files(sock)

        elif option == "0":
            if logged_in:
                logout(sock)
            break

        else:
            print("Optiune invalida.")

    sock.close()


if __name__ == "__main__":
    main()