import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import time
import scipy.stats as stats
import geopandas as gpd
from matplotlib.colors import ListedColormap
from matplotlib.colors import LinearSegmentedColormap
from shapely.geometry import LineString, Point
from shapely.ops import split
import matplotlib.cm as cm
import matplotlib.colors as mcolors
from rapidfuzz import process
import statsmodels.api as sm
from sklearn.preprocessing import StandardScaler, OrdinalEncoder
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from factor_analyzer import FactorAnalyzer
import os
import corr
import utils
import logging
import torch
import warnings

#********************************************************************************
# Define Factor Analysis Parameters and Global Paths
#********************************************************************************

Version_Name = "FAV_3_0/"

num_factors = 10
path_in = "../../DATA/India-DHS-2019-21/processed_data"   # folder path
path_in = path_in + Version_Name

orig_data_filename  = "PROCESSED_FAV_3.csv"
info_sheetName      = "Version3.0"


#********************************************************************************
# Import Data
#********************************************************************************

print(f"Reading Files")
filepath        = path_in + orig_data_filename
df              = pd.read_csv(filepath)
info_df = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
print(f"Done\n\n")
























