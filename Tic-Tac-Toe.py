class Board:
    def __init__(self, size=3):
        self.size = size
        self.grid = [[" " for _ in range(size)] for _ in range(size)]

    def display(self):
        for r in range(self.size):
            print(" " + " | ".join(self.grid[r]))
            if r < self.size - 1:
                
                print("---+" * (self.size - 1) + "---")

    def place(self, row, col, symbol):
        if 0 <= row < self.size and 0 <= col < self.size and self.grid[row][col] == " ":
            self.grid[row][col] = symbol
            return True
        return False

    def is_winner(self, symbol):
        s = symbol
        for r in range(self.size):
            if all(self.grid[r][c] == s for c in range(self.size)):
                return True
        
        for c in range(self.size):
            if all(self.grid[r][c] == s for r in range(self.size)):
                return True
        
        if all(self.grid[i][i] == s for i in range(self.size)):
            return True
        
        if all(self.grid[i][self.size - 1 - i] == s for i in range(self.size)):
            return True
        return False

    def is_full(self):
        return all(self.grid[r][c] != " " for r in range(self.size) for c in range(self.size))

    def serialize(self):
        
        return "\n".join(",".join(row) for row in self.grid)


class Player:
    def __init__(self, name, symbol):
        self.name = name
        self.symbol = symbol


class Game:
    def __init__(self, p1_name="Player 1", p2_name="Player 2", size=3, debug=False):
        self.board = Board(size)
        self.players = [Player(p1_name, "X"), Player(p2_name, "O")]
        self.current = 0  
        self.debug = debug

    def show_board(self):
        if self.debug:
            print("# -> Board.display() called")
        self.board.display()

    def get_move_from_input(self):
        size = self.board.size
        prompt = f"{self.players[self.current].name} ({self.players[self.current].symbol}) — enter row col (0-{size-1}): "
        while True:
            s = input(prompt).strip()
            
            s = s.replace(",", " ")
            parts = s.split()
            if len(parts) != 2:
                print("Please enter two numbers separated by space (e.g. '1 2').")
                continue
            try:
                r = int(parts[0])
                c = int(parts[1])
            except ValueError:
                print("Not numbers. Try again.")
                continue
            if not (0 <= r < size and 0 <= c < size):
                print("Out of range. Try again.")
                continue
            if not self.board.place(r, c, self.players[self.current].symbol):
                print("Cell occupied. Try again.")
                continue
            return r, c

    def play(self):
        print("Starting Tic-Tac-Toe (local).")
        while True:
            self.show_board()
            r, c = self.get_move_from_input()
            sym = self.players[self.current].symbol
            
            if self.board.is_winner(sym):
                self.show_board()
                print(f"{self.players[self.current].name} ({sym}) WINS!")
                break
            if self.board.is_full():
                self.show_board()
                print("DRAW!")
                break
            self.current = 1 - self.current  


if __name__ == "__main__":    
    g = Game("Client1", "Client2", debug=True)
    g.play()
