import chess
import tkinter as tk
from tkinter import messagebox, simpledialog
import os
import time
import threading
from PIL import Image, ImageTk

# Import the ChessAI from our previous implementation
from minimax import MinimaxEngine

class ChessGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Chess AI Game")
        self.root.resizable(False, False)
        
        # Get player name
        self.player_name = simpledialog.askstring("Player Name", "Enter your name:", parent=root) or "Player"
        
        # Initialize chess board
        self.board = chess.Board()
        self.ai = MinimaxEngine(depth=4)
        
        # Game state variables
        self.selected_square = None
        self.player_color = chess.WHITE
        self.ai_thinking = False
        self.game_over = False
        
        # Board dimensions
        self.board_width = 478
        self.board_height = 477
        self.square_size = self.board_width // 8
        self.piece_size = 60  # As specified
        
        # Frame for the chess board
        self.board_frame = tk.Frame(self.root)
        self.board_frame.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Canvas for drawing the chess board
        self.canvas = tk.Canvas(self.board_frame, width=self.board_width, height=self.board_height)
        self.canvas.pack()
        
        # Sidebar for controls and info
        self.sidebar = tk.Frame(self.root, width=200)
        self.sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        
        # Status label with player name
        self.status_var = tk.StringVar(value=f"Your turn ({self.player_name})")
        self.status_label = tk.Label(self.sidebar, textvariable=self.status_var, font=("Arial", 12))
        self.status_label.pack(pady=10)
        
        # Move history
        self.history_label = tk.Label(self.sidebar, text="Move History:", font=("Arial", 12))
        self.history_label.pack(pady=(10, 5))
        
        self.history_text = tk.Text(self.sidebar, width=20, height=15, font=("Arial", 10))
        self.history_text.pack(pady=5)
        
        # Game control buttons
        self.new_game_btn = tk.Button(self.sidebar, text="New Game", command=self.new_game)
        self.new_game_btn.pack(fill=tk.X, pady=5)
        
        self.flip_board_btn = tk.Button(self.sidebar, text="Flip Board", command=self.flip_board)
        self.flip_board_btn.pack(fill=tk.X, pady=5)
        
        # Load board image
        self.board_image = None
        self.load_board_image()
        
        # Load chess piece images
        self.piece_images = {}
        self.load_piece_images()
        
        # Bind click event
        self.canvas.bind("<Button-1>", self.on_square_clicked)
        
        # Draw the initial board
        self.board_flipped = False
        self.draw_board()
        self.draw_pieces()
        
        # If AI is playing as white, make the first move
        if self.player_color == chess.BLACK:
            self.make_ai_move()
            
    def load_board_image(self):
        """Load the chess board image"""
        try:
            # Try to load the board image
            board_path = "assets/ChessBoard.png"  # Adjust this to the actual filename of your board image
            if os.path.exists(board_path):
                img = Image.open(board_path)
                # Resize if necessary to match the expected dimensions
                if img.width != self.board_width or img.height != self.board_height:
                    img = img.resize((self.board_width, self.board_height), Image.LANCZOS)
                self.board_image = ImageTk.PhotoImage(img)
            else:
                messagebox.showinfo("Board Image Missing", 
                                    f"The board image '{board_path}' is missing. A default board will be drawn.")
        except Exception as e:
            messagebox.showerror("Error Loading Board Image", f"Failed to load board image: {str(e)}")
            
    def load_piece_images(self):
        """Load chess piece images"""
        try:
            # Define piece symbols and their corresponding filenames
            # Adjust these paths to match your actual file naming convention
            piece_files = {
                'wp': "assets/White_Pawn.png",
                'wn': "assets/White_Knight.png",
                'wb': "assets/White_Bishop.png",
                'wr': "assets/White_Rook.png",
                'wq': "assets/White_Queen.png",
                'wk': "assets/White_King.png",
                'bp': "assets/Black_Pawn.png",
                'bn': "assets/Black_Knight.png",
                'bb': "assets/Black_Bishop.png", 
                'br': "assets/Black_Rook.png",
                'bq': "assets/Black_Queen.png",
                'bk': "assets/Black_King.png"
            }
            
            # Load each piece image
            for piece_code, filename in piece_files.items():
                file_path = filename  # Adjust this if your images are in a subfolder
                if os.path.exists(file_path):
                    img = Image.open(file_path)
                    # The images are already 60x60, but resize if necessary
                    if img.width != self.piece_size or img.height != self.piece_size:
                        img = img.resize((self.piece_size, self.piece_size), Image.LANCZOS)
                    self.piece_images[piece_code] = ImageTk.PhotoImage(img)
                else:
                    print(f"Warning: Could not find piece image: {file_path}")
        except Exception as e:
            messagebox.showerror("Error Loading Images", f"Failed to load piece images: {str(e)}")
            
    def draw_board(self):
        """Draw the chess board using the loaded image or default squares"""
        # Clear previous highlights
        self.canvas.delete("highlight")
        
        if self.board_image:
            # If we have a board image, use it
            self.canvas.create_image(self.board_width//2, self.board_height//2, image=self.board_image)
        else:
            # Otherwise, draw the board squares programmatically
            colors = ["#f0d9b5", "#b58863"]  # Light square, Dark square
            
            for row in range(8):
                for col in range(8):
                    # Determine square color
                    color_idx = (row + col) % 2
                    
                    # Calculate position
                    x1 = col * self.square_size
                    y1 = row * self.square_size
                    x2 = x1 + self.square_size
                    y2 = y1 + self.square_size
                    
                    # Draw square
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=colors[color_idx], outline="")
                
    def draw_pieces(self):
        """Draw the chess pieces on the board"""
        # Clear existing pieces
        for item in self.canvas.find_withtag("piece"):
            self.canvas.delete(item)
            
        # Calculate square dimensions
        square_width = self.board_width / 8
        square_height = self.board_height / 8
            
        # Draw pieces based on current board state
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                # Get piece coordinates
                file_idx = chess.square_file(square)
                rank_idx = 7 - chess.square_rank(square)
                
                # Adjust for flipped board
                if self.board_flipped:
                    file_idx = 7 - file_idx
                    rank_idx = 7 - rank_idx
                    
                # Calculate position for the piece center
                x = file_idx * square_width + square_width // 2
                y = rank_idx * square_height + square_height // 2
                
                # Get piece image key
                color_code = 'w' if piece.color == chess.WHITE else 'b'
                piece_code = piece.symbol().lower()
                piece_key = f"{color_code}{piece_code}"
                
                # Draw piece if image exists
                if piece_key in self.piece_images:
                    self.canvas.create_image(x, y, image=self.piece_images[piece_key], tags="piece")
                else:
                    # Fallback to text if image is missing
                    self.canvas.create_text(x, y, text=piece.symbol(), font=("Arial", 24), tags="piece")
                    
        # Highlight the last move
        if len(self.board.move_stack) > 0:
            last_move = self.board.peek()
            self.highlight_move(last_move)
            
            
    def highlight_move(self, move):
        """Highlight the source and destination squares of a move"""
        # Highlight colors
        source_color = "#aaffaa"  # Light green
        dest_color = "#ffaaaa"    # Light red
        
        # Get source and destination squares
        from_square = move.from_square
        to_square = move.to_square
        
        # Convert to board coordinates
        from_file, from_rank = chess.square_file(from_square), 7 - chess.square_rank(from_square)
        to_file, to_rank = chess.square_file(to_square), 7 - chess.square_rank(to_square)
        
        # Adjust for flipped board
        if self.board_flipped:
            from_file, from_rank = 7 - from_file, 7 - from_rank
            to_file, to_rank = 7 - to_file, 7 - to_rank
            
        # Calculate rectangle coordinates using actual board dimensions
        square_width = self.board_width / 8
        square_height = self.board_height / 8
        
        from_x1 = from_file * square_width
        from_y1 = from_rank * square_height
        from_x2 = from_x1 + square_width
        from_y2 = from_y1 + square_height
        
        to_x1 = to_file * square_width
        to_y1 = to_rank * square_height
        to_x2 = to_x1 + square_width
        to_y2 = to_y1 + square_height
        
        # Create transparent rectangles for highlighting
        self.canvas.create_rectangle(from_x1, from_y1, from_x2, from_y2, 
                                     fill=source_color, stipple="gray50", tags="highlight")
        self.canvas.create_rectangle(to_x1, to_y1, to_x2, to_y2, 
                                     fill=dest_color, stipple="gray50", tags="highlight")
                                     
    def get_square_from_coords(self, rank, file):
        """Convert board coordinates to chess square index"""
        if self.board_flipped:
            file = 7 - file
            rank = 7 - rank
        return chess.square(file, 7 - rank)
        
    def get_coords_from_position(self, event_x, event_y):
        """Convert screen position to board coordinates"""
        # Calculate the square size based on board dimensions
        square_width = self.board_width / 8
        square_height = self.board_height / 8
        
        file = int(event_x // square_width)
        rank = int(event_y // square_height)
        
        # Ensure coordinates are within bounds
        file = max(0, min(file, 7))
        rank = max(0, min(rank, 7))
        
        return rank, file
        
    def on_square_clicked(self, event):
        """Handle click events on the chess board"""
        if self.ai_thinking or self.game_over or self.board.turn != self.player_color:
            return
            
        # Get board coordinates from click position
        rank, file = self.get_coords_from_position(event.x, event.y)
        
        # Get the chess square
        square = self.get_square_from_coords(rank, file)
        
        # If a piece is already selected, try to move it
        if self.selected_square is not None:
            # Create a move object
            move = chess.Move(self.selected_square, square)
            
            # Check for promotion
            if self.board.piece_at(self.selected_square) and \
               self.board.piece_at(self.selected_square).piece_type == chess.PAWN and \
               chess.square_rank(square) in [0, 7]:
                # Always promote to queen for simplicity
                move = chess.Move(self.selected_square, square, promotion=chess.QUEEN)
                
            # Try to make the move
            if move in self.board.legal_moves:
                self.make_move(move)
                self.selected_square = None
            else:
                # If the move is illegal, check if the player clicked on another of their pieces
                piece = self.board.piece_at(square)
                if piece and piece.color == self.player_color:
                    self.selected_square = square
                    self.draw_board()
                    self.draw_pieces()
                    self.highlight_selected()
                else:
                    # Deselect if clicked on empty square or opponent's piece
                    self.selected_square = None
                    self.draw_board()
                    self.draw_pieces()
        else:
            # Select the piece if it belongs to the player
            piece = self.board.piece_at(square)
            if piece and piece.color == self.player_color:
                self.selected_square = square
                self.draw_board()
                self.draw_pieces()
                self.highlight_selected()
                
    def highlight_selected(self):
        """Highlight the selected piece and its possible moves"""
        if self.selected_square is None:
            return
            
        # Calculate square dimensions
        square_width = self.board_width / 8
        square_height = self.board_height / 8
            
        # Highlight the selected square
        file_idx = chess.square_file(self.selected_square)
        rank_idx = 7 - chess.square_rank(self.selected_square)
        
        # Adjust for flipped board
        if self.board_flipped:
            file_idx = 7 - file_idx
            rank_idx = 7 - rank_idx
            
        # Calculate position
        x1 = file_idx * square_width
        y1 = rank_idx * square_height
        x2 = x1 + square_width
        y2 = y1 + square_height
        
        # Draw highlight
        self.canvas.create_rectangle(x1, y1, x2, y2, outline="#ff0000", width=3, tags="highlight")
        
        # Highlight possible moves
        for move in self.board.legal_moves:
            if move.from_square == self.selected_square:
                # Calculate destination position
                to_file = chess.square_file(move.to_square)
                to_rank = 7 - chess.square_rank(move.to_square)
                
                # Adjust for flipped board
                if self.board_flipped:
                    to_file = 7 - to_file
                    to_rank = 7 - to_rank
                    
                # Calculate position
                x1 = to_file * square_width
                y1 = to_rank * square_height
                x2 = x1 + square_width
                y2 = y1 + square_height
                
                # Draw dot or circle to indicate possible move
                center_x = x1 + square_width // 2
                center_y = y1 + square_height // 2
                
                # If it's a capture, draw a different indicator
                if self.board.piece_at(move.to_square):
                    self.canvas.create_oval(x1+5, y1+5, x2-5, y2-5, outline="#ff0000", width=2, tags="highlight")
                else:
                    # Simple dot for non-captures
                    self.canvas.create_oval(center_x-5, center_y-5, center_x+5, center_y+5, 
                                           fill="#ff0000", outline="", tags="highlight")
                                           
    def make_move(self, move):
        """Make a move on the board and update the display"""
        # Make the move
        self.board.push(move)
        
        # Update display
        self.draw_board()
        self.draw_pieces()
        
        # Add to move history
        move_number = len(self.board.move_stack) // 2 + 1
        move_text = f"{move_number}. {move.uci()}" if self.board.turn == chess.BLACK else f"{move_number}... {move.uci()}"
        self.history_text.insert(tk.END, move_text + "\n")
        self.history_text.see(tk.END)
        
        # Check for game over
        if self.board.is_game_over():
            self.handle_game_over()
            return
            
        # Make AI move if it's its turn
        if self.board.turn != self.player_color:
            self.status_var.set("AI is thinking...")
            self.ai_thinking = True
            
            # Use a thread for AI thinking to keep GUI responsive
            threading.Thread(target=self.make_ai_move, daemon=True).start()
            
    def make_ai_move(self):
        """Have the AI make a move"""
        try:
            # Small delay to make the AI seem more natural
            time.sleep(0.01)
            
            # Get AI move
            ai_move = self.ai.choose_move(self.board)
            
            # Update GUI from the main thread
            self.root.after(0, lambda: self.complete_ai_move(ai_move))
        except Exception as e:
            messagebox.showerror("AI Error", f"An error occurred: {str(e)}")
            self.ai_thinking = False
            
    def complete_ai_move(self, move):
        """Complete the AI move on the main thread"""
        if move:
            # Make the move
            self.board.push(move)
            
            # Update display
            self.draw_board()
            self.draw_pieces()
            
            # Add to move history
            move_number = len(self.board.move_stack) // 2 + 1
            move_text = f"{move_number}. {move.uci()}" if self.board.turn == chess.BLACK else f"{move_number}... {move.uci()}"
            self.history_text.insert(tk.END, move_text + "\n")
            self.history_text.see(tk.END)
            
            # Check for game over
            if self.board.is_game_over():
                self.handle_game_over()
            else:
                player_color_name = self.player_name if self.player_color == chess.WHITE else "Black"
                self.status_var.set(f"Your turn ({player_color_name})")
        
        self.ai_thinking = False
        
    def handle_game_over(self):
        """Handle the end of the game"""
        self.game_over = True
        
        # Determine result
        if self.board.is_checkmate():
            winner = "Black" if self.board.turn == chess.WHITE else "White"
            message = f"Checkmate! {winner} wins!"
        elif self.board.is_stalemate():
            message = "Draw by stalemate!"
        elif self.board.is_insufficient_material():
            message = "Draw by insufficient material!"
        elif self.board.is_repetition(3):
            message = "Draw by threefold repetition!"
        elif self.board.is_fifty_moves():
            message = "Draw by fifty-move rule!"
        else:
            message = "Game over!"
            
        self.status_var.set(message)
        messagebox.showinfo("Game Over", message)
        
    def new_game(self):
        """Start a new game"""
        self.board = chess.Board()
        self.selected_square = None
        self.game_over = False
        
        # Clear move history
        self.history_text.delete(1.0, tk.END)
        
        # Reset status
        player_color_name = "White" if self.player_color == chess.WHITE else "Black"
        self.status_var.set(f"Your turn ({player_color_name})")
        
        # Update display
        self.draw_board()
        self.draw_pieces()
        
        # If AI plays white, make first move
        if self.player_color == chess.BLACK:
            self.status_var.set("AI is thinking...")
            self.ai_thinking = True
            threading.Thread(target=self.make_ai_move, daemon=True).start()
            
    def flip_board(self):
        """Flip the board view"""
        self.board_flipped = not self.board_flipped
        self.draw_board()
        self.draw_pieces()
        
        # Re-highlight selected if any
        if self.selected_square is not None:
            self.highlight_selected()


if __name__ == "__main__":
    root = tk.Tk()
    app = ChessGUI(root)
    root.mainloop()