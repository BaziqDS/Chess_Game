import chess
import time
from evaluation import evaluate_board, order_moves
from zobrist_hashing import ZobristHashing

class MinimaxEngine:
    def __init__(self, depth):
        self.depth = depth
        self.nodes_evaluated = 0
        self.transposition_table = {}
        self.zobrist = ZobristHashing()
        
    def choose_move(self, board):
        """
        Select the best move using minimax with alpha-beta pruning and move ordering
        """
        self.nodes_evaluated = 0
        start_time = time.time()
        
        # Search directly to the requested depth
        best_move = self._search(board, self.depth)
            
        # If we couldn't find a move, pick a random legal move
        if best_move is None and board.legal_moves:
            import random
            best_move = random.choice(list(board.legal_moves))
            
        elapsed = time.time() - start_time
        print(f"Evaluated {self.nodes_evaluated} nodes in {elapsed:.2f}s ({self.nodes_evaluated/elapsed:.1f} nodes/s)")
        print(f"Best move: {best_move}, Search depth: {self.depth}")
        
        return best_move
    def _evaluate_board(self,board):
        return evaluate_board(board)
    def _search(self, board, depth):
        """
        Search to the specified depth
        """
        alpha = float('-inf')
        beta = float('inf')
        best_move = None
        best_value = float('-inf') if board.turn == chess.WHITE else float('inf')
        
        # Get and order moves
        moves = order_moves(board)
        
        for move in moves:
            board.push(move)
            value = self._minimax(board, depth - 1, alpha, beta, not board.turn)
            board.pop()
            
            # Update best move for the current player
            if board.turn == chess.WHITE and value > best_value:
                best_value = value
                best_move = move
                alpha = max(alpha, best_value)
            elif board.turn == chess.BLACK and value < best_value:
                best_value = value
                best_move = move
                beta = min(beta, best_value)
                
        return best_move
    
    def _minimax(self, board, depth, alpha, beta, maximizing_player):
        self.nodes_evaluated += 1
        board_hash = self.zobrist.compute_hash(board)
        if board_hash in self.transposition_table and self.transposition_table[board_hash]['depth'] >= depth:
            return self.transposition_table[board_hash]['value']
        #Base Case
        if depth == 0 or board.is_game_over():
            value = evaluate_board(board)
            self.transposition_table[board_hash] = {'value': value, 'depth': depth}
            return value

        max_eval = float('-inf')
        moves = order_moves(board)

        if len(moves) == 0:
            if board.is_check():
                return float('-inf')
            return 0

        for move in moves:
            board.push(move)
            evaluation = -self._minimax(board, depth - 1, -beta, -alpha, not maximizing_player)
            board.pop()

            if evaluation >= beta:
                return beta

            alpha = max(alpha, evaluation)
            max_eval = max(max_eval, evaluation)

        self.transposition_table[board_hash] = {'value': max_eval, 'depth': depth}
        return max_eval
