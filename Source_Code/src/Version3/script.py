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
import logging
import torch
import warnings

import corr
import utils
import factor_analysis

#********************************************************************************
# Define Factor Analysis Parameters and Global Paths
#********************************************************************************

Version_Name = "FAV_3_0/"

num_factors = 10
path_in = "../../DATA/India-DHS-2019-21/processed_data/"   # folder path
path_in = path_in + Version_Name

# Folder where all the correlation matrices are stored
corr_matrix_path = "OUTPUT/correlation_matrices/"
corr_matrix_path = corr_matrix_path + Version_Name
os.makedirs(corr_matrix_path, exist_ok=True)

# Folder where all the factors are stored
factor_path = "OUTPUT/factor_loadings/"
factor_path = factor_path + Version_Name
os.makedirs(factor_path, exist_ok=True)

# Folder where all the plots are stored
plot_path = "OUTPUT/plots/"
plot_path = plot_path + Version_Name
os.makedirs(plot_path, exist_ok=True)

# Folder where all the sorted loadings are stored
sorted_loadings_path = "OUTPUT/sorted_factor_loadings/"
sorted_loadings_path = sorted_loadings_path + Version_Name
os.makedirs(sorted_loadings_path, exist_ok=True)

# Folder where all the factor scores are stored
factor_scores_path = "OUTPUT/factor_scores/"
factor_scores_path = factor_scores_path + Version_Name
os.makedirs(factor_scores_path, exist_ok=True)

# Folder where all the original data files are stored
data_dir = "../../DATA/India-DHS-2019-21/processed_data/" 
data_dir = data_dir + Version_Name
os.makedirs(data_dir, exist_ok=True)

# Folder where all the original data files are stored
normalised_data_dir = data_dir + "normalised/"
os.makedirs(normalised_data_dir, exist_ok=True)

# Folder where all item loadings plots are stored
itemPlot_dir = "OUTPUT/ItemLoadingsPlots/"
itemPlot_dir = itemPlot_dir + Version_Name
os.makedirs(itemPlot_dir, exist_ok=True)

orig_data_filename    = "PROCESSED_FAV_3_0.csv"
info_sheetName        = "Version3Test"
corr_filename         = "correlation_matrix_FAV_3.csv"
factor_filename       = "factor_loadings_FAV_3.csv"
plot_filename         = "scree_plot_FAV_3.pdf"
factor_score_filename = "scores_FAV_3.csv"

#********************************************************************************
# Import and Process Data
#********************************************************************************

print(f"Reading Files")
filepath        = path_in + orig_data_filename
df              = pd.read_csv(filepath)
info_df = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
print(f"Done\n\n")


min_age = 18
max_age = 49

# filt_df = df[(df['age'] >= min_age) & (df['age'] <= max_age)].reset_index(drop=True)

# filt_df = filt_df[filt_df['male_interview_hh'] == 1].reset_index(drop=True)

filt_df = df[info_df.VariableName.to_list()]


#********************************************************************************
# Correlation Matrix
#********************************************************************************

import corr
start_time = time.time()
corr_matrix = corr.compute_corr_mps(filt_df, info_df)
end_time = time.time()
total_time = end_time - start_time
print(f"Correlation Matrices Computed in {total_time} seconds")


variables   = info_df.VariableName
# Convert to DataFrame for easier handling and save to CSV if needed
corr_df = pd.DataFrame(corr_matrix, index=variables, columns=variables)
corr_filepath = corr_matrix_path + corr_filename
corr_df.to_csv(corr_filepath, index=False)

nan_indices = corr_df.isna().stack()[corr_df.isna().stack()].index
print(nan_indices)

corr_matrix = utils.cov_bending(corr_matrix)

#********************************************************************************
# Factor Analysis
#********************************************************************************


num_factors = 10
fa_object = factor_analysis.mle_FA(num_factors, corr_matrix)

# Get number of factors by CNG test
eigenvalues, _ = fa_object.get_eigenvalues()
result = utils.cattell_nelson_gorsuch_r(eigenvalues)
num_factors_cng = result.rx('nFactors')[0][0]
print(f"Suggested number of factors by CNG test : {num_factors_cng}")


# Save ScreePlot
scree_plot_main_colour = "#757573"
scree_plot_color_pallete = sns.light_palette(scree_plot_main_colour, n_colors=len(variables), reverse=True, as_cmap=False)    
plot_filepath = plot_path + plot_filename
factor_analysis.plot_scree_plot(fa_object ,plot_filepath, scree_plot_color_pallete)


# Save Loadings
factor_filepath = factor_path + factor_filename
loadings_df = factor_analysis.save_loadings(fa_object, variables, factor_filepath)

# Save Sorted Loadings
sorted_loadings_df = factor_analysis.sort_loadings_df(loadings_df.abs(), sorted_loadings_path + factor_filename)


sorted_loadings_df[["Factor 1: Variables", "Factor 1", "Factor 2: Variables", "Factor 2", "Factor 3: Variables", "Factor 3", "Factor 4: Variables", "Factor 4", "Factor 5: Variables", "Factor 5"]].head(50)




test_df = df
test_df['d_primary_attendance_bool'] = df['d_primary_attendance'].astype(bool)




norm_df = pd.read_csv(normalised_data_dir + orig_data_filename)
norm_df = norm_df[info_df.VariableName]


# Handle missing data if any in the original data before computing factor scores
data_matrix = norm_df.to_numpy()

# We use the method for computing factor scores
scoring_weights = np.linalg.inv(corr_matrix).dot(fa_object.loadings_)


# Replace NaN values in the data_matrix with zeros
data_matrix_cleaned = np.nan_to_num(data_matrix, nan=0.0)

# Compute the dot product
factor_scores = data_matrix_cleaned.dot(scoring_weights)


# Combine factor scores with the original data
factor_scores_df = pd.DataFrame(factor_scores, columns=[f"Factor_{i+1}" for i in range(factor_scores.shape[1])])

factor_scores_df.to_csv(factor_scores_path + factor_score_filename, index=False)



# factor_scores_df = factor_analysis.get_factor_score(fa_object, normalised_data_dir, orig_data_filename, info_df)



scoring_weights = np.linalg.inv(corr_matrix).dot(fa_object.loadings_)

data_matrix_cleaned = np.nan_to_num(data_matrix, nan=0.0)

# Compute the dot product
factor_scores = data_matrix_cleaned.dot(scoring_weights)


# Combine factor scores with the original data
factor_scores_df = pd.DataFrame(factor_scores, columns=[f"Factor_{i+1}" for i in range(factor_scores.shape[1])])

factor_scores_df.to_csv(factor_scores_path + factor_score_filename, index=False)



loadings_df.corr()




