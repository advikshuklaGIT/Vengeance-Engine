
import chess

NAME = "VENGEANCE ENGINE"
VERSION = "3.0"

SEARCH_DEPTH = 3
QUIESCENCE_DEPTH = 8
MATE_SCORE = 100000

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0
}


def get_material_score(board, color):

    score = 0

    for piece_type in PIECE_VALUES:

        number = len(board.pieces(piece_type, color))
        score += number * PIECE_VALUES[piece_type]

    return score


def get_center_score(board, color):

    score = 0

    center_squares = [
        chess.D4, chess.E4,
        chess.D5, chess.E5,
        chess.C4, chess.F4,
        chess.C5, chess.F5
    ]

    for square in center_squares:

        piece = board.piece_at(square)

        if piece is not None and piece.color == color:
            score += 15

        attackers = board.attackers(color, square)
        score += len(attackers) * 3

    return score


def get_development_score(board, color):

    score = 0

    if color == chess.WHITE:
        starting_squares = [
            chess.B1, chess.G1,
            chess.C1, chess.F1
        ]
    else:
        starting_squares = [
            chess.B8, chess.G8,
            chess.C8, chess.F8
        ]

    for square, piece in board.piece_map().items():

        if piece.color != color:
            continue

        file_number = chess.square_file(square)
        rank_number = chess.square_rank(square)

        center_distance = abs(file_number - 3.5)
        center_distance += abs(rank_number - 3.5)

        if piece.piece_type == chess.KNIGHT:

            score += int((7 - center_distance) * 5)

            if square not in starting_squares:
                score += 10

        elif piece.piece_type == chess.BISHOP:

            score += int((7 - center_distance) * 3)

            if square not in starting_squares:
                score += 10

        elif piece.piece_type == chess.PAWN:

            if color == chess.WHITE:
                advancement = rank_number
            else:
                advancement = 7 - rank_number

            score += advancement * 4

            if file_number == 3 or file_number == 4:
                score += 8

    return score


def get_attack_score(board, color):

    score = 0

    for square, piece in board.piece_map().items():

        if piece.color == color:
            continue

        if piece.piece_type == chess.KING:
            continue

        attackers = board.attackers(color, square)

        if len(attackers) == 0:
            continue

        defenders = board.attackers(not color, square)

        score += 8

        cheapest_attacker = 100000

        for attacker_square in attackers:

            attacker = board.piece_at(attacker_square)

            attacker_value = PIECE_VALUES[attacker.piece_type]

            if attacker_value < cheapest_attacker:
                cheapest_attacker = attacker_value

        target_value = PIECE_VALUES[piece.piece_type]

        if cheapest_attacker <= target_value:
            score += 12

        if len(defenders) == 0:
            score += 20

    return score


def get_hanging_piece_score(board, color):

    score = 0

    for square, piece in board.piece_map().items():

        if piece.color != color:
            continue

        if piece.piece_type == chess.KING:
            continue

        enemy_color = not color

        enemy_attackers = board.attackers(enemy_color, square)
        friendly_defenders = board.attackers(color, square)

        if len(enemy_attackers) > 0 and len(friendly_defenders) == 0:

            score -= 25

            if PIECE_VALUES[piece.piece_type] >= 500:
                score -= 20

    return score


def evaluate(board):

    if board.is_checkmate():
        return -MATE_SCORE

    if board.is_game_over(claim_draw=True):
        return 0

    white_score = 0
    black_score = 0

    white_score += get_material_score(board, chess.WHITE)
    black_score += get_material_score(board, chess.BLACK)

    white_score += get_center_score(board, chess.WHITE)
    black_score += get_center_score(board, chess.BLACK)

    white_score += get_development_score(board, chess.WHITE)
    black_score += get_development_score(board, chess.BLACK)

    white_score += get_attack_score(board, chess.WHITE)
    black_score += get_attack_score(board, chess.BLACK)

    white_score += get_hanging_piece_score(board, chess.WHITE)
    black_score += get_hanging_piece_score(board, chess.BLACK)

    final_score = white_score - black_score

    if board.turn == chess.BLACK:
        final_score = -final_score

    return final_score


def get_move_score(board, move):

    score = 0

    if board.is_capture(move):

        victim = board.piece_at(move.to_square)

        if victim is None:
            victim_value = PIECE_VALUES[chess.PAWN]
        else:
            victim_value = PIECE_VALUES[victim.piece_type]

        attacker = board.piece_at(move.from_square)
        attacker_value = PIECE_VALUES[attacker.piece_type]

        score += victim_value * 10
        score -= attacker_value

    if move.promotion:
        score += PIECE_VALUES[move.promotion]

    if board.gives_check(move):
        score += 50

    return score


def get_ordered_moves(board):

    moves = list(board.legal_moves)

    move_scores = []

    for move in moves:

        score = get_move_score(board, move)

        move_scores.append((score, move))

    move_scores.sort(reverse=True, key=lambda item: item[0])

    ordered_moves = []

    for item in move_scores:
        ordered_moves.append(item[1])

    return ordered_moves


def quiescence(board, alpha, beta, remaining_depth):

    if board.is_checkmate():
        return -MATE_SCORE

    if board.is_game_over(claim_draw=True):
        return 0

    in_check = board.is_check()

    if remaining_depth <= 0 and not in_check:
        return evaluate(board)

    if not in_check:

        stand_pat = evaluate(board)

        if stand_pat >= beta:
            return beta

        if stand_pat > alpha:
            alpha = stand_pat

        moves = []

        for move in get_ordered_moves(board):

            if board.is_capture(move) or move.promotion:
                moves.append(move)

    else:

        moves = get_ordered_moves(board)

    for move in moves:

        board.push(move)

        score = -quiescence(
            board,
            -beta,
            -alpha,
            remaining_depth - 1
        )

        board.pop()

        if score >= beta:
            return beta

        if score > alpha:
            alpha = score

    return alpha


def negamax(board, depth, alpha, beta):

    if board.is_checkmate():
        return -MATE_SCORE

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

    moves = get_ordered_moves(board)

    for move in moves:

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

        if score > alpha:
            alpha = score

        if alpha >= beta:
            break

    return best_score


def choose_move(board):

    best_move = None
    best_score = -float("inf")

    alpha = -float("inf")
    beta = float("inf")

    moves = get_ordered_moves(board)

    for move in moves:

        board.push(move)

        score = -negamax(
            board,
            SEARCH_DEPTH - 1,
            -beta,
            -alpha
        )

        board.pop()

        if score > best_score:
            best_score = score
            best_move = move

        if score > alpha:
            alpha = score

    return best_move


def main():

    board = chess.Board()

    print("=" * 45)
    print(NAME)
    print("VERSION", VERSION)
    print("=" * 45)

    while True:

        choice = input("Play as White or Black? ").strip().lower()

        if choice == "white" or choice == "w":
            human_color = chess.WHITE
            break

        elif choice == "black" or choice == "b":
            human_color = chess.BLACK
            break

        else:
            print("Please enter White or Black.")

    if human_color == chess.WHITE:
        print("\nYou are White.")
    else:
        print("\nYou are Black.")

    print(board)

    while not board.is_game_over(claim_draw=True):

        if board.turn == human_color:

            print("\nYOUR TURN")

            move_text = input("Enter your move: ").strip()

            if move_text.lower() == "quit":
                print("Game ended.")
                return

            if move_text.lower() == "board":
                print(board)
                continue

            if move_text.lower() == "undo":

                if len(board.move_stack) > 0:
                    board.pop()
                    print("Move undone.")
                else:
                    print("There are no moves to undo.")

                print(board)
                continue

            try:
                move = board.parse_san(move_text)
                board.push(move)

            except ValueError:
                print("Invalid move. Try again.")
                continue

        else:

            print("\nVENGEANCE IS THINKING...")

            move = choose_move(board)

            if move is None:
                break

            print("VENGEANCE PLAYS:", board.san(move))

            board.push(move)

        print("\n")
        print(board)

        if board.is_check():
            print("CHECK!")

    print("\n" + "=" * 45)
    print("GAME OVER")
    print("RESULT:", board.result(claim_draw=True))
    print("=" * 45)


if __name__ == "__main__":
    main()
