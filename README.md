# Vengeance Engine
A Chess Engine made using python and (Single file, modules imported are, chess module)
# CREATING THE ENGINE
I created a Python chess engine called Vengeance Engine. The goal of my project was to make a computer that could play chess by thinking ahead, attacking pieces, defending itself, and controlling the board.

First, I used a Python library called python-chess. This library handles the chess rules, legal moves, and board positions. Then, I created a system that gives every chess piece a value. For example, a queen is worth 900 points, while a pawn is worth 100 points.

Next, I built an evaluation system. It helps Vengeance decide whether a chess position is good or bad. It looks at things like attacking enemy pieces, controlling the center, and developing knights and bishops.

I also added a search algorithm called Negamax with Alpha-Beta Pruning. This allows Vengeance to look ahead at possible moves and choose a better one.

Finally, I created a system that lets the player choose to play as White or Black and enter moves using chess notation. (UCI)

Creating Vengeance taught me how computers can use math, logic, and algorithms to make decisions. 
