import numpy as np
import PIL as pl
from pathlib import Path
from tkinter import askopenfile
import thinter as tk

image_path=Path(__file__).resolve().parent()/'images'/'shared'/


def ask_open_file():
    image_path=askopenfile.()
    if image_path ==0:
        return 'path_wrong'


def image_move()
