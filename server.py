
import socket
import sys
from threading import Thread


class Board:
    def __init__(self, size=3):
        self.size = size
        self.grid = [[" " for _ in range(size)] for _ in range(size)]

    def place(self, r, c, s):
        if 0 <= r < self.size and 0 <= c < self.size and self.grid[r][c] == " ":
            self.grid[r][c] = s
            return True
        return False

    def is_winner(self, s):
        for r in range(self.size):
            if all(self.grid[r][c] == s for c in range(self.size)):
                return True
        for c in range(self.size):
            if all(self.grid[r][c] == s for r in range(self.size)):
                return True
        if all(self.grid[i][i] == s for i in range(self.size)):
            return True
        if all(self.grid[i][self.size-1-i] == s for i in range(self.size)):
            return True
        return False

    def is_full(self):
        return all(cell != " " for row in self.grid for cell in row)

    def serialize(self):
        return "\n".join(",".join(row) for row in self.grid)


def send(conn, msg):
    try:
        conn.sendall((msg + "\n").encode())
    except:
        pass  


def send_all(clients, msg):
    for c in clients:
        send(c, msg)


def run_server(host="", port=5000):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen(2)
    print(f"Server listening on {host or '0.0.0.0'}:{port}. Waiting for 2 players...")

    clients = []
    readers = []
    addrs = []
    while len(clients) < 2:
        conn, addr = sock.accept()
        print("Connected:", addr)
        clients.append(conn)
        readers.append(conn.makefile("r"))
        addrs.append(addr)
        send(conn, "WELCOME")
        send(conn, f"WAITING_FOR_PLAYERS {len(clients)}/2")

    symbols = ["X", "O"]
    for i, c in enumerate(clients):
        send(c, f"ASSIGN {symbols[i]}")
    print("Two players connected. Starting game...")

    board = Board(size=3)
    current = 0  

    try:
        while True:
            
            bstr = board.serialize()
            for c in clients:
                send(c, "BOARD")
                send(c, bstr)
                send(c, "END")

            
            send(clients[current], "YOUR_MOVE")

            
            line = readers[current].readline()
            if not line:
                
                print("Player disconnected:", addrs[current])
                send_all(clients, "GAME_OVER")
                break
            line = line.strip()
            if line.upper().startswith("MOVE"):
                parts = line.split()
                if len(parts) >= 3:
                    try:
                        r = int(parts[1])
                        c = int(parts[2])
                    except ValueError:
                        send(clients[current], "INVALID bad coordinates")
                        continue
                    symbol = symbols[current]
                    if board.place(r, c, symbol):
                        
                        send_all(clients, f"MOVE {symbol} {r} {c}")
                        
                        if board.is_winner(symbol):
                            send_all(clients, f"WIN {symbol}")
                            send_all(clients, "GAME_OVER")
                            break
                        if board.is_full():
                            send_all(clients, "DRAW")
                            send_all(clients, "GAME_OVER")
                            break
                        
                        current = 1 - current
                        continue
                    else:
                        send(clients[current], "INVALID cell occupied or out of range")
                        continue
                else:
                    send(clients[current], "INVALID bad MOVE format")
                    continue
            elif line.upper().startswith("QUIT"):
                send_all(clients, "GAME_OVER")
                break
            else:
                send(clients[current], "INVALID unknown command")
                continue
    finally:
        for c in clients:
            try:
                c.close()
            except:
                pass
        sock.close()
        print("Server shut down.")


if __name__ == "__main__":
    host = ""
    port = 5000
    if len(sys.argv) >= 2:
        host = sys.argv[1]
    if len(sys.argv) >= 3:
        port = int(sys.argv[2])
    run_server(host, port)
