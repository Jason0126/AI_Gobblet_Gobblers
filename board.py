# -*- coding: utf-8 -*-
import copy
class Board:
    def __init__(self):
        # 棋盤 3x3x3
        self.grid = [[[0 for _ in range(3)] for _ in range(3)] for _ in range(3)]
        # 能用得棋子
        self.piece = [[2,2,2],
                      [2,2,2]]
    # 回傳特定格子(i,j)最上層的棋子
    def top_piece(self,i,j):
        top_z = -1
        player = 0
        for z in reversed(range(3)):
            if self.grid[i][j][z] != 0:
               top_z = z 
               player = self.grid[i][j][z]
               break
        return top_z,player
    # 放棋子動作
    def place_piece(self,i,j,z,player):
        self.grid[i][j][z] = player
        self.piece[player-1][z] -= 1
    # 移動棋子動作
    def move_piece(self,i,j,ii,jj):
        z,player = self.top_piece(i, j)
        self.grid[ii][jj][z] = player
        self.grid[i][j][z] = 0
    # 根據move的指令，執行相對應動作
    def make_move(self,move,player):
        new_board = copy.deepcopy(self)
        if move[0] == 'place':
            _,i,j,z = move
            new_board.place_piece(i, j, z, player)
        else:
            _,i,j,ii,jj = move
            new_board.move_piece(i, j, ii, jj)
        return new_board
    # 回傳棋盤上能執行的動作，包括放置和移動
    def get_legal_moves(self, player):
        #print(f'Player : {player}')
        move = []
        # 放置
        for i in range(3):
            for j in range(3):
                for z in reversed(range(3)):
                    if self.grid[i][j][z] != 0 :
                        break
                    elif self.piece[player-1][z] == 0:
                        continue
                    move.append(('place',i,j,z))
        # 移動
        for i in range(3):
            for j in range(3):
                for ii in range(3):
                    for jj in range(3):
                        if (i == ii) and (j == jj):
                            continue
                        else:
                            top_z,top_player = self.top_piece(i, j) # 取舊格子最上面的棋子
                            if top_z != -1 and player == top_player: # 判斷舊格子是有棋子的，並且是我方的
                                top_zz,top_playerr = self.top_piece(ii, jj) # 取新格子最上面的棋子
                                if top_zz == -1: # 表示新格子沒有被放棋子
                                    move.append(('move',i,j,ii,jj))
                                elif top_z > top_zz and player != top_playerr: # 判斷新格子的棋子比較小，並且是對手的
                                    move.append(('move',i,j,ii,jj)) 
        return move 
    # 判斷特定玩家是否獲勝 
    def is_winner(self,player):
        lines = []
        # 取得每條 直線 橫線 斜線 的最上面棋子
        for i in range(3):
            lines.append([self.top_piece(i, j) for j in range(3)])
            lines.append([self.top_piece(j, i) for j in range(3)])
        lines.append([self.top_piece(i, i) for i in range(3)])
        lines.append([self.top_piece(i, 2 - i) for i in range(3)])
        # 判斷一條線上是否有三個player的棋子
        for line in lines:
            if all(p != 0 and p == player for (_,p) in line):
                return True
        return False
    # 判斷這個棋盤是否結束了
    def is_game_over(self):
        return self.is_winner(1) or self.is_winner(2)
    # 計算當前棋盤對特定玩家的分數
    def evaluate(self, player):
        opponent = 2 if player == 1 else 1
        # 有連線直接回傳結果
        if self.is_winner(player):
            return 1000
        if self.is_winner(opponent):
            return -10000
         
        score = 0
        lines = []
        # 直線 橫線
        for i in range(3):
            lines.append([self.top_piece(i, j) for j in range(3)])
            lines.append([self.top_piece(j, i) for j in range(3)])
        # 斜線
        lines.append([self.top_piece(i, i) for i in range(3)])
        lines.append([self.top_piece(i, 2 - i) for i in range(3)])
        # 判斷每條路線上的分數
        for line in lines:
            #print(line)
            player_count = sum(1 for (_,p) in line if p != 0 and p == player)
            opponent_count = sum(1 for (_,p) in line if p != 0 and p == opponent)
            # 路線上只有自己的棋子沒有對手的
            if player_count > 0 and opponent_count == 0:
                # 有兩個棋子表示要連線了，分數加多一點
                if player_count == 2:
                    score += 10
                # 只有一個棋子，分數加少一點
                elif player_count == 1:
                    score += 1
            # 路線上只有對手的棋子
            if opponent_count > 0 and player_count == 0:
                # 當對手兩個連在一起，表示要輸了，分數扣多一點
                if opponent_count == 2:
                    score -= 10
                # 對手只有一個時，可以扣少一點點
                elif opponent_count == 1:
                    score -= 1
        #print(score)
        return score