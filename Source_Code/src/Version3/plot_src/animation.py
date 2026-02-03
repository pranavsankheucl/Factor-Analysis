from manim import *
import os
import numpy as np


class PPGSeminar(Scene):
  
    def construct(self):
        # self.camera.background_color = WHITE
        self.setup()
        self.sanitation()
        self.housing()
        self.cooking_fuel()
        self.electricity()
        self.education()
        self.undernourished()
        # self.slide_2()

    def setup(self):
        self.percentages = np.array([0.75, 0.81, 0.91, 0.52, 0.54, 0.58])
        self.angles = 360 * self.percentages  # Convert percentage to angle in degrees
        self.colors = ["#538196", "#867E32" ,"#906C57", "#363945", "#DBA40E", "#D5BA90", "#719F1E"]

        # Create the circle at the left side of the screen
        self.circle = Circle(radius=1, color=WHITE, fill_opacity=0.8)
        # main_circle_animation = Create(self.circle)

        # animations = AnimationGroup(
        #             main_circle_animation,
        #             lag_ratio=0.5
        # )
        
        self.play(Create(self.circle))


    def sanitation(self):    

        # Define the percentage for sectors (can adjust this value)
        # First AnnularSector (diagonally to the top middle of the screen)
        sanitation_sector = AnnularSector(
            inner_radius=0,
            outer_radius=1,
            angle=self.angles[0] * DEGREES,
            start_angle=0 * DEGREES,
            color=WHITE,
            fill_opacity=0.8
        ).move_to(self.circle.get_center())  # Position sector at the center of the circle
        
        # move_sanitation_sector = sanitation_sector.animate.move_to(self.circle.get_center())
        sanitation_animation = sanitation_sector.animate.shift(2.6*UP + LEFT * 4).set_fill(color=self.colors[0], opacity=0.8)
        
        sanitation_text = Text(f"75% Lack Adequate Sanitation", font="Times New Roman").set(height=0.2).next_to(sanitation_sector, DOWN, buff=0.2)
        sanitation_text_animation = sanitation_text.animate.shift(2.6*UP + LEFT * 4)        

        animations = AnimationGroup(
                    # Create(sanitation_sector),
                    # move_sanitation_sector,
                    sanitation_animation,
                    sanitation_text_animation,
                    lag_ratio=0.7
        )

        # Play the grouped animations
        self.play(animations)
    
    def housing(self):

        # Second AnnularSector (horizontal to the middle of the screen)
        housing_sector = AnnularSector(
            inner_radius=0,
            outer_radius=1,
            angle=self.angles[1] * DEGREES,
            start_angle=0 * DEGREES,
            color=WHITE,
            fill_opacity=0.8
        ).move_to(self.circle.get_center())  # Position sector at the center of the circle

        housing_text = Text(f"80% Lack Adequate Housing ", font="Times New Roman").set(height=0.2).next_to(housing_sector, DOWN, buff=0.2)
        housing_animation = housing_sector.animate.shift(LEFT * 4).set_fill(color=self.colors[1], opacity=0.8)
        housing_text_animation = housing_text.animate.shift(LEFT * 4)

        animations = AnimationGroup(
                    housing_animation,
                    housing_text_animation,
                    lag_ratio=0.7
        )

        # Play the grouped animations
        self.play(animations)


    def cooking_fuel(self):                    
        # Third AnnularSector (diagonally to the bottom middle of the screen)
        cooking_fuel_sector = AnnularSector(
            inner_radius=0,
            outer_radius=1,
            angle=self.angles[2] * DEGREES,
            start_angle=0 * DEGREES,
            color=WHITE,
            fill_opacity=0.8
        ).move_to(self.circle.get_center())  # Position sector at the center of the circle

        cooking_fuel_text = Text(f"90% Lack Adequate Cooking Fuel ", font="Times New Roman").set(height=0.2).next_to(cooking_fuel_sector, DOWN, buff=0.2)
        cooking_fuel_animation = cooking_fuel_sector.animate.shift(2.6*DOWN + LEFT * 4).set_fill(color=self.colors[2], opacity=0.8)
        cooking_fuel_text_animation = cooking_fuel_text.animate.shift(2.6*DOWN + LEFT * 4)

        animations = AnimationGroup(
                    cooking_fuel_animation,
                    cooking_fuel_text_animation,
                    lag_ratio=0.7
        )

        # Play the grouped animations
        self.play(animations)



    def electricity(self):            

        electricity_sector = AnnularSector(
            inner_radius=0,
            outer_radius=1,
            angle=self.angles[3] * DEGREES,
            start_angle=0 * DEGREES,
            color=WHITE,
            fill_opacity=0.8
        ).move_to(self.circle.get_center())  # Position sector at the center of the circle

        electricity_text = Text(f"Over 50% Lack electricity", font="Times New Roman").set(height=0.2).next_to(electricity_sector, DOWN, buff=0.2)
        electricity_animation = electricity_sector.animate.shift(2.6*UP + RIGHT * 4).set_fill(color=self.colors[3], opacity=0.8)
        electricity_text_animation = electricity_text.animate.shift(2.6*UP + RIGHT * 4)

        animations = AnimationGroup(
                    electricity_animation,
                    electricity_text_animation,
                    lag_ratio=0.7
        )

        # Play the grouped animations
        self.play(animations)


    def education(self):            

        education_sector = AnnularSector(
            inner_radius=0,
            outer_radius=1,
            angle=self.angles[4] * DEGREES,
            start_angle=0 * DEGREES,
            color=WHITE,
            fill_opacity=0.8
        ).move_to(self.circle.get_center())  # Position sector at the center of the circle

        education_text = Text(f"50% in Households with No One Completing 6 Years of Schooling", font="Times New Roman").set(height=0.2).next_to(education_sector, DOWN, buff=0.2)
        education_animation = education_sector.animate.shift(RIGHT * 4).set_fill(color=self.colors[4], opacity=0.8)
        education_text_animation = education_text.animate.shift(RIGHT * 4)

        animations = AnimationGroup(
                    education_animation,
                    education_text_animation,
                    lag_ratio=0.7
        )

        # Play the grouped animations
        self.play(animations)


    def undernourished(self):            

        undernourised_sector = AnnularSector(
            inner_radius=0,
            outer_radius=1,
            angle=self.angles[5] * DEGREES,
            start_angle=0 * DEGREES,
            color=WHITE,
            fill_opacity=0.8
        ).move_to(self.circle.get_center())  # Position sector at the center of the circle

        undernourised_text = Text(f"60% in Households with atleast 1 undernourised", font="Times New Roman").set(height=0.18).next_to(undernourised_sector, DOWN, buff=0.2)
        undernourised_animation = undernourised_sector.animate.shift(2.6*DOWN + RIGHT * 4).set_fill(color=self.colors[5], opacity=0.8)
        undernourised_text_animation = undernourised_text.animate.shift(2.6*DOWN + RIGHT * 4)

        animations = AnimationGroup(
                    undernourised_animation,
                    undernourised_text_animation,
                    lag_ratio=0.7
        )

        # Play the grouped animations
        self.play(animations)

        # undernourished_sector = AnnularSector(
        #     inner_radius=0,
        #     outer_radius=1,
        #     angle=self.angles[5] * DEGREES,
        #     start_angle=0 * DEGREES,
        #     color=self.colors[5],
        #     fill_opacity=0.8
        # ).move_to(self.circle.get_center())  # Position sector at the center of the circle

        # undernourished_text = Text(f"60% in Households with Atleast 1 Undernourised", font="Times New Roman").set(height=0.2).next_to(undernourished_sector, DOWN, buff=0.2)
        # undernourished_animation = undernourished_sector.animate.shift(2.6*DOWN + RIGHT * 4)
        # undernourished_text_animation = undernourished_text.animate.shift(2.6*DOWN + RIGHT * 4)

        # animations = AnimationGroup(
        #             undernourished_animation,
        #             undernourished_text_animation,
        #             lag_ratio=0.7
        # )

        # # Play the grouped animations
        # self.play(animations)

        
from manim import *
import numpy as np
import os
import shutil
# open media/videos/1080p60/AxesScene.mp4

# Configure the camera resolution and FPS directly in the script
config.pixel_width = 3840
config.pixel_height = 2160
config.frame_rate = 60
config.output_format = "mov"

class ChildMortality(MovingCameraScene):

    def construct(self):
        self.set_colors()
        
        self.slide1()
        # self.prep_for_slide2()
        self.slide2()
        self.slide3()
        self.slide4()
        self.slide5()
        self.slide6()

    def set_colors(self):
        self.year2000_circle_color = "#778da9"
        self.year2022_circle_color = "#415a77"
        self.sector_color          = "#ffafcc"

    def slide1(self):
        self.year_2022_circle = Circle(radius=2, color=self.year2022_circle_color).move_to(ORIGIN)  # create a circle
        self.year_2022_circle.set_fill(self.year2022_circle_color, opacity=0.5)  # set the color and transparency

        self.text_2022_year = Text("2022", font="Times New Roman").set(height=0.3).move_to(LEFT*5 + UP*2)
        self.text_2022_val = Text("5 Million", font="Times New Roman").set(height=0.3).next_to(self.year_2022_circle, DOWN, buff=0.3)

        self.title_text   = Text("Child Mortality", font="Times New Roman").set(height=0.5).shift(UP*3)

        # Group the animations so they happen simultaneously
        self.play(Create(self.title_text))
        animations = AnimationGroup(
            Create(self.year_2022_circle),
            AddTextLetterByLetter(self.text_2022_val),
            AddTextLetterByLetter(self.text_2022_year),

            lag_ratio=0.5  # Optional: add a slight delay between animations
        )

        # Play the grouped animations
        self.play(animations)
       


    def slide2(self):
        # self.remove(self.ax, self.year_2000_circle, self.x_label, self.y_label, self.text_2000, self.x_label_1, self.x_label_2)
        # self.remove(self.year_2000_circle, self.text_2000_val, self.text_2000_year, self.text_2022_val, self.text_2022_year)

        # year_2022_circle_animation = self.year_2022_circle.animate.move_to(ORIGIN + LEFT).scale(3)
    
        # text_2022_circle_animation = self.text_2022_year.animate.to_corner(UL).set(height=0.4)

        self.pie_slice = AnnularSector(inner_radius=0,
                outer_radius=2,
                angle= 144 * DEGREES,
                start_angle=0 * DEGREES,
                fill_color=self.sector_color,
                fill_opacity=0.4,
                stroke_width=0,
                arc_center=ORIGIN
                )
        


        legend_square = Square(side_length=0.5, fill_color=self.sector_color, fill_opacity=0.8, stroke_width=0)
        legend_text = Text("Preventable &\nCurable Diseases").set(height=0.5).next_to(legend_square, RIGHT, buff=0.2)
        self.legend = VGroup(legend_square, legend_text).arrange(RIGHT, buff=0.2)
        self.legend.to_corner(UR).shift(DOWN * 1 * 0.5)
        self.legend.shift(LEFT)

        self.percentage_text = Text("40%", font="Times New Roman").set(height=0.3).move_to(ORIGIN + UP*1.2 + RIGHT*0.2)

        # removal_animations = AnimationGroup(
        #     FadeOut(self.year_2000_circle),
        #     FadeOut(self.text_2000_val),
        #     FadeOut(self.text_2000_year),
        #     FadeOut(self.text_2022_val),
        #     lag_ratio=0.1  # Optional: add a slight delay between fade outs
        # ) 

        animations = AnimationGroup(
            FadeOut(self.title_text),
            FadeOut(self.text_2022_val),

            GrowFromCenter(self.pie_slice),
            FadeIn(self.legend),
            AddTextLetterByLetter(self.percentage_text),
            lag_ratio = 0.2
        )

        self.play(animations)

    def slide3(self):
        
        # Diarrhoea = Text("Diarrhoea", font="Times New Roman").set(height=0.2).align_to(self.legend.get_center(), DOWN*2).set_color(RED)
        # Malaria = Text("Malaria", font="Times New Roman").set(height=0.2).align_to(Diarrhoea.get_left(), LEFT + DOWN)
        # Pneumonia = Text("Pneumonia", font="Times New Roman").set(height=0.2).align_to(Malaria.get_left(), LEFT + DOWN*2)


        self.Diarrhoea_text = Text("Diarrhoea", font="Times New Roman").set(height=0.25).next_to(self.legend, DOWN, buff=1).shift(LEFT*0.6).shift(DOWN)
        self.Malaria_text   = Text("Malaria", font="Times New Roman").set(height=0.25).next_to(self.Diarrhoea_text, DOWN, buff=0.3).align_to(self.Diarrhoea_text.get_left(), LEFT)
        self.Pneumonia_text = Text("Pneumonia", font="Times New Roman").set(height=0.25).next_to(self.Malaria_text, DOWN, buff=0.3).align_to(self.Malaria_text.get_left(), LEFT)

        animations = AnimationGroup(
            AddTextLetterByLetter(self.Diarrhoea_text),
            AddTextLetterByLetter(self.Malaria_text),
            AddTextLetterByLetter(self.Pneumonia_text),
            lag_ratio=0.1
            )
        self.play(animations)


    def slide4(self):
        Diarrhoea_animation = AnimationGroup
        final_diarrhoea_text = Text("Diarrhoea killed 450,000 children in 2022", font="Times New Roman").set(height=0.25).move_to(UP*3 + ORIGIN).scale(1.5)

        

        animations = AnimationGroup(

            FadeOut(self.Malaria_text),
            FadeOut(self.Pneumonia_text),
            FadeOut(self.pie_slice),
            FadeOut(self.percentage_text),
            FadeOut(self.legend),
            FadeOut(self.text_2022_year),
            FadeOut(self.year_2022_circle),
            self.Diarrhoea_text.animate.move_to(UP*3 + ORIGIN).scale(1.2),
            Transform(self.Diarrhoea_text, final_diarrhoea_text),
            lag_ratio = 0.1
            )
    
        self.play(animations)

    def slide5(self):
        
        zambia_chlorine        = AnnularSector(inner_radius=1, outer_radius=1.5,  start_angle=0, angle=2 * PI, color=WHITE, arc_center=ORIGIN + LEFT*3.5)
        zambia_chlorine.set_fill(color=BLACK, opacity=0)
        zambia_chlorine.set_stroke(color=WHITE, width=2)
        zambia_chlorine_shaded = AnnularSector(inner_radius=1, outer_radius=1.5,  start_angle=0, angle=PI/10, color="#ffbe0b", arc_center=ORIGIN + LEFT*3.5)


        zambia_text = Text("Bleach is made available at $0.31 in Zambia.\nYet only 10% of the families use it.", font="Times New Roman").set(height=0.50).next_to(zambia_chlorine, DOWN*2)
        

        animations = AnimationGroup(
            Create(zambia_chlorine),
            Create(zambia_chlorine_shaded),
            Create(zambia_text),
            lag_ratio = 0.1
            )
    
        self.play(animations)

    def slide6(self):
        india_ors              = AnnularSector(inner_radius=1, outer_radius=1.5, angle=2 * PI, color=WHITE, arc_center=ORIGIN + RIGHT*3.5)
        india_ors.set_fill(color=BLACK, opacity=0)
        india_ors.set_stroke(color=WHITE, width=2)
        india_ors_shaded       = AnnularSector(inner_radius=1, outer_radius=1.5, angle=4 * PI/3, color="#ffbe0b", arc_center=ORIGIN + RIGHT*3.5)
        india_ors_text = Text("Diarrhoea is easily treated by ORS and is practically free.\nYet 66% of children under five with Diarrhoea were\nnot given ORS in India..", font="Times New Roman").set(height=0.75).next_to(india_ors, DOWN*2)
        animations = AnimationGroup(
            Create(india_ors),
            Create(india_ors_shaded),
            Create(india_ors_text),
            lag_ratio = 0.05
            )
        self.play(animations)

class Hunger_Poverty(Scene):

    def construct(self):
        self.slide1()
        self.slide2()
        self.slide3()

    def slide1(self):

        self.poverty_circle = Circle(radius=1.5, color="#175873", fill_opacity=0.9).move_to(ORIGIN + LEFT*3)  # create a circle
        self.hunger_circle = Circle(radius=1.5, color="#87ACA3", fill_opacity=0.9).move_to(ORIGIN + RIGHT*3)  # create a circle

        # self.text_poverty_circle = Text("Poverty", font="Times New Roman").set(height=0.2).next_to(self.poverty_circle, DOWN, buff=0.2)
        # self.text_hunger_circle = Text("Hunger", font="Times New Roman").set(height=0.2).next_to(self.hunger_circle, DOWN, buff=0.2)

        self.text_poverty_circle = Text("Poverty", font="Times New Roman").set(height=0.5).move_to(self.poverty_circle.get_center())
        self.text_hunger_circle = Text("Hunger", font="Times New Roman").set(height=0.5).move_to(self.hunger_circle.get_center())



        self.equilibrium_sign = MathTex(r"\rightleftharpoons").set(width=1)
        # equilibrium_sign.move_to(ORIGIN)  # Position at origin
        # equilibrium_sign_animation = self.equilibrium_sign.animate.scale(5)
        

        animations = AnimationGroup(
            Create(self.poverty_circle),
            AddTextLetterByLetter(self.text_poverty_circle),

            Create(self.hunger_circle),
            AddTextLetterByLetter(self.text_hunger_circle),
            # Create(equilibrium_sign),
            GrowFromCenter(self.equilibrium_sign),
            lag_ratio=0.5  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)


    def slide2(self):
        poverty_circle_fadedout      = self.poverty_circle.animate.shift(LEFT * 3).fade(1)
        hunger_circle_fadeout        = self.hunger_circle.animate.shift(LEFT * 3).fade(1)
        text_poverty_circle_fadeout  = self.text_poverty_circle.animate.shift(LEFT*3).fade(1)
        text_hunger_circle_fadeout   = self.text_hunger_circle.animate.shift(LEFT*3).fade(1)
        equilibrium_sign_fadeout     = self.equilibrium_sign.animate.shift(LEFT * 3).fade(1)


        self.china_map = ImageMobject("china.png").scale(0.2).move_to(UP*2 + LEFT * 5)  # Load and scale China map image
        # china_map.move_to(RIGHT * 4)  # Start off-screen to the right
        # china_map_animation = china_map.animate.shift(UP*4 + LEFT * 6)


        self.rice = ImageMobject("rice.png").scale(0.4).move_to(UP + LEFT * 2)  # Move to a set position
        self.wheat = ImageMobject("wheat.png").scale(0.4).move_to(UP + RIGHT * 2)  # Move to a set position

        # rice_animation = rice.animate.shift(ORIGIN + LEFT * 2)       # Start off-screen to the right
        # wheat_animation = wheat.animate.shift(ORIGIN + RIGHT * 2)     # Start off-screen slightly further right

        # rice_animation = rice.animate.move_to(ORIGIN + LEFT * 2)  # Move to a set position
        # wheat_animation = wheat.animate.move_to(ORIGIN + RIGHT * 2)  # Move to a set position

        animations = AnimationGroup(
            poverty_circle_fadedout,
            hunger_circle_fadeout,
            equilibrium_sign_fadeout,
            text_poverty_circle_fadeout,
            text_hunger_circle_fadeout,          
            # china_map_animation,
            GrowFromCenter(self.china_map),
            GrowFromCenter(self.rice),
            GrowFromCenter(self.wheat),

            lag_ratio=0.1  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)



    def slide3(self):
        shrink_rice = self.rice.animate.scale(0.4)
        shrink_wheat = self.wheat.animate.scale(0.4)

        self.meat = ImageMobject("meat.png").scale(0.7).move_to(ORIGIN + LEFT * 2 + DOWN*2)  # Move to a set position
        self.shrimp = ImageMobject("shrimp.png").scale(0.4).move_to(ORIGIN + RIGHT * 2 + DOWN * 2)  # Move to a set position


        animations = AnimationGroup(
            shrink_rice,
            shrink_wheat,
            GrowFromCenter(self.meat),
            GrowFromCenter(self.shrimp),
            lag_ratio=0.4  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)



class Sugarcane_farmers(Scene):

    def construct(self):
        self.slide1()
        self.slide2()
        self.slide3()
        self.slide4()

    def slide1(self):

        self.india_map = ImageMobject("India.png").scale(0.2).move_to(UP*2 + LEFT * 6)  # Load and scale China map image

        self.sugarcane = ImageMobject("sugarcane.png").set_height(4).move_to(ORIGIN)

        animations = AnimationGroup(
            GrowFromCenter(self.india_map),
            GrowFromCenter(self.sugarcane),

            lag_ratio=0.4  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)


    def slide2(self):
        
        self.cash = ImageMobject("cash.png").set_height(4).move_to(ORIGIN)
        transform_cane_to_cash = ReplacementTransform(self.sugarcane, self.cash)

        animations = AnimationGroup(
            transform_cane_to_cash,
            lag_ratio=0.4  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)


    def slide3(self):
        self.pre_harvest_IQ_bar = Rectangle(width=0.5, height=2, color=BLUE, fill_opacity=0.8).move_to(LEFT * 3.0)
        self.pre_harvest_IQ_text = Text(f"Pre-Harvest IQ", font="Times New Roman").set(height=0.2).next_to(self.pre_harvest_IQ_bar, UP, buff=0.2)
        # Create the animation for the rectangle changing its height and moving to the right


        # Create the animation for the rectangle moving to the right and scaling to a shorter width
        animations = AnimationGroup(
            Create(self.pre_harvest_IQ_bar),
            AddTextLetterByLetter(self.pre_harvest_IQ_text),
            lag_ratio=0.4  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)

    def slide4(self):
        self.post_harvest_IQ_bar = Rectangle(width=0.5, height=1.25, color=BLUE, fill_opacity=0.8).move_to(0.375*DOWN + RIGHT * 3.0)
        self.post_harvest_IQ_text = Text(f"Post-Harvest IQ", font="Times New Roman").set(height=0.2).next_to(self.post_harvest_IQ_bar, UP, buff=0.2)
        # Create the animation for the rectangle changing its height and moving to the right


        # Create the animation for the rectangle moving to the right and scaling to a shorter width
        animations = AnimationGroup(
            Create(self.post_harvest_IQ_bar),
            AddTextLetterByLetter(self.post_harvest_IQ_text),
            lag_ratio=0.4  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)

            

class MPI(Scene):

    def construct(self):
        self.slide1()
        self.slide2()
        self.slide3()
        self.slide4()

    def slide1(self):

        colours = ["#F6BD60", "#84A59D", "#F28482"]
        self.health           = Rectangle(width=2, height=1, color=colours[0], fill_opacity=0.8).move_to(LEFT*4)
        self.education        = Rectangle(width=2, height=1, color=colours[1], fill_opacity=0.8).move_to(ORIGIN)
        self.living_standards = Rectangle(width=2, height=1, color=colours[2], fill_opacity=0.8).move_to(RIGHT*4)


        self.health_text           = Text(f"Health", font="Times New Roman").set(height=0.2).next_to(self.health, UP, buff=0.5)
        self.education_text        = Text(f"Education", font="Times New Roman").set(height=0.2).next_to(self.education, UP, buff=0.5)
        self.living_standards_text = Text(f"Living Standards", font="Times New Roman").set(height=0.2).next_to(self.living_standards, UP, buff=0.5)

        # Create the animation for the rectangle moving to the right and scaling to a shorter width
        animations = AnimationGroup(
            GrowFromCenter(self.health),
            GrowFromCenter(self.education),            
            GrowFromCenter(self.living_standards),
            Create(self.health_text),
            Create(self.education_text),
            Create(self.living_standards_text),
            lag_ratio=0.2  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)


    def slide2(self):
        fade_education  = self.education.animate.set_fill(opacity=0.3)
        fade_living_std = self.living_standards.animate.set_fill(opacity=0.3)
        fade_education_text = self.education_text.animate.set_fill(opacity=0.3)
        fade_living_std_text = self.living_standards_text.animate.set_fill(opacity=0.3)
    
        expand_health = self.health.animate.scale(1.5)# .shift(LEFT*0.5)
        nutrition        =  Text(f"Nutrition", font="Times New Roman").set(height=0.2).next_to(self.health, DOWN, buff=0.5)
        child_mortality  = Text(f"Child Mortality", font="Times New Roman").set(height=0.2).next_to(nutrition, DOWN, buff=0.3)

        # Create the animation for the rectangle moving to the right and scaling to a shorter width
        animations = AnimationGroup(
            fade_education,
            fade_living_std,
            fade_education_text,
            fade_living_std_text,
            expand_health,
            Create(nutrition),
            Create(child_mortality),
            lag_ratio=0.2  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)

    def slide3(self):
        bring_back_education  = self.education.animate.set_fill(opacity=1)
        bring_back_education_text = self.education_text.animate.set_fill(opacity=1)
    
        expand_education = self.education.animate.scale(1.5)
        indicator1  =  Text(f"Years of Schooling", font="Times New Roman").set(height=0.2).next_to(self.education, DOWN, buff=0.5)
        indicator2  = Text(f"School Attendance", font="Times New Roman").set(height=0.2).next_to(indicator1, DOWN, buff=0.3)

        # Create the animation for the rectangle moving to the right and scaling to a shorter width
        animations = AnimationGroup(
            bring_back_education,
            bring_back_education_text,
            expand_education,
            Create(indicator1),
            Create(indicator2),
            lag_ratio=0.2  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)

    def slide4(self):

        bring_back_living_std = self.living_standards.animate.set_fill(opacity=1)
        bring_back_living_std_text = self.living_standards_text.animate.set_fill(opacity=1)
    
        expand_living_std = self.living_standards.animate.scale(1.5)#.shift(RIGHT*0.5)
        indicator1  =  Text(f"Cooking Fuel", font="Times New Roman").set(height=0.2).next_to(self.living_standards, DOWN, buff=0.5)
        indicator2  = Text(f"Sanitation", font="Times New Roman").set(height=0.2).next_to(indicator1, DOWN, buff=0.3)
        indicator3  = Text(f"Drinking Water", font="Times New Roman").set(height=0.2).next_to(indicator2, DOWN, buff=0.3)
        indicator4  = Text(f"Electricity", font="Times New Roman").set(height=0.2).next_to(indicator3, DOWN, buff=0.3)
        indicator5  = Text(f"Housing", font="Times New Roman").set(height=0.2).next_to(indicator4, DOWN, buff=0.3)
        indicator6  = Text(f"Assets", font="Times New Roman").set(height=0.2).next_to(indicator5, DOWN, buff=0.3)

 

        # Create the animation for the rectangle moving to the right and scaling to a shorter width
        animations = AnimationGroup(
            bring_back_living_std,
            bring_back_living_std_text,
            expand_living_std,
            Create(indicator1),
            Create(indicator2),
            Create(indicator3),
            Create(indicator4),
            Create(indicator5),
            Create(indicator6),

            lag_ratio=0.2  # Optional: add a slight delay between animations
        )
        # Play the grouped animations
        self.play(animations)        


        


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
 
    folder_path = "media/videos/2160p60/partial_movie_files/ChildMortality/"
    exception_filename = 'partial_movie_file_list.txt'
    delete_all_except_one(folder_path, exception_filename)

    scene = ChildMortality()
    scene.render()
    from os import system    

    # path = "media/videos/2160p60/ChildMortality.mp4"
    # command = f"open {path}"
    # system(command)
