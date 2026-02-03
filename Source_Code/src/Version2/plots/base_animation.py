from manim import *
import numpy as np
import os
import shutil
import pandas as pd
# open media/videos/1080p60/AxesScene.mp4

# Configure the camera resolution and FPS directly in the script
config.pixel_width = 3840
config.pixel_height = 2160
config.frame_rate = 60

class ScreePlot(Scene):
    def construct(self):
        self.slide1()
    
    def create_axes(self):

        self.ax = Axes(
            x_range=[0, 10],
            y_range=[0, 10],
            x_length=6,
            y_length=6,
            axis_config={"include_tip": False},
            )

        # Create x and y labels with visible spaces
        self.x_label = Text("Factor Number", font="Times New Roman").set(height=0.2).next_to(self.ax.x_axis, DOWN, buff=0.10)
        self.y_label = Text("Eigenvalue", font="Times New Roman").set(height=0.3).rotate(90 * DEGREES).next_to(self.ax.y_axis, LEFT, buff=0.10)


        animations = AnimationGroup(
            Create(self.ax),
            Create(self.x_label),
            Create(self.y_label),
            lag_ratio=0.4  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)

    def plotbars(self):
        


def delete_all_except_one(folder_path, exception_filename):
    # List all files in the folder
    files = os.listdir(folder_path)
    
    # Iterate through the files
    for file in files:
        # Get the full file path
        file_path = os.path.join(folder_path, file)
        
        # Check if the file is not the exception file and is indeed a file (not a directory)
        if file != exception_filename and os.path.isfile(file_path):
            # Delete the file
            os.remove(file_path)



if __name__ == "__main__":
 
    
    folder_path = "media/videos/2160p60/partial_movie_files/ScreePlot/"
    if os.path.exists(folder_path) and os.path.isdir(folder_path):
        exception_filename = 'partial_movie_file_list.txt'
        delete_all_except_one(folder_path, exception_filename)

    df = pd.DataFrame()
    scene = ScreePlot()
    scene.render()
    from os import system    

    path = "media/videos/2160p60/ScreePlot.mp4"
    command = f"open {path}"
    system(command)
