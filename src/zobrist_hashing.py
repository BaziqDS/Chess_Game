import chess
import random

# Constants for Zobrist hashing
NUM_SQUARES = 64
PIECES = [(chess.PAWN, chess.WHITE), (chess.KNIGHT, chess.WHITE), (chess.BISHOP, chess.WHITE),
          (chess.ROOK, chess.WHITE), (chess.QUEEN, chess.WHITE), (chess.KING, chess.WHITE),
          (chess.PAWN, chess.BLACK), (chess.KNIGHT, chess.BLACK), (chess.BISHOP, chess.BLACK),
          (chess.ROOK, chess.BLACK), (chess.QUEEN, chess.BLACK), (chess.KING, chess.BLACK)]

class ZobristHashing:
    def __init__(self):
        """
        Initialize the Zobrist hashing tables with random 64-bit values
        """
        # Initialize piece position hash values
        self.zobrist_table = {}
        for piece_type, color in PIECES:
            for square in range(NUM_SQUARES):
                self.zobrist_table[(piece_type, color, square)] = random.getrandbits(64)
    
    def compute_hash(self, board):
        """
        Compute a Zobrist hash for the current board position
        """
        hash_key = 0
        
        # Hash pieces
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                hash_key ^= self.zobrist_table[(piece.piece_type, piece.color, square)]  
        return hash_key
    
    def update_hash(self, hash_key, board, move):
        """
        Incrementally update a hash key after a move (more efficient than full recomputation)
        """
        # This is a simplified version - a full implementation would handle all move types
        # For now, we'll just implement basic piece movement

        # Get piece that is moving
        from_square = move.from_square
        to_square = move.to_square
        piece = board.piece_at(from_square)
        
        if piece is None:
            # This shouldn't happen with valid moves
            return self.compute_hash(board)
        
        # Remove piece from its original square (XOR with the same value to toggle the bit off)
        hash_key ^= self.zobrist_table[(piece.piece_type, piece.color, from_square)]
        
        # If capturing a piece, remove it from the hash
        captured_piece = board.piece_at(to_square)
        if captured_piece:
            hash_key ^= self.zobrist_table[(captured_piece.piece_type, captured_piece.color, to_square)]
        
        # Add piece to its new square
        hash_key ^= self.zobrist_table[(piece.piece_type, piece.color, to_square)]
        
        # Handle promotions, castling, en passant, etc. would go here
        # For simplicity and correctness, we'll recompute the hash for these complex cases
        if move.promotion or board.is_castling(move) or board.is_en_passant(move):
            # Make the move
            board.push(move)
            # Compute the new hash
            new_hash = self.compute_hash(board)
            # Undo the move
            board.pop()
            return new_hash
        
        # Update side to move
        hash_key ^= self.side_to_move_key
        
        # Note: This is a simplified implementation. 
        # A complete implementation would handle castling rights changes and en passant targets
        
        return hash_key