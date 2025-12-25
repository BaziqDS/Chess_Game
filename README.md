# Chess AI Game

## Project Timeline
- 📅 **Originally developed and completed:** April 2025 (Course Project, NED University) 
- 📤 **Uploaded to GitHub:** December 2025

A Python-based chess game with a graphical user interface featuring an AI opponent using the minimax algorithm with alpha-beta pruning.

## Features

- Full chess game implementation with standard rules
- Graphical user interface using Tkinter
- AI opponent powered by minimax algorithm (configurable depth)
- Move highlighting and legal move display
- Move history tracking
- Board flipping option
- Game state detection (checkmate, stalemate, etc.)
- Custom player name input

## Requirements

- Python 3.x
- python-chess library
- Pillow (PIL) for image handling
- Tkinter (usually included with Python)

## Installation

1. Clone or download the repository
2. Install required dependencies:
   ```
   pip install python-chess pillow
   ```

## Usage

Run the game by executing the main GUI file:

```
python src/ChessGUI.py
```

The game will prompt you to enter your name and start playing as white against the AI.

## Screenshots

### Main Game Interface
![Main Game](screenshots/MainGame.png)

### Player Name Input
![Player Name Input](screenshots/PlayerName.png)

## Project Structure

- `src/ChessGUI.py` - Main GUI application
- `src/minimax.py` - AI engine using minimax algorithm
- `src/evaluation.py` - Position evaluation functions
- `src/zobrist_hashing.py` - Zobrist hashing for transposition tables
- `assets/` - Chess piece and board images
- `screenshots/` - Game screenshots

## AI Algorithm

The AI uses a minimax algorithm with alpha-beta pruning to evaluate positions and choose optimal moves. The evaluation function considers material balance, piece positioning, and other chess heuristics.

