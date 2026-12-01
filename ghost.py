import tuke_openlab 
import threading
import time 
from tuke_openlab.lights import Color 
LEN = 27 
LOGIN = tuke_openlab.simulation_env("daria101010")
REAL = tuke_openlab.production_env()
X0, DX = 60, 31
Y0, DY = 200, 80
last_decay = time.time()
static_seen = {}
STATIC_N = 30
curent_path=0

openlab = tuke_openlab.Controller(LOGIN)
MAX_PATH = 7
path = []
hot_lamp ={}
room_is_hot = False 
INDIGO = Color(r=75, g=0, b=130)
RESET_MAP = 30 * 60
last_reset = time.time()


def find_lamp(x, y):
    idx = round((x - X0) / DX)
    lane = round((y - Y0) / DY)
    if 0 <= idx < LEN and 0 <= lane < 3:
        return 1 + lane * LEN + idx 
    return None


def is_static(x, y):

    global last_decay
    now = time.time()

    if now - last_decay > 60:   
        for k in list(static_seen):
            static_seen[k] //= 2
            if static_seen[k] == 0:
                del static_seen[k]
        last_decay = now
    k = (x // 30, y // 30)
    static_seen[k] = static_seen.get(k, 0) + 1
    return static_seen[k] > STATIC_N


def show_ghost(ghost): 
    print("def show_ghost")
    hide_heatmap()
    for lamp in ghost: 
        openlab.lights.set_color([lamp], INDIGO, fade=500)
        time.sleep(5)
    openlab.lights.set_color(range(1, 81), Color(), fade = 500)
    show_hotmap()
    print("hot map shown") 
    time.sleep(5)
    hide_heatmap()

def show_hotmap(): 
    global room_is_hot
    if not hot_lamp: 
        return 
    hotter = max(hot_lamp.values())
    for lamp, n in hot_lamp.items(): 
        light = max(10, 255*n// hotter)
        openlab.lights.set_color([lamp], Color(g=light), fade = 500)
    room_is_hot = True

def hide_heatmap(): 
    global room_is_hot 
    if hot_lamp: 
        openlab.lights.set_color(list(hot_lamp), Color(), fade = 500)
    room_is_hot = False 

def reset_count(): 
    global last_reset
    if room_is_hot: 
        hide_heatmap()
    hot_lamp.clear()
    last_reset = time.time()

def on_movement(data):
    global curent_path
    positions = data["positions"]
    for x, y in positions:
            print(f"{x, y}")
            lamp = find_lamp(x, y)

            if lamp is None:
             continue
            if is_static(x, y): 
                 continue
            print("def find_lamp") 
            hot_lamp[lamp] = hot_lamp.get(lamp, 0) + 1
            if lamp in path [-4:]:
                continue 
            path.append(lamp)
            curent_path+=1
                
            print(f"path_append: {curent_path}")
            print(f"{path}")
                      

            if len(path) >= MAX_PATH:
                    
                    ghost = path[::-1]
                    path.clear() 
                    curent_path = 0
                    print(f"path drowed: {ghost}") 
                    threading.Thread(target=show_ghost, args=(ghost,), daemon=True).start()
                    
        

    now = time.time()

    if now - last_reset > RESET_MAP: 
                        reset_count()

if __name__ == "__main__": 
    cams = tuke_openlab.Controller(tuke_openlab.production_env())
    cams.movement_tracker.on_movement(on_movement)
    cams.loop_forever()
