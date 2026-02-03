'''
General Utility Functions and Variables
'''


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

import corr
import utils

#********************************************************************************
# Define Factor Analysis Parameters and Global Paths
#********************************************************************************

num_factors = 10

n_iterations = 10

path_in = "../../DATA/India-DHS-2019-21/processed_data"   # folder path
path_in = path_in + "/"

orig_data_filename  = "PROCESSED_FAV_2.csv"
info_sheetName      = "Version2.1"




#********************************************************************************
# Import Data
#********************************************************************************

print(f"Reading Files")
filepath        = path_in + orig_data_filename
df              = pd.read_csv(filepath)
info_df = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
print(f"Done\n\n")

#********************************************************************************
# Perform Bootstrapping
#********************************************************************************

# Store results of factor analysis on bootstrapped samples
bootstrap_results = []


for i in range(n_iterations):
    print("Iteration::" , i)

    #*************************DIVIDE DATA***************************************
    # Ensure reproducibility
    random_state = 123

    # Stratified split to maintain distribution across 'area' and 'region'
    df['strata'] = df[['area', 'region']].astype(str).agg('_'.join, axis=1)

    df_part1, df_part2 = train_test_split(
        df, 
        test_size=0.5, 
        stratify=df['strata'], 
        random_state=random_state
    )

    # Drop the temporary strata column
    df_part1 = df_part1.drop(columns=['strata'])
    df_part2 = df_part2.drop(columns=['strata'])

    df_part1 = df_part1[info_df.VariableName]
    df_part2 = df_part2[info_df.VariableName]



    #***********************COMPUTE CORRELATION************************************
    # print("Computing Correlation")
    import corr

    corr_matrix_part1 = corr.compute_corr(df_part1, info_df)
    corr_matrix_part2 = corr.compute_corr(df_part2, info_df)

    corr_matrix_part1 = utils.cov_bending(corr_matrix_part1, tol=1e-4)
    corr_matrix_part2 = utils.cov_bending(corr_matrix_part2, tol=1e-4)


    #***********************PERFORM FACTOR ANALYSIS************************************
    print("Performing Factor Analysis")
    fa_part1 = FactorAnalyzer(rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True)
    fa_part1.fit(corr_matrix_part1)

    fa_part2 = FactorAnalyzer(rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True)
    fa_part2.fit(corr_matrix_part2)

    #***********************GET NUMBER OF FACTORS************************************

    eigenvalues_part1, _ = fa_part1.get_eigenvalues()
    result = cattell_nelson_gorsuch_r(eigenvalues)
    num_factors = result.rx('nFactors')[0][0]
    print(f"Suggested number of factors by CNG test in Part 1: {num_factors}")

    eigenvalues_part2, _ = fa_part2.get_eigenvalues()
    result = cattell_nelson_gorsuch_r(eigenvalues)
    num_factors = result.rx('nFactors')[0][0]
    print(f"Suggested number of factors by CNG test in Part 2: {num_factors}")


    #***********************GET INDICATOR VARIABLES************************************

    loadings_part1 = fa_part1.loadings_
    loadings_part2 = fa_part2.loadings_

    loadings_df = pd.DataFrame(loadings, index=variables, columns=[f'Factor {i+1}' for i in range(loadings.shape[1])])

    # Compute correlation between factor loadings from the two subsets
    correlation_matrix = stats.spearmanr(loadings_part1.flatten(), loadings_part2.flatten()).correlation
    bootstrap_results.append(correlation_matrix)
    print(correlation_matrix)
    print("*************************************")


# Analyze robustness: Mean and standard deviation of correlations between factors across bootstrap samples
mean_correlation = np.mean(bootstrap_results)
std_correlation  = np.std(bootstrap_results)

print(f"Mean correlation of factors across bootstrap samples: {mean_correlation}")
print(f"Standard deviation of correlations: {std_correlation}")












































