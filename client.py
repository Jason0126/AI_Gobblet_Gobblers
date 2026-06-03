# -*- coding: utf-8 -*-
import socket
import threading
import time
import re
from board import Board
from AI import run,print_board

def countdown(sock,addr):
    print('\n')
    time.sleep(1)
    global num_of_secs
    num_of_secs=5
    while num_of_secs >= -1:
        m, s = divmod(num_of_secs, 60)
        min_sec_format = '{:02d}:{:02d}'.format(m, s)
        print(min_sec_format, end='\r')
        time.sleep(1)
        num_of_secs -= 1
        global times_up
        if num_of_secs == -1:
            message = 'times up!!! you loss.'
            sock.sendto(message.encode('utf-8'), addr)
            break
            
        global stop_threads
        if stop_threads:
            stop_threads = False
            break

# 正則：對手放子、移子
RE_PUT  = re.compile(r"位置為:(\d)-(\d).*大小為:(\d)")
RE_MOVE = re.compile(r"從(\d)-(\d)移動到(\d)-(\d).*大小為:(\d)")
# 正則：換局
RE_NEW_ROUND = re.compile(r"^由(你|對方)開局\s*\(round\s+(\d+)\)$")
def recv(sock, addr):
    '''
    一個UDP連線在接收訊息前必須要讓系統知道所佔埠
    也就是需要send一次，否則win下會報錯
    '''
    global stop_threads
    global times_up
    global you_can_send
    global board
    global player
    sock.sendto(name.encode('utf-8'), addr)
    while True:
        data = sock.recv(1024)
        if (data.decode('utf-8') == '1' and data.decode('utf-8') != 'exit'): # data.decode('utf-8') == '1'開始遊戲
            stop_threads = False
            you_can_send = True
            tc = threading.Thread(target=countdown, args=(sock,addr), daemon=True)
            tc.start()
        if (data.decode('utf-8') == 'valid move!' or data.decode('utf-8') == 'you lose' or 
            data.decode('utf-8') == 'you are winner' or data.decode('utf-8') == 'game over'):
            stop_threads = True
            print(data.decode('utf-8'))
            if data.decode('utf-8') == 'game over':
                break
        else:
            if data.decode('utf-8') != '1':
                output = data.decode('utf-8')
                print(output)
                m_put  = RE_PUT.search(output)
                m_move = RE_MOVE.search(output)
                m_new_round = RE_NEW_ROUND.search(output)
                if m_put:                            # 對手放置棋子
                    i, j, size = map(int, m_put.groups())
                    board.place_piece(i-1, j-1, size-1, 2)
                    #print(f"[同步] 對手放子 ({i},{j}) size={size}")
                    #print(board.piece)
                elif m_move:                        # 對手移動棋子
                    i, j, ii, jj, size = map(int, m_move.groups())
                    board.move_piece(i-1, j-1, ii-1, jj-1)
                    #print(f"[同步] 對手移子 ({i},{j})→({ii},{jj}) size={size}")
                    #print(board.piece)
                elif m_new_round:
                    board = Board()
                    print("重新開始")
            
def send(sock, addr):
    '''
        傳送資料的方法
        引數：
            sock：定義一個例項化socket物件
            server：傳遞的伺服器IP和埠
    '''
    global stop_threads
    global you_can_send
    global num_of_secs
    global board
    global player
    while True:
        if you_can_send:
            #print_board(board)
            #string = input('')
            print("======AI======")
            move = run(board,player)
            action = move[0]
            command  = move[1:]
            print(action)
            print(command)
            print("======AI======")
            if action == 'place':
                string = str(str(command[0]+1)+'-'+str(command[1]+1)+' '+str(command[2]+1))
            else:
                string = str(str(command[0]+1)+'-'+str(command[1]+1)+' '+str(command[2]+1)+'-'+str(command[3]+1))
            if num_of_secs == -1:
                continue
            else:
                message = name + ' : ' + string
                data = message.encode('utf-8')
                sock.sendto(data, addr)
                board = board.make_move(move, player)
                print(string)
                print("======AI======")
                #print(board.piece)
            you_can_send = False
            if string.lower() == 'EXIT'.lower():
                break

            
def main():
    '''
        主函式執行方法，通過多執行緒來實現多個客戶端之間的通訊
    '''
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #server = ('127.0.0.1',8889) 
    server = ('203.64.95.116',11180)
    tr = threading.Thread(target=recv, args=(s, server), daemon=True)
    ts = threading.Thread(target=send, args=(s, server))
    tr.start()
    ts.start()
    tr.join()
    s.shutdown(2)
    s.close()
if __name__ == '__main__':
    print("-----歡迎來到本局遊戲,退出遊戲請輸入'EXIT(不分大小寫)'-----")
    name = 'F113151115'
    print('-----------------%s------------------' % name)
    board = Board()
    player = 1
    stop_threads = False
    times_up = False
    you_can_send = False
    num_of_secs = 100
    main()