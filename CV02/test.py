'''import tkinter as tk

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


a=1
b=2
c=3
d=a+b
d=0
print(d)