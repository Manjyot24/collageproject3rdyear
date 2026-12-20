"""
TIC-TAC-TOE AS A CONSTRAINT SATISFACTION PROBLEM (CSP)
-----------------------------------------------------
CSP assignment source file.

CSP formulation used in this program
1. Variables: C0, C1, ... C8 represent the nine board cells.
2. Domains: Each cell has the domain {'X', 'O', '.'}; '.' means empty.
3. Constraints:
   - A cell can contain only X, O, or '.'.
   - The number of X marks is equal to the number of O marks, or exactly
     one greater (X always plays first).
   - X and O cannot both be winners.
   - A winning board cannot contain moves made after the game had ended.
4. Backtracking: The solver assigns a value to each cell and checks the
   constraints as soon as enough cells have been assigned.

The program also lets a person play against a computer. The computer uses
constraint-based move filtering: it checks legal empty-cell choices, first
keeps moves that immediately win, then moves that block an immediate win,
and otherwise follows simple positional constraints (center, corners, edges).

Run:
    python tic_tac_toe_csp.py
"""

from itertools import product

EMPTY = "."
PLAYERS = ("X", "O")

WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
)


def winner(board):
    """Return 'X' or 'O' if a player has won; otherwise return None."""
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


def is_full(board):
    return EMPTY not in board


def display_board(board):
    """Display the board with cell numbers for empty positions."""
    cells = [str(i + 1) if value == EMPTY else value
             for i, value in enumerate(board)]
    print()
    print(f" {cells[0]} | {cells[1]} | {cells[2]} ")
    print("---+---+---")
    print(f" {cells[3]} | {cells[4]} | {cells[5]} ")
    print("---+---+---")
    print(f" {cells[6]} | {cells[7]} | {cells[8]} ")
    print()


def partial_constraints_ok(assignment):
    """
    Check constraints that can already be evaluated on a partial assignment.
    Unassigned cells have value None.
    """
    x_count = sum(value == "X" for value in assignment)
    o_count = sum(value == "O" for value in assignment)

    # X starts, so O can never have more marks than X, and X can lead by 1.
    if o_count > x_count or x_count > o_count + 1:
        return False

    # A completed winning line is allowed for only one player.
    x_wins = False
    o_wins = False
    for a, b, c in WIN_LINES:
        values = (assignment[a], assignment[b], assignment[c])
        if values == ("X", "X", "X"):
            x_wins = True
        if values == ("O", "O", "O"):
            o_wins = True

    if x_wins and o_wins:
        return False

    # If X has won, X must have made the last move.
    if x_wins and x_count != o_count + 1:
        return False

    # If O has won, both players must have made the same number of moves.
    if o_wins and x_count != o_count:
        return False

    return True


def valid_complete_board(assignment):
    """Check all constraints for a complete board."""
    if any(value not in ("X", "O", EMPTY) for value in assignment):
        return False
    if not partial_constraints_ok(assignment):
        return False

    # A board with a winner cannot have any further moves after that win.
    # This is checked by removing one mark from the winner and ensuring
    # the previous board was not already a winning board for that player.
    winning_player = winner(assignment)
    if winning_player:
        for index, value in enumerate(assignment):
            if value == winning_player:
                previous = list(assignment)
                previous[index] = EMPTY
                if winner(previous) is None:
                    return True
        return False

    return True


def solve_csp(find_all=False):
    """
    Backtracking CSP solver.
    Finds valid completed board assignments. With find_all=False, returns
    the first valid assignment; with True, returns all valid assignments.
    """
    solutions = []
    assignment = [None] * 9
    domain = ("X", "O", EMPTY)

    def backtrack(position):
        if position == 9:
            if valid_complete_board(assignment):
                solutions.append(tuple(assignment))
                return not find_all
            return False

        # Try each value from the cell's domain.
        for value in domain:
            assignment[position] = value
            if partial_constraints_ok(assignment):
                stop = backtrack(position + 1)
                if stop:
                    return True
        assignment[position] = None
        return False

    backtrack(0)
    return solutions if find_all else (solutions[0] if solutions else None)


def csp_choose_move(board, computer="O", human="X"):
    """
    Choose a legal computer move using constraint-based filtering.

    Move variable:
        M = selected empty cell
    Domain:
        all currently empty cell indexes
    Constraints / priorities:
        1. Select a move that completes a winning line, if one exists.
        2. Otherwise select a move that prevents the opponent winning next.
        3. Otherwise prefer center, then corners, then edges.
    """
    candidates = [i for i, value in enumerate(board) if value == EMPTY]
    if not candidates:
        return None

    # Constraint 1: immediate win.
    for move in candidates:
        trial = list(board)
        trial[move] = computer
        if winner(trial) == computer:
            return move

    # Constraint 2: block the opponent's immediate win.
    for move in candidates:
        trial = list(board)
        trial[move] = human
        if winner(trial) == human:
            return move

    # Constraint 3: positional preference.
    preferred = (4, 0, 2, 6, 8, 1, 3, 5, 7)
    for move in preferred:
        if move in candidates:
            return move

    return candidates[0]


def get_human_move(board):
    """Read and validate a human move."""
    while True:
        choice = input("Choose an empty cell (1-9): ").strip()
        if not choice.isdigit():
            print("Please enter a number from 1 to 9.")
            continue

        position = int(choice) - 1
        if position < 0 or position > 8:
            print("The number must be between 1 and 9.")
        elif board[position] != EMPTY:
            print("That cell is already occupied. Try another.")
        else:
            return position


def play_game():
    """Run a human-versus-computer game."""
    board = [EMPTY] * 9
    print("\\nTIC-TAC-TOE: CSP ASSIGNMENT")
    print("You are X. The computer is O.")
    print("Enter the number of the cell where you want to place X.")

    while True:
        display_board(board)

        # Human turn
        human_move = get_human_move(board)
        board[human_move] = "X"

        if winner(board) == "X":
            display_board(board)
            print("Congratulations! You win.")
            break
        if is_full(board):
            display_board(board)
            print("The game is a draw.")
            break

        # Computer turn
        computer_move = csp_choose_move(board, computer="O", human="X")
        board[computer_move] = "O"
        print(f"Computer chooses cell {computer_move + 1}.")

        if winner(board) == "O":
            display_board(board)
            print("Computer wins.")
            break
        if is_full(board):
            display_board(board)
            print("The game is a draw.")
            break


def main():
    # Demonstrate the CSP solver before starting the game.
    print("Checking the CSP backtracking solver...")
    solution = solve_csp()
    if solution is not None:
        print("A valid board assignment found:")
        display_board(solution)
    else:
        print("No valid board assignment found.")

    play_game()


if __name__ == "__main__":
    main()
