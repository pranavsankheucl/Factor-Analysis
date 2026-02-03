import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from factor_analyzer import FactorAnalyzer
import matplotlib.pyplot as plt
import seaborn as sns
import time
import os 
import utils
import matplotlib as mpl
import colorsys
import matplotlib.colors as mcolors


mpl.rcParams['font.size'] = 12
mpl.rcParams['font.family'] = 'Times New Roman'
mpl.rcParams['font.style'] = 'normal'
mpl.rcParams['axes.labelsize'] = 14

### Unweighted Covariance Bending ###
def cov_bending(matrix, tol=1e-4):
    """
    Adjust a covariance matrix to make it positive definite.
    
    Parameters:
        matrix (ndarray): The input covariance matrix.
        tol (float): Minimum eigenvalue tolerance (default: 1/10000).
        
    Returns:
        ndarray: Positive definite covariance matrix.
    """
    def is_positive_definite(mat):
        """Check if a matrix is positive definite."""
        try:
            np.linalg.cholesky(mat)
            return True
        except np.linalg.LinAlgError:
            return False

    # Symmetrize the matrix to ensure it's symmetric
    matrix = (matrix + matrix.T) / 2

    # If the matrix is already positive definite, return it
    if is_positive_definite(matrix):
        return matrix

    # Iteratively adjust eigenvalues
    while not is_positive_definite(matrix):
        eigenvalues, eigenvectors = np.linalg.eigh(matrix)
        # Ensure eigenvalues are above the tolerance
        eigenvalues = np.maximum(eigenvalues, tol)
        # Reconstruct the matrix
        matrix = eigenvectors @ np.diag(eigenvalues) @ eigenvectors.T
        # Symmetrize again to maintain numerical stability
        matrix = (matrix + matrix.T) / 2

    return matrix


def corr_matrix(corr_filepath):
    print("Computing Correlation")
    corr_df       = pd.read_csv(corr_filepath)
    variables     = corr_df.columns.values
    matrix   = corr_df.values
    matrix = cov_bending(matrix)

    return matrix


def mle_FA(num_factors, corr_matrix):

    fa = FactorAnalyzer(rotation='oblimin', method='ml', n_factors=num_factors, is_corr_matrix=True)
    print("Performing Factor Analysis ....")
    start_time = time.time()
    fa.fit(corr_matrix)
    end_time = time.time()
    elapsed_time = end_time - start_time
    print(f"Done. Time taken {elapsed_time:.2f} seconds")

    return fa

def save_loadings(fa_object, variables, factor_filepath):

    # Get the loadings
    loadings = fa_object.loadings_

    # Create a DataFrame to display the loadings
    loadings_df = pd.DataFrame(loadings, index=variables, columns=[f'Factor {i+1}' for i in range(loadings.shape[1])])

    loadings_df.to_csv(factor_filepath, index=False)

    return loadings_df


def plot_items(loadings_df, info_df):
    fig = utils.plot_factor_items(factor_num=1, num_items=15, loadings_df=loadings_df, info_df=info_df)
    fig.savefig(itemPlot_dir + 'factor1_itemsplot.png', transparent=True, bbox_inches="tight")


    fig = utils.plot_factor_items(factor_num=2, num_items=5, loadings_df=loadings_df, info_df=info_df)
    fig.savefig(itemPlot_dir + 'factor2_itemsplot.png', transparent=True, bbox_inches="tight")


    fig = utils.plot_factor_items(factor_num=3, num_items=5, loadings_df=loadings_df, info_df=info_df)
    fig.savefig(itemPlot_dir + 'factor3_itemsplot.png', transparent=True, bbox_inches="tight")


    fig = utils.plot_factor_items(factor_num=4, num_items=4, loadings_df=loadings_df, info_df=info_df)
    fig.savefig(itemPlot_dir + 'factor4_itemsplot.png', transparent=True, bbox_inches="tight")


def plot_scree_plot(fa_object ,plot_filepath, scree_plot_color_pallete):
    eigenvalues, _ = fa_object.get_eigenvalues()

    # Create a scree plot
    plt.figure(figsize=(10, 6))
    sns.barplot(x=np.arange(1, len(eigenvalues) + 1), y=eigenvalues, palette=scree_plot_color_pallete)
    plt.title('Scree Plot of Eigenvalues', fontsize=16)
    plt.xlabel('Factor Number', fontsize=14)
    plt.ylabel('Eigenvalue', fontsize=14)
    plt.xticks(np.arange(1, len(eigenvalues) + 1))  # Set x-ticks to factor numbers
    sns.despine()

    plt.savefig("example_scree_plot.png", format="png", dpi=400, transparent=True)
    plt.savefig(plot_filepath, format='pdf')

def sort_loadings_df(abs_loadings_df, savepath):
    # Function to sort each column in descending order and get argsort
    sorted_df  = pd.DataFrame({col: abs_loadings_df[col].sort_values(ascending=False).values for col in abs_loadings_df.columns})
    argsort_df = pd.DataFrame({col: abs_loadings_df[col].sort_values(ascending=False).index.values for col in abs_loadings_df.columns})
    output_df  = pd.DataFrame()
    
    for col in abs_loadings_df.columns.values:
        output_df[col] = sorted_df[col]
        output_df[col + ': Variables'] = argsort_df[col].values
    
    output_df.to_csv(savepath, index=False)
    return output_df



def get_factor_score(fa, normalised_data_dir, orig_df_filename, info_df):
    #********************************************************************************
    #Compute Factor Scores and Save them to CSV Files
    #********************************************************************************
    norm_df = pd.read_csv(normalised_data_dir + orig_df_filename)
    norm_df = norm_df[info_df.VariableName]


    # Handle missing data if any in the original data before computing factor scores
    data_matrix = norm_df.to_numpy()

    # We use the method for computing factor scores
    scoring_weights = np.linalg.inv(corr_matrix).dot(fa.loadings_)


    # Replace NaN values in the data_matrix with zeros
    data_matrix_cleaned = np.nan_to_num(data_matrix, nan=0.0)

    # Compute the dot product
    factor_scores = data_matrix_cleaned.dot(scoring_weights)


    # Combine factor scores with the original data
    factor_scores_df = pd.DataFrame(factor_scores, columns=[f"Factor_{i+1}" for i in range(factor_scores.shape[1])])

    factor_scores_df.to_csv(factor_scores_path + factor_score_filename, index=False)

    return factor_scores_df




def main():
    Version_Name = "FAV_1_4/"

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


    orig_df_filename      = "PROCESSED_FAV_1_4.csv"
    info_sheetName        = "Version1.4"
    corr_filename         = "correlation_matrix_FAV_1_4.csv"
    factor_filename       = "factor_loadings_FAV_1_4.csv"
    plot_filename         = "scree_plot_FAV_1_4.pdf"
    factor_score_filename = "scores_FAV_1_4.csv"    

    num_factors = 10

    path_in = "../../DATA/India-DHS-2019-21/processed_data/"   # folder path
    info_df = pd.read_excel(path_in + "VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
    variables = info_df.VariableName.values
    num_variables = len(variables)

    scree_plot_main_colour = "#757573"
    scree_plot_color_pallete = sns.light_palette(scree_plot_main_colour, n_colors=num_variables, reverse=True, as_cmap=False)    


    corr_filepath = corr_matrix_path + corr_filename
    matrix = corr_matrix(corr_filepath)

    fa_object = mle_FA(num_factors, matrix)

    plot_filepath = plot_path + plot_filename
    plot_scree_plot(fa_object, plot_filepath, scree_plot_color_pallete)

    loadings_df = save_loadings(fa_object)

    sorted_loadings_df = sort_loadings_df(loadings_df.abs(), sorted_loadings_path + factor_filename)
    
    get_factor_score(orig_df_filename, info_df)







