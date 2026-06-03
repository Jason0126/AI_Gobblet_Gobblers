# -*- coding: utf-8 -*-
import time
import copy
from board import Board
               
TIME_LIMIT = 4
#TIME_LIMIT = 20.0
def iterative_deepening(board, player):
    start_time = time.time()
    depth = 1
    best_move = None
    best_value = -float('inf')
    while True:
        try:
            global prune_count
            prune_count = 0  # reset each depth
            val,move = minimax(board, depth, -float('inf'), float('inf'), player, True, start_time)
            print(move,val)
            # 判斷越深層的結果有沒有比較好
            if val > best_value:
                best_value  = val
                best_move   = move
                '''
            if move is not None:
                best_move = move
                '''
            elapsed = time.time() - start_time
            print(f"Depth {depth} completed, prune count: {prune_count}, elapsed time: {elapsed:.2f}s")
            depth += 1
            # 如果已經遇到可以獲勝的步驟，就不用在往下找了
            if best_value >=1000:
                print("Forced win found → stop search.")
                return best_move
        except TimeoutError as t:
            print(f'stop time: {t}')
            break
    return best_move


def minimax(board, depth, alpha, beta, player, state, start_time):
    global prune_count
    # 計算時間
    if time.time() - start_time > TIME_LIMIT:
        stop_time = time.time() - start_time
        raise TimeoutError(stop_time)
    #print(depth)
    # 判斷深度到底或是棋盤到底了，回傳葉節點分數
    if depth == 0 or board.is_game_over():
        return board.evaluate(player), None
    # 找出棋盤能執行的步驟
    legal_moves = board.get_legal_moves(player if state else (2 if player == 1 else 1))
    # 我的回合
    if state:
        max_eval = -float('inf')
        best_move = None
        opponent = 2 if player == 1 else 1
        for move in legal_moves:
            new_board = board.make_move(move, player)
            eval, _ = minimax(new_board, depth - 1, alpha, beta, player, False, start_time)
            if eval > max_eval:
                max_eval = eval
                best_move = move
            alpha = max(alpha, eval)
            if beta <= alpha:
                #print('beta')
                prune_count += 1
                break
        return max_eval, best_move
    # 對方的回合
    else:
        min_eval = float('inf')
        best_move = None
        opponent = 2 if player == 1 else 1
        for move in legal_moves:
            new_board = board.make_move(move, opponent)
            eval, _ = minimax(new_board, depth - 1, alpha, beta, player, True, start_time)
            if eval < min_eval:
                min_eval = eval
                best_move = move
            beta = min(beta, eval)
            if beta <= alpha:
                #print('alpha')
                prune_count += 1
                break
        return min_eval, best_move
 
# 顯示棋盤
def print_board(board):
    for i in range(3):
        for j in range(3):
            print(board.grid[i][j],end=' ')
        print('')   


def run(board,player):
    move = iterative_deepening(board,player)
    return move
