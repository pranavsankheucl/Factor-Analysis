# nohup python corr.py > archive/corr_python.log 2>&1 &
# scp corr.py ucjupms@myriad.rc.ucl.ac.uk:~/PhD/factor_analysis/src/
import pandas as pd
import scipy
import numpy as np
import statsmodels.api as sm
import sys
import time
from statsmodels.formula.api import ols
import os
import datetime
import logging
import torch

# # Generate the filename with the current date and time
# current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
# log_filename = f"log_{current_time}.txt"

# # Set up logging
# logging.basicConfig(filename=log_filename, 
#                     level=logging.INFO, 
#                     format='%(asctime)s - %(message)s')

# Now you can log messages wherever needed in the program
#********************************************************************************
# 0: Define Misc Functions
#********************************************************************************






def check_and_convert_binary_column(column):
    # If column is not categorical, convert it to categorical

    dtype = column.dtype  # Get the column dtype
    if not isinstance(dtype, pd.CategoricalDtype):
        column = pd.Categorical(column)
        # print(f"{column_name} was converted to categorical type.")

    # Drop NA values to check only unique non-missing labels
    unique_labels = column.dropna().unique()

    # Check if there are exactly 2 unique labels
    if len(unique_labels) == 2:
        # Check if unique labels are {0, 1}, if not, convert them
        if set(unique_labels) == {0, 1}:
            pass
            # print(f"{column_name} is already binary with labels 0 and 1.")
        else:
            # Convert unique labels to 0 and 1
            label_map = {unique_labels[0]: 0, unique_labels[1]: 1}
            column = column.map(label_map)
            # print(f"{column_name} has been converted to binary labels 0 and 1.")
    else:
        # Raise error if there are not exactly 2 unique labels
        import pdb; pdb.set_trace()
        raise ValueError(f"Error: {column} does not have exactly 2 unique labels. Exiting program.")

    return column

def get_non_intersecting_elem(array1, array2):
    # Convert arrays to sets
    set1 = set(array1)
    set2 = set(array2)

    # Find non-intersecting elements
    non_intersecting_elements = list((set1 - set2) | (set2 - set1))

    logging.info(f"Non-intersecting elements:, {non_intersecting_elements}")

def check_and_convert_dtypes(main_df, info_df):
    # Iterate through each row in info_df
    for _, row in info_df.iterrows():
        col_name = row['VariableName']
        col_class = row['Class']
        
        # Check if the column exists in the main_df
        if col_name in main_df.columns:
            # Check if Class == 1 (numeric)
            if col_class == 1:
                # Check if the column is not already numeric, and convert if necessary
                dtype = main_df[col_name]
                if not isinstance(dtype, pd.NumericDtype):
                    main_df[col_name] = pd.to_numeric(main_df[col_name], errors='coerce')
                    logging.info(f"Converted column '{col_name}' to numeric.")
            
            # Check if Class == 2 (categorical)
            if col_class == 2:
                # Check if the column is not already categorical, and convert if necessary
                dtype = main_df[col_name].dtype
                if not isinstance(dtype, pd.CategoricalDtype):
                    main_df[col_name] = main_df[col_name].astype('category')
                    logging.info(f"Converted column '{col_name}' to categorical.")
                    
        else:
            logging.info(f"Warning: Column '{col_name}' not found in main DataFrame.")
    
    return main_df


#********************************************************************************
# 1: Define Correlation Functions
#********************************************************************************

def spearmann_rank_coeff(column1, column2):
    """Compute Spearman's rank correlation, handling NaNs."""
    corr, _ = scipy.stats.spearmanr(column1, column2, nan_policy='omit')
    return corr

def kendall_tau(column1, column2):
    """Compute Kendall's Tau correlation, handling NaNs."""
    tau, _ = scipy.stats.kendalltau(column1, column2, nan_policy='omit')
    return tau

def calculate_phi_coeff(column1, column2):
    """Compute Phi coefficient for two binary columns, handling NaNs."""    
    # Check if both columns are binary and coded 0 and 1
    column1 = check_and_convert_binary_column(column1)
    column2 = check_and_convert_binary_column(column2)

    contingency_table = pd.crosstab(column1, column2, dropna=True)
    if len(contingency_table) == 0:
        return 0
    chi2, _, _, _ = scipy.stats.chi2_contingency(contingency_table, correction=False)
    phi = np.sqrt(chi2 / contingency_table.values.sum())
    return phi

def tetrachoric(column1, column2):
    # Assuming binary variables are 0/1

    """Compute Tetrachoric correlation for two binary columns, handling NaNs."""
    column1, column2 = check_and_convert_binary_column(column1), check_and_convert_binary_column(column2)
    temp_df = pd.DataFrame({'col1': column1, 'col2': column2}).dropna()
    correlation = sm.stats.tetrachoric(temp_df[['col1', 'col2']].values)[0]
    return correlation


def cramers_v(column1, column2):
    """Compute Cramér's V for two nominal variables, handling NaNs."""
    contingency_table = pd.crosstab(column1, column2, dropna=False)

    if len(contingency_table) == 0:
        return 0

    # Check for zero values in the contingency table itself
    if (contingency_table == 0).any().any():
        # Add a small value to each cell to avoid zero frequencies
        contingency_table += 0.1

    chi2, _, _, _ = scipy.stats.chi2_contingency(contingency_table)
    n = contingency_table.values.sum()
    r, k = contingency_table.shape
    cramer_v = np.sqrt(chi2 / (n * (min(k - 1, r - 1))))
    return cramer_v


def pearson(column1, column2):
    """Compute Pearson correlation, handling NaNs."""
    column1, column2 = column1.dropna(), column2.dropna()
    correlation = column1.corr(column2)
    # correlation, p_value = scipy.stats.pearsonr(var1, var2)
    return correlation


def point_biserial(binary, numeric_var):
    # Check if the binary columns is indeed binary and coded 0 and 1
    binary = check_and_convert_binary_column(binary)
    temp_df = pd.DataFrame({'binary': binary, 'numeric_var': numeric_var}).dropna()

    if len(temp_df) == 0:
        return 0

    corr, _ = scipy.stats.pointbiserialr(temp_df['binary'], temp_df['numeric_var'])
    return corr



def eta_squared(nominal_var, numeric_var):
    """Compute Eta Squared, handling NaNs."""
    # Drop NaNs
    mask = ~np.isnan(nominal_var) & ~np.isnan(numeric_var)
    nominal_var, numeric_var = nominal_var[mask], numeric_var[mask]
    df = pd.DataFrame({'nominal_var': nominal_var, 'numeric_var': numeric_var})
    if len(df) == 0:
        return 0
    # df = pd.DataFrame({'nominal_var': nominal_var, 'numeric_var': numeric_var}).dropna()

    model = ols('numeric_var ~ C(nominal_var)', data=df).fit()
    anova_table = sm.stats.anova_lm(model, typ=2)
    eta_sq = anova_table['sum_sq'].iloc[0] / anova_table['sum_sq'].sum()
    
    # Clear memory
    import gc
    del df, model, anova_table  # Delete large variables
    gc.collect()  # Run garbage collector to free up memory
    
    return eta_sq

def fast_eta_squared(nominal_var, numeric_var):
    """Compute Eta Squared more efficiently, handling NaNs."""
    
    # Drop NaNs
    mask = ~np.isnan(nominal_var) & ~np.isnan(numeric_var)
    nominal_var, numeric_var = nominal_var[mask], numeric_var[mask]
    if len(nominal_var) == 0 or len(numeric_var) == 0:
        return 0

    # Use SciPy's ANOVA directly for faster computation
    unique_groups = np.unique(nominal_var)
    group_means = [numeric_var[nominal_var == group].mean() for group in unique_groups]
    grand_mean = numeric_var.mean()
    
    # Calculate sums of squares
    ss_between = sum(len(numeric_var[nominal_var == group]) * (group_mean - grand_mean) ** 2
                     for group, group_mean in zip(unique_groups, group_means))
    ss_total = sum((numeric_var - grand_mean) ** 2)
    
    eta_sq = ss_between / ss_total if ss_total != 0 else np.nan
    return eta_sq



def is_positive_definite_eigen(matrix):
    """
    Check if a matrix is positive definite using eigenvalues.

    Parameters:
        matrix (numpy.ndarray): The matrix to check.

    Returns:
        bool: True if the matrix is positive definite, False otherwise.
    """
    if not isinstance(matrix, np.ndarray):
        raise ValueError("Input must be a numpy array.")

    if matrix.shape[0] != matrix.shape[1]:
        raise ValueError("Matrix must be square.")

    # Check if all eigenvalues are positive
    eigenvalues = np.linalg.eigvals(matrix)
    return np.all(eigenvalues > 0)





#********************************************************************************
# 2: Compute Correlation
#********************************************************************************

def compute_corr(df, info_df):

    variables   = info_df.VariableName 
    var_class   = info_df.Class         # 1 = Numeric ; 2 = Categorical
    catVar_type = info_df.CatType       # 1 = Nominal ; 2 = Ordinal
    num_labels  = info_df.numLabels     # Number of unique values


    num_vars = info_df.shape[0]
    # corr_matrix = pd.read_csv("correlation_matrix_single_core.csv").values
    # corr_matrix = corr_matrix[:, 1:]
    corr_matrix = np.full((num_vars, num_vars), np.nan)

    for i in range(num_vars):
        # print(variables[i])
        for j in range(num_vars):
            print(variables[i], variables[j])
            if i > j:
                continue

            if i == j:
                corr_matrix[i, j] = 1
                continue
                
            # Get Columns
            var_i = df[variables[i]]   # First Variable
            var_j = df[variables[j]]   # Second Variable

            #*********************************************************************
            # Pair: Numeric & Numeric
            if var_class[i] == 1 and var_class[j] == 1:
                corr_matrix[i, j] = spearmann_rank_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # *********************************************************************
            # If both variables are Dichotomous and Categorical (Nominal and Ordinal)
            # Pairs Covered:
            # Dichotomous Nominal & Nominal
            # Dichotomous Ordinal & Ordinal
            # Dichotomous Nominal & Ordinal
            # Dichotomous Ordinal & Nominal
            elif num_labels[i] == 2 and num_labels[j] == 2 and var_class[i] == 2 and var_class[j] == 2:
                corr_matrix[i, j] = calculate_phi_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            # *********************************************************************
            # Pair: Non-Dichotomous Ordinal & Non-Dichotomous Ordinal
            # 1st Var: Non-Dichotomous Ordinal || 2nd Var: Non-Dichotomous Ordinal
            # Equivalent when 1st and 2nd var are interchanged
            elif num_labels[i] > 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2:
                corr_matrix[i, j] = spearmann_rank_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            # *********************************************************************
            # Pair: Non-Dichotomous Nominal & Non-Dichotomous Nominal
            # 1st Var: Non-Dichotomous Nominal || 2nd Var: Non-Dichotomous Nominal
            # Equivalent when 1st and 2nd var are interchanged

            elif num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 1:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            #*********************************************************************
            # Pair: Dichotomous Ordinal & Numeric

            # 1st Var: Dichotomous Ordinal || 2nd Var: Numeric 
            elif num_labels[i] == 2 and catVar_type[i] == 2 and var_class[j] == 1:
                corr_matrix[i, j] = point_biserial(var_i , var_j) # arg order: binary, numeric
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            # 1st Var: Numeric || 2nd Var: Dichotomous Ordinal
            elif num_labels[j] == 2 and catVar_type[j] == 2 and var_class[i] == 1:
                corr_matrix[i, j] = point_biserial(var_j, var_i) # arg order: binary, numeric
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            #*********************************************************************
            # Pair: Non-Dichotomous Ordinal & Numeric

            # 1st Var: Non-Dichotomous Ordinal || 2nd Var: Numeric
            elif num_labels[i] > 2 and catVar_type[i] == 2 and var_class[j] == 1:
                corr_matrix[i, j] = spearmann_rank_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            # 1st Var: Numeric || 2nd Var: Non-Dichotomous Ordinal
            elif num_labels[j] > 2 and catVar_type[j] == 2 and var_class[i] == 1:
                corr_matrix[i, j] = spearmann_rank_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            #*********************************************************************
            # Pair: Dichotomous Nominal & Numeric

            # 1st Var: Dichotomous Nominal || 2nd Var: Numeric
            elif num_labels[i] == 2 and catVar_type[i] == 1 and var_class[j] == 1:
                corr_matrix[i, j] = point_biserial(var_i, var_j) # arg order: binary, numeric
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            # 1st Var: Numeric || 2nd Var: Dichotomous Nominal
            elif num_labels[j] == 2 and catVar_type[j] == 1 and var_class[i] == 1:
                corr_matrix[i, j] = point_biserial(var_j, var_i) # arg order: binary, numeric
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # FLAGGED: TOO SLOW
            #*********************************************************************
            # Pair: Non-dichotomous Nominal & Numeric
            
            # 1st Var: Non-dichotomous nominal || 2nd Var: Numeric
            elif num_labels[i] > 2 and catVar_type[i] == 1 and var_class[j] == 1:
                # corr_matrix[i, j] = eta_squared(var_i, var_j)  # Arg order: Nominal ~ Numeric
                corr_matrix[i, j] = fast_eta_squared(var_i, var_j) # Arg order: Nominal ~ Numeric
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # 1st Var: Numeric || 2nd Var: Non-dichotomous nominal
            elif num_labels[j] > 2 and catVar_type[j] == 1 and var_class[i] == 1:
                # corr_matrix[i, j] = eta_squared(var_j, var_i) # Arg order: Nominal ~ Numeric
                corr_matrix[i, j] = fast_eta_squared(var_j, var_i) # Arg order: Nominal ~ Numeric
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            #*********************************************************************
            # Pair: Non-dichotomous Nominal & Dichotomous Ordinal

            # 1st Var: Non-dichotomous Nominal || 2nd Var: Dichotomous Ordinal
            elif num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] == 2 and catVar_type[j] == 2:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # 1st Var: Dichotomous Ordinal || 2nd Var: Non-dichotomous Nominal
            elif num_labels[j] > 2 and catVar_type[j] == 1 and num_labels[i] == 2 and catVar_type[i] == 2:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # *********************************************************************
            # # Pair: Dichotomous Nominal & Non-Dichotomous Ordinal

            # 1st Var: Dichotomous Nominal || 2nd Var: Non-Dichotomous Ordinal
            elif num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2:
                corr_matrix[i, j] = eta_squared(var_i, var_j)  #nominal_var ~ ordinal_var
                # corr_matrix[i, j] = fast_eta_squared(var_i, var_j)  #nominal_var ~ ordinal_var
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # 1st Var: Non-Dichotomous Ordinal || 2nd Var: Dichotomous Nominal
            elif num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2:
                # corr_matrix[i, j] = fast_eta_squared(var_j, var_i)  #nominal_var ~ ordinal_var
                corr_matrix[i, j] = eta_squared(var_j, var_i) #nominal_var ~ ordinal_var
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            #*********************************************************************
            # Pair: Non-Dichotomous Nominal & Non-Dichotomous Ordinal

            # 1st Var: Non-Dichotomous Nominal || 2nd Var: Non-Dichotomous Ordinal
            elif num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # 1st Var: Non-Dichotomous Ordinal || 2nd Var: Non-Dichotomous Nominal
            elif num_labels[j] > 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


            # *********************************************************************
            # Pair: Dichotomous Nominal & Non-Dichotomous Nominal

            # 1st Var: Dichotomous Nominal || 2nd Var: Non-Dichotomous Nominal
            elif num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 1:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # 1st Var: Non-Dichotomous Nominal || 2nd Var: Dichotomous Nominal
            elif num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 1:
                corr_matrix[i, j] = cramers_v(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            #*********************************************************************
            # Pair: Dichotomous Ordinal & Non-Dichotomous Ordinal

            # 1st Var: Dichotomous Ordinal || 2nd Var: Non-Dichotomous Ordinal
            elif num_labels[i] == 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2:
                corr_matrix[i, j] = spearmann_rank_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])

            # 1st Var: Non-Dichotomous Ordinal || 2nd Var: Dichotomous Ordinal
            elif num_labels[j] == 2 and catVar_type[j] == 2 and num_labels[i] > 2 and catVar_type[i] == 2:
                corr_matrix[i, j] = spearmann_rank_coeff(var_i, var_j)
                corr_matrix[j, i] = corr_matrix[i, j]
                # print(variables[i], variables[j], corr_matrix[i, j])


    return corr_matrix




#********************************************************************************
# Define Correlation Functions FOR MPS
#********************************************************************************


def spearman_mps(x: torch.Tensor, y: torch.Tensor) -> float:
    """Compute Spearman's rank correlation, handling NaNs, for PyTorch tensors."""
    # Convert PyTorch tensors to NumPy arrays and handle NaNs
    x_np = x.cpu().numpy()
    y_np = y.cpu().numpy()
    
    # Compute Spearman's rank correlation
    corr, _ = scipy.stats.spearmanr(x_np, y_np, nan_policy='omit')
    return corr



def pearson_mps(x: torch.Tensor, y: torch.Tensor) -> float:
    """Compute Pearson correlation, handling NaNs, for PyTorch tensors."""
    # Convert PyTorch tensors to NumPy arrays and handle NaNs
    x_np = x.cpu().numpy()
    y_np = y.cpu().numpy()
    
    # Compute Pearson correlation
    correlation, _ = scipy.stats.pearsonr(x_np, y_np)
    return correlation


def calculate_phi_coeff_mps(x, y):
    """Compute Phi coefficient for two binary columns, handling NaNs."""    
    x_np = x.cpu().numpy()
    y_np = y.cpu().numpy()

    contingency_table = pd.crosstab(x_np, y_np, dropna=True)
    if len(contingency_table) == 0:
        return 0
    chi2, _, _, _ = scipy.stats.chi2_contingency(contingency_table, correction=False)
    phi = np.sqrt(chi2 / contingency_table.values.sum())
    return phi

def point_biserial_mps(binary, numeric_var):
    # Check if the binary columns is indeed binary and coded 0 and 1

    binary_np = binary.cpu().numpy()
    numeric_var_np = numeric_var.cpu().numpy()

    corr, _ = scipy.stats.pointbiserialr(binary_np, numeric_var_np)
    return corr


def eta_squared_mps(nominal_var, numeric_var):
    """Compute Eta Squared, handling NaNs."""

    nominal_var_np = nominal_var.cpu().numpy()
    numeric_var_np = numeric_var.cpu().numpy()

    df = pd.DataFrame({'nominal_var': nominal_var_np, 'numeric_var': numeric_var_np})
    if len(df) == 0:
        return 0
    # df = pd.DataFrame({'nominal_var': nominal_var, 'numeric_var': numeric_var}).dropna()

    model = ols('numeric_var ~ C(nominal_var)', data=df).fit()
    anova_table = sm.stats.anova_lm(model, typ=2)
    eta_sq = anova_table['sum_sq'].iloc[0] / anova_table['sum_sq'].sum()
    
    # Clear memory
    import gc
    del df, model, anova_table  # Delete large variables
    gc.collect()  # Run garbage collector to free up memory
    
    return eta_sq




def compute_corr_pair(df_tensor, i, j, var_class, catVar_type, num_labels):

    # Get variables
    var_i = df_tensor[:, i]
    var_j = df_tensor[:, j]

    # Mask NaNs
    mask = ~(torch.isnan(var_i) | torch.isnan(var_j))
    var_i = var_i[mask]
    var_j = var_j[mask]

    # Default correlation result
    corr = torch.tensor(float('nan'), device='cpu')

    # Skip certain computations
    if i == j:
        return (i, j, 1.0)


    # Handle different correlation types
    if var_class[i] == 1 and var_class[j] == 1:
        # Pearson for Numeric & Numeric
        corr = spearman_mps(var_i, var_j)

    elif num_labels[i] == 2 and num_labels[j] == 2 and var_class[i] == 2 and var_class[j] == 2:
        # Phi Coefficient for Dichotomous Categorical Variables
        corr = calculate_phi_coeff_mps(var_i, var_j)

    elif num_labels[i] > 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2:
        # Spearman's Rank for Non-Dichotomous Ordinal Variables
        corr = spearman_mps(var_i, var_j)
        

    elif num_labels[i] == 2 and catVar_type[i] == 2 and var_class[j] == 1:
        # Point-Biserial for Dichotomous Ordinal & Numeric
        corr = point_biserial_mps(var_i, var_j)
        

    elif num_labels[j] == 2 and catVar_type[j] == 2 and var_class[i] == 1:
        # Point-Biserial for Numeric & Dichotomous Ordinal
        corr = point_biserial_mps(var_j, var_i)
        

    elif num_labels[i] == 2 and catVar_type[i] == 1 and var_class[j] == 1:
        # Point-Biserial for Dichotomous Nominal & Numeric
        corr = point_biserial_mps(var_i, var_j)
        

    elif num_labels[j] == 2 and catVar_type[j] == 1 and var_class[i] == 1:
        # Point-Biserial for Numeric & Dichotomous Nominal
        corr = point_biserial_mps(var_j, var_i)
        

    elif num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2:
        # Eta Squared for Dichotomous Nominal & Non-Dichotomous Ordinal
        corr = eta_squared_mps(var_i, var_j)
        

    elif num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2:
        # Eta Squared for Non-Dichotomous Ordinal & Dichotomous Nominal
        corr = eta_squared_mps(var_j, var_i)
        

    elif num_labels[i] == 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2:
        # Spearman's Rank for Dichotomous Ordinal & Non-Dichotomous Ordinal
        corr = spearman_mps(var_i, var_j)
        

    elif num_labels[j] == 2 and catVar_type[j] == 2 and num_labels[i] > 2 and catVar_type[i] == 2:
        # Spearman's Rank for Non-Dichotomous Ordinal & Dichotomous Ordinal
        corr = spearman_mps(var_i, var_j)
        

    # 1st Var: Non-Dichotomous Ordinal || 2nd Var: Numeric
    elif num_labels[i] > 2 and catVar_type[i] == 2 and var_class[j] == 1:
        corr = spearman_mps(var_i, var_j)
        


    # 1st Var: Numeric || 2nd Var: Non-Dichotomous Ordinal
    elif num_labels[j] > 2 and catVar_type[j] == 2 and var_class[i] == 1:
        corr = spearman_mps(var_i, var_j)
        

    return (i, j, corr.item())

def compute_corr_batch(df_tensor, var_class, catVar_type, num_labels, variables, batch_size=16):
    num_vars = df_tensor.shape[1]
    corr_matrix = torch.full((num_vars, num_vars), torch.nan, device='cpu')  # Create empty matrix on MPS

    # Split the work into batches of variable pairs
    batch_vars = [(i, j) for i in range(num_vars) for j in range(i, num_vars)]
    # import pdb; pdb.set_trace()
    # Process batches of variable pairs
    for start_idx in range(0, len(batch_vars), batch_size):
        end_idx = min(start_idx + batch_size, len(batch_vars))

        # Prepare arguments for this batch
        batch_pairs = batch_vars[start_idx:end_idx]

        for i, j in batch_pairs:
            # print(variables[i], variables[j])
            corr_matrix[i, j] = compute_corr_pair(df_tensor, i, j, var_class, catVar_type, num_labels)[2]
            corr_matrix[j, i] = corr_matrix[i, j]  # Symmetric

    return corr_matrix

def compute_corr_mps(df, info_df):
    device = torch.device("cpu")  # Set the MPS device
    variables = info_df.VariableName
    var_class = info_df.Class
    catVar_type = info_df.CatType
    num_labels = info_df.numLabels
    num_vars = info_df.shape[0]

    print("Computing Correlation on CPU using Torch")
    df_tensor = torch.tensor(df.values, dtype=torch.float32, device=device)

    # Compute correlations in batches
    corr_matrix = compute_corr_batch(df_tensor, var_class, catVar_type, num_labels, variables, batch_size=32)
    corr_matrix = corr_matrix.cpu().numpy()
    return corr_matrix



#********************************************************************************
# 3: Import Data and Process
#********************************************************************************

def main():

    Version_Name = "FAV_1_4/"

    path_in = "../../DATA/India-DHS-2019-21/processed_data/"   # folder path
    path_in = path_in + Version_Name 

    orig_data_filename  = "PROCESSED_FAV_1_4.csv"
    info_sheetName      = "Version1.4"

    corr_matrix_path = "OUTPUT/correlation_matrices/"
    corr_matrix_path = corr_matrix_path + Version_Name
    os.makedirs(corr_matrix_path, exist_ok=True)

    corr_filename       = 'correlation_matrix_FAV_1_4.csv'

    print(f"Reading Files")
    filepath        = path_in + orig_data_filename
    df              = pd.read_csv(filepath)
    info_df = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
    df = df[info_df.VariableName]
    print(f"Done\n\n")


    corr_matrix = compute_corr_mps(df, info_df)
    variables   = info_df.VariableName 
    # Convert to DataFrame for easier handling and save to CSV if needed
    corr_df = pd.DataFrame(corr_matrix, index=variables, columns=variables)
    corr_filepath = corr_matrix_path + corr_filename
    corr_df.to_csv(corr_filepath, index=False)


    # test_df = pd.DataFrame()
    # test_df["columns"] = df.columns.values
    # test_df["no-null"] = df.count().values
    # test_df["num_uniq"] = df.nunique().values
    # test_df["max"] = df.max().values
    # test_df["min"] = df.min().values


# main()














