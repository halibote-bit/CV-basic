import tkinter as tk

def printit():
    print('nihao')

root=tk.Tk()
root.title('你好')



mainmenu=tk.Menu(root)



file_menu=tk.Menu(mainmenu)

file_menu.add_command(label='open',command=printit)



mainmenu.add_cascade(label='文件',menu=file_menu)
mainmenu.add_cascade(label='第一章')


root.config(menu=mainmenu)



root.mainloop()