import chess

# Piece values 
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}

# Piece-square tables for positional evaluation
PAWN_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5,  5, 10, 25, 25, 10,  5,  5,
    0,  0,  0, 20, 20,  0,  0,  0,
    5, -5,-10,  0,  0,-10, -5,  5,
    5, 10, 10,-20,-20, 10, 10,  5,
    0,  0,  0,  0,  0,  0,  0,  0
]

KNIGHT_TABLE = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50
]

BISHOP_TABLE = [
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  5,  5,  5,  5,  5,  5,-10,
    -10,  0,  5,  0,  0,  5,  0,-10,
    -20,-10,-10,-10,-10,-10,-10,-20
]

ROOK_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    5, 10, 10, 10, 10, 10, 10,  5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    0,  0,  0,  5,  5,  0,  0,  0
]

QUEEN_TABLE = [
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5,  5,  5,  5,  0,-10,
    -5,  0,  5,  5,  5,  5,  0, -5,
    0,  0,  5,  5,  5,  5,  0, -5,
    -10,  5,  5,  5,  5,  5,  0,-10,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
]

KING_MIDDLE_GAME_TABLE = [
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -10,-20,-20,-20,-20,-20,-20,-10,
    20, 20,  0,  0,  0,  0, 20, 20,
    20, 30, 10,  0,  0, 10, 30, 20
]

KING_END_GAME_TABLE = [
    -50,-40,-30,-20,-20,-30,-40,-50,
    -30,-20,-10,  0,  0,-10,-20,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-30,  0,  0,  0,  0,-30,-30,
    -50,-30,-30,-30,-30,-30,-30,-50
]


PIECE_SQUARE_TABLES = {
    chess.PAWN: PAWN_TABLE,
    chess.KNIGHT: KNIGHT_TABLE,
    chess.BISHOP: BISHOP_TABLE,
    chess.ROOK: ROOK_TABLE,
    chess.QUEEN: QUEEN_TABLE,
    chess.KING: KING_MIDDLE_GAME_TABLE 
}

def evaluate_board(board):
    """
    Evaluate the current board position
    Returns a score from white's perspective
    """
    if board.is_checkmate():
        return -10000 if board.turn == chess.WHITE else 10000
        
    if board.is_stalemate() or board.is_insufficient_material() or board.is_repetition(3):
        return 0
        
    # Material evaluation
    material_score = evaluate_material(board)
    
    # Positional evaluation
    positional_score = evaluate_position(board)
    
    # Mobility evaluation 
    mobility_score = evaluate_mobility(board)
    
    # Combine scores
    total_score = material_score + positional_score + (0.1 * mobility_score)
    
    return total_score

def evaluate_material(board):
    """
    Evaluate material balance on the board
    """
    score = 0
    
    # Counting total number of pieces per player
    for piece_type in [chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN, chess.KING]:
        # White pieces 
        white_pieces = len(board.pieces(piece_type, chess.WHITE))
        score += white_pieces * PIECE_VALUES[piece_type]
        
        # Black pieces
        black_pieces = len(board.pieces(piece_type, chess.BLACK))
        score -= black_pieces * PIECE_VALUES[piece_type]
        
    return score

def evaluate_position(board):
    """
    Evaluate piece positions using piece-square tables
    """
    score = 0
    
    # Deciding kings table
    is_endgame = is_endgame_phase(board)
    
    # Evaluating each piece's position
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is None:
            continue
            
        if piece.piece_type == chess.KING and is_endgame:
            piece_table = KING_END_GAME_TABLE
        else:
            piece_table = PIECE_SQUARE_TABLES[piece.piece_type]
            
        # Calculating position value
        if piece.color == chess.WHITE:
            
            position_value = piece_table[63 - square]
        else:
            position_value = piece_table[square]
            
        # Add position value to score (positive for white, negative for black)
        if piece.color == chess.WHITE:
            score += position_value
        else:
            score -= position_value
            
    return score

def evaluate_mobility(board):
    
    original_turn = board.turn
    
    # Count white moves
    board.turn = chess.WHITE
    white_moves = board.legal_moves.count() if not board.is_check() else 0
    
    # Count black moves
    board.turn = chess.BLACK
    black_moves = board.legal_moves.count() if not board.is_check() else 0
    
    # Restore the original turn
    board.turn = original_turn
    
    # mobility difference
    return white_moves - black_moves

def is_endgame_phase(board):
    # Check for queens
    queens = len(board.pieces(chess.QUEEN, chess.WHITE)) + len(board.pieces(chess.QUEEN, chess.BLACK))
    
    # Count total major pieces (rooks and queens)
    major_pieces = queens + len(board.pieces(chess.ROOK, chess.WHITE)) + len(board.pieces(chess.ROOK, chess.BLACK))
    
    # Endgame if no queens or only one queen and no other major pieces
    return queens == 0 or (queens == 1 and major_pieces <= 2)

def order_moves(board):
    moves = list(board.legal_moves)
    scored_moves = []
    
    for move in moves:
        score = 0
        
        if board.is_capture(move):
            to_square = move.to_square
            victim_piece = board.piece_at(to_square)
            if victim_piece:
                victim_value = PIECE_VALUES.get(victim_piece.piece_type, 0)
                
                # Determine aggressor piece value
                from_square = move.from_square
                aggressor_piece = board.piece_at(from_square)
                if aggressor_piece:
                    aggressor_value = PIECE_VALUES.get(aggressor_piece.piece_type, 0)

                    score = victim_value - (aggressor_value / 10)
                    
                    if board.is_en_passant(move):
                        score = PIECE_VALUES[chess.PAWN]
                        
        # 2. Check moves
        board.push(move)
        if board.is_check():
            score += 50 
        board.pop()
        
        # 3. Promotion moves
        if move.promotion:
            score += PIECE_VALUES[move.promotion] - PIECE_VALUES[chess.PAWN]
            
        scored_moves.append((move, score))
        
    # Sorting moves by score in descending order
    scored_moves.sort(key=lambda x: x[1], reverse=True)
    
    return [move for move, _ in scored_moves]