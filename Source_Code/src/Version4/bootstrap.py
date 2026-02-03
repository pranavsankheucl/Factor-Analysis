# nohup python bootstrap.py > archive/bootstrapping.log 2>&1 &
# caffeinate -i run.sh
# caffeinate -i nohup python bootstrap.py > archive/nohup.log 2>&1 &
# nohup python bootstrap.py > archive/gpunohup.log 2>&1 &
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
import os
import corr
import utils
import logging
import torch
import warnings
#********************************************************************************
# Define Factor Analysis Parameters and Global Paths
#********************************************************************************

#********************************************************************************
# Define Factor Analysis Parameters and Global Paths
#********************************************************************************

Version_Name = "FAV_3_0/"
n_iterations = 500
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

normalised_data_dir = "../../DATA/India-DHS-2019-21/processed_data/normalised/"
normalised_data_dir = normalised_data_dir + Version_Name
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


# Specify whether to use GPU to compute correlations
gpu_use = 1

# Folder where all the bootstrapping dataframes are stored
if gpu_use:
    Version_Name = "GPUFAV_3"
else:
    Version_Name = "FAV_3"
bootstrapping_path = "OUTPUT/Bootstrapping/"
bootstrapping_path = bootstrapping_path + Version_Name + "/"
os.makedirs(bootstrapping_path, exist_ok=True)

if gpu_use:
    # Set up logging to output to a file
    logging.basicConfig(filename='GPUbootstrap.log', level=logging.INFO, format='%(asctime)s - %(message)s')
else:
    logging.basicConfig(filename='bootstrap.log', level=logging.INFO, format='%(asctime)s - %(message)s')


#********************************************************************************
# Import Data
#********************************************************************************

print(f"Reading Files")
filepath        = path_in + orig_data_filename
df              = pd.read_csv(filepath)
info_df = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
print(f"Done\n\n")

min_age = 18
max_age = 49

df = df[(df['age'] >= min_age) & (df['age'] <= max_age)].reset_index(drop=True)


#********************************************************************************
# Perform Bootstrapping
#********************************************************************************

# Store results of factor analysis on bootstrapped samples
bootstrap_results = []


columns = [f"Factor {i}" for i in range(1, num_factors + 1)]
columns = columns + ["Iteration"]
bootstrapped_factor_loadings_df_part1 = pd.DataFrame(columns=columns)
bootstrapped_variables_index_df_part1 = pd.DataFrame(columns=columns)

bootstrapped_factor_loadings_df_part2 = pd.DataFrame(columns=columns)
bootstrapped_variables_index_df_part2 = pd.DataFrame(columns=columns)




for i in range(n_iterations):
    logging.info("Iteration::" + str(i))
    print(f"Iteration:: {i+1}")
    #*************************DIVIDE DATA***************************************

    # Stratified split to maintain distribution across 'area' and 'region'
    df['strata'] = df[['area', 'region']].astype(str).agg('_'.join, axis=1)

    df_part1, df_part2 = train_test_split(
        df, 
        test_size=0.5, 
        stratify=df['strata'], 
    )

    # Drop the temporary strata column
    df_part1 = df_part1.drop(columns=['strata'])
    df_part2 = df_part2.drop(columns=['strata'])

    df_part1 = df_part1[info_df.VariableName]
    df_part2 = df_part2[info_df.VariableName]


    min_age = 15
    max_age = 49

    df_part1 = df_part1[(df_part1['age'] >= min_age) & (df_part1['age'] <= max_age)]
    df_part2 = df_part2[(df_part2['age'] >= min_age) & (df_part2['age'] <= max_age)]
    


    variables = info_df.VariableName.to_list()
    #***********************COMPUTE CORRELATION************************************
    logging.info("Computing Correlation")
    print("Computing Correlation")
    import corr

    if gpu_use:
        print(f"Using mps device to compute correlations")
        logging.info("Using mps device to compute correlations")
        start_time = time.time()

        corr_matrix_part1 = corr.compute_corr_mps(df_part1, info_df)
        corr_matrix_part2 = corr.compute_corr_mps(df_part2, info_df)
        
        end_time = time.time()
        total_time = end_time - start_time
        print(f"Correlation Matrices Computed in {total_time} seconds")
        logging.info(f"Correlation Matrices Computed in {total_time} seconds")


    else:
        print(f"Using cpu device to compute correlations")
        logging.info("Using cpu device to compute correlations")
        start_time = time.time()

        corr_matrix_part1 = corr.compute_corr(df_part1, info_df)
        corr_matrix_part2 = corr.compute_corr(df_part2, info_df)

        end_time = time.time()
        total_time = end_time - start_time
        print(f"Correlation Matrices Computed in {total_time} seconds")
        logging.info(f"Correlation Matrices Computed in {total_time} seconds")

    device = torch.device("cpu")
    print(f"Moving Back to CPU")    
    print(f"Covariance Bending")    
    corr_matrix_part1 = utils.cov_bending(corr_matrix_part1, tol=1e-4)
    corr_matrix_part2 = utils.cov_bending(corr_matrix_part2, tol=1e-4)
    print(f"Matrices Made Positive SemiDefinite")

    if not utils.is_positive_definite(corr_matrix_part1):
        continue
    if not utils.is_positive_definite(corr_matrix_part2):
        continue
    if np.isnan(corr_matrix_part1).any():
        continue
    if np.isnan(corr_matrix_part2).any():
        continue
    
    #***********************PERFORM FACTOR ANALYSIS************************************
    print("Performing Factor Analysis")
    logging.info("Performing Factor Analysis")

    # Suppress warnings for this block
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")  # Record all warnings
        try:
            # Run FactorAnalyzer
            fa_part1 = FactorAnalyzer(
                rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True
            )
            # Perform fitting (replace with your data)
            fa_part1.fit(corr_matrix_part1)

            # Check if any warnings occurred
            for warning in w:
                if "Failed to converge" in str(warning.message):
                    
                    print(f"Warning in iteration {i + 1}: {warning.message}")
                    raise RuntimeError("Convergence failed")
            
        except RuntimeError:
            print("Skipping this iteration due to convergence failure.")
            continue  # Skip to the next iteration if convergence fails

        
        try:
            # Run FactorAnalyzer
            fa_part2 = FactorAnalyzer(
                rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True
            )
            # Perform fitting (replace with your data)
            fa_part2.fit(corr_matrix_part2)

            # Check if any warnings occurred
            for warning in w:
                if "Failed to converge" in str(warning.message):
                    
                    print(f"Warning in iteration {i + 1}: {warning.message}")
                    raise RuntimeError("Convergence failed")
            
        except RuntimeError:
            print("Skipping this iteration due to convergence failure.")
            continue  # Skip to the next iteration if convergence fails



    # fa_part1 = FactorAnalyzer(rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True)
    # fa_part1.fit(corr_matrix_part1)

    # fa_part2 = FactorAnalyzer(rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True)
    # fa_part2.fit(corr_matrix_part2)

    #***********************GET NUMBER OF FACTORS************************************

    eigenvalues_part1, _ = fa_part1.get_eigenvalues()
    result = utils.cattell_nelson_gorsuch_r(eigenvalues_part1)
    num_factors_part1 = result.rx('nFactors')[0][0]
    print(f"Suggested number of factors by CNG test in Part 1: {num_factors_part1}")
    logging.info(f"Suggested number of factors by CNG test in Part 1: {num_factors_part1}")

    eigenvalues_part2, _ = fa_part2.get_eigenvalues()
    result = utils.cattell_nelson_gorsuch_r(eigenvalues_part2)
    num_factors_part2 = result.rx('nFactors')[0][0]
    print(f"Suggested number of factors by CNG test in Part 2: {num_factors_part2}")
    logging.info(f"Suggested number of factors by CNG test in Part 2: {num_factors_part2}")


    #***********************GET INDICATOR VARIABLES************************************

    loadings_part1 = fa_part1.loadings_
    loadings_part2 = fa_part2.loadings_

    loadings_part1_df = pd.DataFrame(loadings_part1, index=variables, columns=[f'Factor {i+1}' for i in range(loadings_part1.shape[1])])
    loadings_part1_df["Iteration"] = [i]*len(loadings_part1_df)
    bootstrapped_factor_loadings_df_part1 = pd.concat(
        [bootstrapped_factor_loadings_df_part1, loadings_part1_df], 
        ignore_index=True
    )
    


    loadings_part2_df = pd.DataFrame(loadings_part2, index=variables, columns=[f'Factor {i+1}' for i in range(loadings_part2.shape[1])])
    loadings_part2_df["Iteration"] = [i]*len(loadings_part2_df)
    bootstrapped_factor_loadings_df_part2 = pd.concat(
        [bootstrapped_factor_loadings_df_part2, loadings_part2_df], 
        ignore_index=True
    )
    

    

    # Compute correlation between factor loadings from the two subsets
    correlation_matrix = stats.spearmanr(loadings_part1.flatten(), loadings_part2.flatten()).correlation
    bootstrap_results.append(correlation_matrix)
    # logging.info(correlation_matrix)
    logging.info("*************************************")



    argsort_df_part1 = pd.DataFrame({col: loadings_part1_df[col].sort_values(ascending=False).index.values for col in loadings_part1_df.columns})
    argsort_df_part2 = pd.DataFrame({col: loadings_part2_df[col].sort_values(ascending=False).index.values for col in loadings_part2_df.columns})
    argsort_df_part1["Iteration"] = [i]*len(argsort_df_part1)
    argsort_df_part2["Iteration"] = [i]*len(argsort_df_part2)
    bootstrapped_variables_index_df_part1 = pd.concat(
        [bootstrapped_variables_index_df_part1, argsort_df_part1], 
        ignore_index=True
    )

    bootstrapped_variables_index_df_part2 = pd.concat(
        [bootstrapped_variables_index_df_part2, argsort_df_part2], 
        ignore_index=True
    )

    bootstrapped_factor_loadings_df_part1.to_csv(bootstrapping_path + "FL_Part1.csv", index=False)
    bootstrapped_factor_loadings_df_part2.to_csv(bootstrapping_path + "FL_Part2.csv", index=False)
    bootstrapped_variables_index_df_part1.to_csv(bootstrapping_path + "VI_Part1.csv", index=False)
    bootstrapped_variables_index_df_part2.to_csv(bootstrapping_path + "VI_Part2.csv", index=False)


# Analyze robustness: Mean and standard deviation of correlations between factors across bootstrap samples
mean_correlation = np.mean(bootstrap_results)
std_correlation  = np.std(bootstrap_results)

logging.info(f"Mean correlation of factors across bootstrap samples: {mean_correlation}")
logging.info(f"Standard deviation of correlations: {std_correlation}")



























