import numpy as np
from PIL import Image,ImageTk
#from pathlib import Path
from tkinter import filedialog
import tkinter as tk


#image_path=Path(__file__).resolve().parent.parent/'images'/'shared'/


def ask_file_return_data():
    image_path=filedialog.askopenfilename(title="choose the pic")
    if not image_path :
        return None
   
    else:     
        image_data_raw=Image.open(image_path).convert('RGB')
        image_data=np.array(image_data_raw)
        
        return image_data
    

    
def image_move_up():
    image_data=ask_file_return_data()
    if image_data is None:
        return None 

    root=tk.Tk()
    [a,b,c]=image_data.shape

    root.geometry(f'{a}x{b}')
    labelimage=tk.Label(root)
    labelimage.pack()
    photo=None
    
    def move_motion():
        
        nonlocal image_data, photo 
        if image_data is None:
           return None  
                            
        a=image_data[0:1,:,:]
        b=image_data[1:,:,:]
        image_data=np.concatenate([b,a],axis=0)
        imagenew=Image.fromarray(image_data)
        photo=ImageTk.PhotoImage(imagenew)
        labelimage.configure(image=photo)
        root.after(10,move_motion)

    move_motion()
    root.mainloop()




def image_move_right():
    image_data=ask_file_return_data()
    if image_data is None:
        return None 

    root=tk.Tk()
    [a,b,c]=image_data.shape

    root.geometry(f'{a}x{b}')
    labelimage=tk.Label(root)
    labelimage.pack()
    photo=None
    
    def move_motion():
        nonlocal image_data, photo   
                            
        a=image_data[:,0:1,:]
        b=image_data[:,1:,:]
        image_data=np.concatenate([b,a],axis=1)
        imagenew=Image.fromarray(image_data)
        photo=ImageTk.PhotoImage(imagenew)
        labelimage.configure(image=photo)
        root.after(10,move_motion)

    move_motion()
    root.mainloop()

def image_move_togeter():
    image_move_up()
    image_move_right()
    







if __name__=='__main__'   :
   image_move_togeter()











