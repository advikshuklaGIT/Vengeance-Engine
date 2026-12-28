import chess

NAME = "VENGEANCE ENGINE"
VERSION = "1.2"

DEPTH = 3
QUIESCENCE_DEPTH = 8
MATE = 100000

VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0
}


def attack_score(board, color):

    score = 0

    for square, piece in board.piece_map().items():

        if piece.color == color or piece.piece_type == chess.KING:
            continue

        attackers = board.attackers(color, square)

        if not attackers:
            continue

        defenders = board.attackers(not color, square)

        target_value = VALUES[piece.piece_type]

        attacker_values = [
            VALUES[board.piece_type_at(s)]
            for s in attackers
        ]

        cheapest_attacker = min(attacker_values)

        score += 8

        if cheapest_attacker <= target_value:
            score += 12

        if not defenders:
            score += 20

    return score


def center_score(board, color):

    score = 0

    center_squares = [
        chess.D4, chess.E4,
        chess.D5, chess.E5,
        chess.C4, chess.F4,
        chess.C5, chess.F5
    ]

    for square in center_squares:

        attackers = len(board.attackers(color, square))

        score += attackers * 3

        piece = board.piece_at(square)

        if piece and piece.color == color:
            score += 12

    return score


def activity_score(board, color):

    score = 0

    starting_squares = (
        [chess.B1, chess.G1, chess.C1, chess.F1]
        if color == chess.WHITE
        else [chess.B8, chess.G8, chess.C8, chess.F8]
    )

    for square, piece in board.piece_map().items():

        if piece.color != color:
            continue

        file = chess.square_file(square)
        rank = chess.square_rank(square)

        centrality = 7 - (
            abs(file * 2 - 7) +
            abs(rank * 2 - 7)
        )

        if piece.piece_type == chess.KNIGHT:
            score += centrality * 4

        elif piece.piece_type == chess.BISHOP:
            score += centrality * 2

        elif piece.piece_type == chess.PAWN:

            advancement = rank if color == chess.WHITE else 7 - rank

            score += advancement * 4

            if file in [3, 4]:
                score += 8

        if piece.piece_type in [chess.KNIGHT, chess.BISHOP]:

            if square not in starting_squares:
                score += 12

    return score


def evaluate(board):

    if board.is_checkmate():
        return -MATE

    if board.is_game_over(claim_draw=True):
        return 0

    score = 0

    for piece_type, value in VALUES.items():

        white = len(board.pieces(piece_type, chess.WHITE))
        black = len(board.pieces(piece_type, chess.BLACK))

        score += (white - black) * value

    score += attack_score(board, chess.WHITE)
    score -= attack_score(board, chess.BLACK)

    score += center_score(board, chess.WHITE)
    score -= center_score(board, chess.BLACK)

    score += activity_score(board, chess.WHITE)
    score -= activity_score(board, chess.BLACK)

    if board.turn == chess.BLACK:
        score = -score

    return score


def move_order_score(board, move):

    score = 0

    if board.is_capture(move):

        victim = board.piece_at(move.to_square)

        if victim is None:
            victim_value = VALUES[chess.PAWN]
        else:
            victim_value = VALUES[victim.piece_type]

        attacker = board.piece_at(move.from_square)
        attacker_value = VALUES[attacker.piece_type]

        score += victim_value * 10 - attacker_value

    if move.promotion:
        score += VALUES[move.promotion]

    if board.gives_check(move):
        score += 50

    return score


def ordered_moves(board):

    moves = list(board.legal_moves)

    moves.sort(
        key=lambda move: move_order_score(board, move),
        reverse=True
    )

    return moves


def quiescence(board, alpha, beta, remaining):

    if board.is_checkmate():
        return -MATE

    if board.is_game_over(claim_draw=True):
        return 0

    if remaining <= 0:
        return evaluate(board)

    in_check = board.is_check()

    if not in_check:

        stand_pat = evaluate(board)

        if stand_pat >= beta:
            return beta

        alpha = max(alpha, stand_pat)

        moves = [
            move for move in ordered_moves(board)
            if board.is_capture(move) or move.promotion
        ]

    else:

        moves = ordered_moves(board)

    for move in moves:

        board.push(move)

        score = -quiescence(
            board,
            -beta,
            -alpha,
            remaining - 1
        )

        board.pop()

        if score >= beta:
            return beta

        alpha = max(alpha, score)

    return alpha


def negamax(board, depth, alpha, beta):

    if board.is_checkmate():
        return -MATE

    if board.is_game_over(claim_draw=True):
        return 0

    if depth == 0:
        return quiescence(
            board,
            alpha,
            beta,
            QUIESCENCE_DEPTH
        )

    best_score = -float("inf")

    for move in ordered_moves(board):

        board.push(move)

        score = -negamax(
            board,
            depth - 1,
            -beta,
            -alpha
        )

        board.pop()

        if score > best_score:
            best_score = score

        alpha = max(alpha, score)

        if alpha >= beta:
            break

    return best_score


def choose_move(board):

    best_move = None
    best_score = -float("inf")

    alpha = -float("inf")
    beta = float("inf")

    for move in ordered_moves(board):

        board.push(move)

        score = -negamax(
            board,
            DEPTH - 1,
            -beta,
            -alpha
        )

        board.pop()

        if score > best_score:
            best_score = score
            best_move = move

        alpha = max(alpha, score)

    return best_move


def main():

    board = chess.Board()

    print("=" * 45)
    print(NAME)
    print("VERSION", VERSION)
    print("=" * 45)

    while True:

        choice = input("Play as White or Black? ").strip().lower()

        if choice in ["white", "w"]:
            human_color = chess.WHITE
            break

        if choice in ["black", "b"]:
            human_color = chess.BLACK
            break

        print("Please enter White or Black.")

    print("\nYou are playing as", "White" if human_color else "Black")
    print("\n", board)

    while not board.is_game_over(claim_draw=True):

        if board.turn == human_color:

            print("\nYour turn!")

            move_text = input("Enter your move: ").strip()

            if move_text.lower() == "quit":
                print("Game ended.")
                return

            try:
                move = board.parse_san(move_text)
                board.push(move)

            except ValueError:
                print("Invalid move! Try again.")
                continue

        else:

            print("\nVENGEANCE IS THINKING...")

            move = choose_move(board)

            if move is None:
                break

            print("VENGEANCE plays:", board.san(move))

            board.push(move)

        print("\n", board)

        if board.is_check():
            print("CHECK!")

    print("\n" + "=" * 45)
    print("GAME OVER")
    print("Result:", board.result(claim_draw=True))
    print("=" * 45)


if __name__ == "__main__":
    main()
