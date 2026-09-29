
import time
import tkinter as tk
import numpy as np
import numpy as np
from PIL import Image,ImageTk
#from pathlib import Path
from tkinter import filedialog
import tkinter as tk
import cv2
'''
def printit():
    print('nihao')

root=tk.Tk()
root.title('你好')

choose=1


mainmenu=tk.Menu(root)

if choose==1:
    file_menu=tk.Menu(mainmenu)

    file_menu.add_command(label='open',command=printit)

    mainmenu.add_cascade(label='文件',menu=file_menu)
    mainmenu.add_cascade(label='第一章')


if choose==0:
    def file_menu():
        
        file_menu=tk.Menu(mainmenu)

        file_menu.add_command(label='open',command=printit)

mainmenu.add_cascade(label='文件',menu=file_menu)
mainmenu.add_cascade(label='第一章')


root.config(menu=mainmenu)



root.mainloop()'''

'''
from PIL import Image
import numpy as np

frames = []                           # 每一帧 = 一张 PIL.Image
for i in range(60):                   # 生成 60 帧 ≈ 2 秒动画
    arr = np.full((200, 400, 3), 30, dtype=np.uint8)
    arr[60:160, (i * 5) % 400 : (i * 5) % 400 + 80] = (0, 200, 255)
    frames.append(Image.fromarray(arr))

frames[0].save(                       # ★ 第一帧必须用它做"调用者"
    'bouncing.gif',
    save_all=True,                    # 关键开关：不写它就只写第一帧
    append_images=frames[1:],         # 其余帧接在后面
    duration=33,                      # 每帧 33 ms
    loop=0                            # 0 = 无限循环；1 = 放一遍
)
'''
'''
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

W, H, STEP = 600, 200, 6
x, photo = 0, None

root = tk.Tk()
label = tk.Label(root)
label.pack()
root.title('滚动方块')

def tick():
    global x, photo
    # 1. Pillow 造一帧图
    img = Image.new('RGB', (W, H), (30, 30, 30))
    ImageDraw.Draw(img).rectangle([x, 60, x+80, 140], fill=(0, 200, 255))
    # 2. 包成 Tk 能吃的格式
    photo = ImageTk.PhotoImage(img)
    label.configure(image=photo)
    # 3. 推进 + 约下一次的闹钟
    x = (x + STEP) % W
    root.after(33, tick)        # 33ms ≈ 30 FPS

root.after(0, tick)             # 启动
root.mainloop()                 # ★ 阻塞在这里，程序一直活着
'''

'''
image_path=filedialog.askopenfilename(title="choose the pic")
print(image_path)

'''



#[LOCAL_PATH_REDACTED]

#[LOCAL_PATH_REDACTED]



 #File "[LOCAL_PATH_REDACTED]", line 101
  #  a=cv2.imread('[LOCAL_PATH_REDACTED]')
  #[LOCAL_PATH_REDACTED]
  

a=cv2.imread(r'[LOCAL_PATH_REDACTED]')

b,c=a.shape[:2]
print(b,c)