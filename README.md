# Vengeance Engine
A Chess Engine made using python and (Single file, modules imported are, chess module)
# How Vengeance Chess Engine Works

Vengeance is a chess engine programmed in Python. Its job is to think about possible moves and choose the one it thinks is best. It does this by using math, logic, and special algorithms.

First, Vengeance looks at all the legal moves it can make. It then gives each possible chess position a score. It gives points for things like having valuable pieces, controlling the center, attacking enemy pieces, and developing knights and bishops. It also loses points when its pieces are in danger.

Next, Vengeance uses an algorithm called **Negamax** to look ahead at future moves. It checks what could happen after its move and how the opponent might respond. This helps it avoid making moves that look good at first but could cause problems later.

It also uses **Alpha-Beta Pruning**. This helps Vengeance save time by skipping moves that are unlikely to be better than the moves it has already checked. Another algorithm called **Quiescence Search** lets it think longer when there are important captures happening.

Vengeance also checks promising moves, such as captures and checks, before other moves. After comparing the possible positions, it chooses the move with the highest score.

Overall, Vengeance uses several algorithms and scoring systems to make decisions and try to play better chess.
