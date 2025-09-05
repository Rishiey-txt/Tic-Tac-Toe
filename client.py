import socket
import sys

def send(sock, msg):
    sock.sendall((msg + "\n").encode())

def display_board(rows):
    for r in rows:
        cells = r.split(",")
        print(" " + " | ".join(cells))  
    print()

def run_client(server_ip="127.0.0.1", port=5000):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print(f"Connecting to {server_ip}:{port} ...")
    sock.connect((server_ip, port))
    reader = sock.makefile("r")
    my_symbol = None

    try:
        while True:
            line = reader.readline()
            if not line:
                print("Disconnected from server.")
                break
            line = line.strip()
            if line.startswith("WELCOME"):
                print("Server says: WELCOME")
            elif line.startswith("WAITING_FOR_PLAYERS"):
                print(line)
            elif line.startswith("ASSIGN"):
                my_symbol = line.split()[1]
                print("You are assigned:", my_symbol)
            elif line == "BOARD":
                rows = []
                while True:
                    l = reader.readline().rstrip("\n")
                    if l == "END":
                        break
                    rows.append(l)
                print("--- Board ---")
                display_board(rows)
            elif line == "YOUR_MOVE": 
                while True:
                    s = input(f"Your move ({my_symbol}). Enter row col (0-based): ").strip()
                    s = s.replace(",", " ")
                    parts = s.split()
                    if len(parts) != 2:
                        print("Enter two numbers. e.g. '1 2'")
                        continue
                    try:
                        r = int(parts[0]); c = int(parts[1])
                    except ValueError:
                        print("Use numbers.")
                        continue
                    send(sock, f"MOVE {r} {c}")
                    break
            elif line.startswith("MOVE"):
                _, sym, r, c = line.split()
                print(f"Player {sym} moved at {r},{c}")
            elif line.startswith("INVALID"):
                print("Server: INVALID ->", line[len("INVALID"):].strip())
            elif line.startswith("WIN"):
                print("GAME OVER:", line)
            elif line == "DRAW":
                print("GAME OVER: DRAW")
            elif line == "GAME_OVER":
                print("Game finished by server.")
                break
            else:
                print("Server:", line)
    finally:
        try:
            sock.close()
        except:
            pass

if __name__ == "__main__":
    ip = "127.0.0.1"
    port = 5000
    if len(sys.argv) >= 2:
        ip = sys.argv[1]
    if len(sys.argv) >= 3:
        port = int(sys.argv[2])
    run_client(ip, port)
