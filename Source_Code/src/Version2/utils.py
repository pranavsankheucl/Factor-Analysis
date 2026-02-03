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

###############################################################
###############################################################
#### Define Global Variables
###############################################################
###############################################################


NFHS5_state_list = [
    "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", 
    "Chandigarh", "Chhattisgarh", "Dadra & Nagar Haveli and Daman & Diu", "Goa", "Gujarat", 
    "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka", "Kerala", 
    "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", 
    "Mizoram", "Nagaland", "Delhi", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", 
    "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
]


states_to_exclude = ["Sikkim", "Delhi", "Goa", "Chandigarh"]
state_indices_to_exclude = [NFHS5_state_list.index(state) for state in states_to_exclude]


NFHS5_state_short_list = [
        "ANI", "AP", "ARP", "ASM", "BH",  
        "CHD", "CHG", "DNH", "GOA", "GJ",  
        "HR", "HP", "JK", "JH", "KA",  
        "KL", "LDK", "LKW", "MP", "MH",  
        "MNP", "MEG", "MZ", "NL", "DL",  
        "OD", "PUD", "PB", "RJ", "SK",  
        "TN", "TG", "TR", "UP", "UK", "WB"
    ]



###############################################################
###############################################################
#### Dataframe Handling Functions
###############################################################
###############################################################

def fuzzy_merge(df1, df2, key1, key2, threshold=90, limit=1):
    """
    Fuzzy matches two dataframes based on the specified key columns.
    
    Args:
        df1, df2: DataFrames to merge
        key1, key2: Columns to match
        threshold: Minimum similarity score
        limit: Number of top matches to consider
        
    Returns:
        A merged DataFrame with fuzzy matches and match indices.
    """
    
    # Perform fuzzy matching
    matches = df1[key1].apply(
        lambda x: process.extract(x, df2[key2], limit=limit, score_cutoff=threshold)
    )

    # Extract best match, match score, and index from df2
    df1["Best_Match"] = matches.apply(lambda x: x[0][0] if x else None)
    df1["Match_Score"] = matches.apply(lambda x: x[0][1] if x else None)
    df1["Best_Match_Index"] = matches.apply(lambda x: df2[df2[key2] == x[0][0]].index[0] if x else None)

    # Merge with df2
    merged_df = pd.merge(df1, df2, left_on="Best_Match", right_on=key2, how="left")

    return merged_df


def compute_variance(df):
    var_df = pd.DataFrame()
    var = []
    columns = df.columns
    variances = df.var(axis=0, skipna=True)
    var_df['columns'] = columns
    var_df['variance'] = variances
    return var_df


###############################################################
###############################################################
#### Plotting Functions
###############################################################
###############################################################



def get_cmap_colours(start_colour, end_colour):
    # Create a colormap with n_colors
    n_colors = 10  # You can adjust this
    colors = [start_colour, end_colour]
    cmap = LinearSegmentedColormap.from_list("custom_gradient", colors, N=n_colors)
    return cmap


def plot_sorted_factor_loadings(filepath):
    df = pd.read_csv(filepath)
    num_factors = len(df.columns.to_list())//2

    # Set figure size according to number of factors
    plt.figure(figsize=(num_factors*5, 10))

    # Generate pastel colors for each factor
    pastel_colors = sns.color_palette("pastel", num_factors)

    # Set figure size according to the number of factors
    fig, axes = plt.subplots(num_factors, 1, figsize=(20,num_factors * 5), constrained_layout=True)


    for factor_num in range(1, num_factors+1):
        loadings = df["Factor " + str(factor_num)]
        items = df["Factor " + str(factor_num) + ": Variables"]
        
        
        length = len(loadings)
        loadings = loadings[:length]
        items = items[:length]

        # Create a sequential dark palette based on the pastel color
        factor_palette = sns.dark_palette(pastel_colors[factor_num-1],n_colors=length, as_cmap=False, reverse=True)

        # Create the bar plot as a subplot
        sns.barplot(ax=axes[factor_num-1], x=items, y=loadings, palette=factor_palette)
        
        axes[factor_num-1].set_title(f"Factor {factor_num}")
        axes[factor_num-1].tick_params(axis='x', rotation=90)
        axes[factor_num-1].set_xlabel("Variables")
        axes[factor_num-1].set_ylabel("Loadings")

    # Show the final figure with all subplots
    plot_filepath = sorted_loadings_path + "itemsPlot_" + filepath.split("/")[-1].split(".")[0] + ".pdf"
    plt.savefig(plot_filepath, format='pdf')


def plot_regression_line_with_labels(ax, df, regression_line_color, swarm_point_color, regression_linewidth=2, swarm_point_size=45, swarm_point_linewidth=1.5, alpha=0.6):
    """
    Plots a regression line with scatter points and optional labels.
    
    Args:
        ax (matplotlib.axes._subplots.AxesSubplot): The subplot axis to plot on.
        df (DataFrame): DataFrame with at least:
            - 'x': Independent variable
            - 'y': Dependent variable
            - 'labels' (optional): Text labels to display on points.
        regression_line_color (str): Color of the regression line.
        swarm_point_color (str): Color of the scatter points.

    Returns:
        ax: The updated axis with the regression plot.
    """

    sns.regplot(
        x="x", 
        y="y", 
        data=df, 
        ax=ax,
        scatter=True,
        line_kws={'color': regression_line_color, 'linewidth': regression_linewidth},
        scatter_kws={'color': swarm_point_color, 'alpha': alpha, 'edgecolor': 'black', 'linewidth': swarm_point_linewidth, 's': swarm_point_size}
    )

    if "labels" in df.columns:
        # Add text labels at scatter points
        for i, row in df.iterrows():
            ax.text(
                row["x"],  
                row["y"],  
                row["labels"],  
                fontsize=10,
                fontfamily="Times New Roman",
                ha='right', 
                va='bottom', 
                color='black'
            )

    # Remove axis labels and apply clean styling
    ax.set_xlabel("")
    ax.set_ylabel("")
    sns.despine(ax=ax)

    return ax  # Return the modified axis



def plot_regression_coef_bar_plot(ax, results_df, bar_colors):
    """
    Plots a bar plot of regression coefficients with error bars.

    Parameters:
    - ax: Matplotlib Axes object to plot on.
    - results_df: DataFrame containing 'Factor', 'Coefficient', 'CI_Lower', and 'CI_Upper' columns.
    - bar_colors: List of colors for the bars.
    
    Returns:
    - ax: The updated matplotlib Axes object.
    """

    # Plot barplot
    sns.barplot(
        x='Factor', 
        y='Coefficient', 
        data=results_df, 
        palette=bar_colors, 
        ci=None, 
        ax=ax
    )

    # Add error bars for confidence intervals
    for idx, row in results_df.iterrows():
        ax.errorbar(
            x=idx, 
            y=row['Coefficient'], 
            yerr=[[row['Coefficient'] - row['CI_Lower']], [row['CI_Upper'] - row['Coefficient']]], 
            fmt='none', 
            color='black', 
            capsize=5
        )

    # Customize labels and aesthetics
    ax.set_xlabel('Factors', fontsize=14)
    ax.set_ylabel('Coefficient', fontsize=14)
    ax.axhline(0, color='gray', linestyle='--', linewidth=0.8)  # Add horizontal reference line at 0
    sns.despine(ax=ax)

    return ax  # Return the updated Axes object




def normalize_origdata(df, info_df):
    # Initialize encoders and imputers
    ordinal_encoder = OrdinalEncoder()
    scaler = StandardScaler()
    imputer = SimpleImputer(strategy='mean')  # Mean imputation for numeric variables

    # Loop through info_df to preprocess the data
    for i, row in info_df.iterrows():
        var_name = row['VariableName']
        var_class = row['Class']
        cat_type = row['CatType']
        print(var_name)
        if var_class == 1:  # Numeric variable
            # Standardize the numeric variables
            non_nan_values = df[var_name].dropna().values.reshape(-1, 1)
            scaler.fit(non_nan_values)
            df[var_name] = df[var_name].apply(lambda x: scaler.transform([[x]])[0][0] if pd.notna(x) else np.nan)

            # # Impute missing values if necessary
            # df[var_name] = imputer.fit_transform(df[[var_name]])
        
        elif var_class == 2:  # Categorical variable
            # Ordinal encoding for ordinal variables
            if cat_type == 2 and df[var_name].nunique() > 2:  # Ordinal
            
                # Extract non-NaN values from the column
                non_nan_values = df[var_name].dropna().values.reshape(-1, 1)            
                # Fit the OrdinalEncoder only on non-NaN values
                ordinal_encoder.fit(non_nan_values)
                # Transform the entire column, preserving NaN values where they are
                df[var_name] = df[var_name].apply(lambda x: ordinal_encoder.transform([[x]])[0][0] if pd.notna(x) else np.nan)

            # # Impute missing values if necessary
            # data[var_name] = imputer.fit_transform(data[[var_name]])    
    return df


def plot_india_states(cmap, save_path):

    # Directory for all Shapefiles of India
    map_data_dir = "../DATA/IndiaMaps/"
    filepath = map_data_dir + "India-State-and-Country-Shapefile/India_State_Boundary.shp"
    states_gdf = gpd.read_file(filepath)

    # Plot Map of India with state boundaries and without colour
    fig, ax = plt.subplots(figsize=(12, 12))
    states_gdf.plot(
        ax=ax,
        color='none',
        edgecolor="black",
        linewidth=0.6,
    )

    # Load the state boundaries shapefile
    filepath = map_data_dir + "India-State-and-Country-Shapefile/India_State_Boundary.shp"
    states_gdf = gpd.read_file(filepath)    

    # Set Seaborn style
    sns.set_theme(style="whitegrid")

    # Create a color palette with unique colors for states
    num_states = len(states_gdf)
    # cmap = ListedColormap(sns.color_palette("mako", num_states))
    if cmap == None:
        cmap = ListedColormap(sns.color_palette("pastel", num_states))



    states_gdf = states_gdf[states_gdf['State_Name'].isin(['Maharashtra', 'Kerala'])]


    # Plot the state boundaries
    fig, ax = plt.subplots(figsize=(12, 12))
    states_gdf.plot(
        ax=ax,
        color=states_gdf["color_id"].map(lambda x: cmap(x)),
        edgecolor="black",
        linewidth=0.6,
    )

    # states_gdf.plot(
    #     ax=ax,
    #     color=["#023047", "#fb8500"],
    #     edgecolor="black",
    #     linewidth=0.6,
    # )


    # If you want to print text on the states uncomment below
    # for _, row in states_gdf.iterrows():
    #     centroid = row.geometry.centroid
    #     plt.text(
    #         centroid.x,
    #         centroid.y,
    #         s=row["State_Name"],
    #         fontsize=8,
    #         ha="center",
    #         color="black",
    #     )

    # Add title and styling
    # ax.set_title("Map of India with State Boundaries", fontsize=16, weight="bold")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(save_path, format="jpeg", dpi=100, transparent=True)




###############################################################
###############################################################
#### Matrix Processing
###############################################################
###############################################################


def check_NA_in_corr(params, mat):
    # Find indices of NaN values
    nan_indices = np.argwhere(np.isnan(mat))
    
    # Sort each pair so that order doesn't matter
    sorted_array = np.sort(nan_indices, axis=1)

    # Get unique pairs
    unique_pairs = np.unique(sorted_array, axis=0)
    
    nan_params = parameters[unique_pairs]
    print(nan_params)



###############################################################
###############################################################
#### Data Quality Checking
###############################################################
###############################################################
# Check if number of actual labels of categorical variables are actually equal to the ones mentioned in the information dataframe
def validate_categorical_labels(df, info_df):
    """
    Validates if the number of unique labels in categorical columns of the dataframe 
    matches the expected number of labels from the info_df.

    Parameters:
    df (pd.DataFrame): Main dataframe containing the data.
    info_df (pd.DataFrame): Dataframe with metadata about the expected number of labels.

    Returns:
    pd.DataFrame: A DataFrame listing mismatched columns with their actual and expected label counts.
    """
    # Filter info_df for categorical columns (Class = 2)
    categorical_info = info_df[info_df["Class"] == 2]

    # Initialize a list to store mismatched results
    mismatched_columns = []

    # Iterate through the filtered categorical info
    for _, row in categorical_info.iterrows():
        variable_name = row["VariableName"]
        expected_labels = row["numLabels"]

        # Check if the column exists in the main dataframe
        if variable_name in df.columns:
            # Calculate the actual number of unique non-NA labels in the column
            actual_labels = df[variable_name].nunique(dropna=True)

            # Compare actual and expected labels
            if actual_labels != expected_labels:
                mismatched_columns.append({
                    "VariableName": variable_name,
                    "ExpectedLabels": expected_labels,
                    "ActualLabels": actual_labels
                })

    # Convert mismatched results into a DataFrame for easy inspection
    mismatched_df = pd.DataFrame(mismatched_columns)

    return mismatched_df

def check_correlation_types(info_df):

    variables   = info_df.VariableName 
    var_class   = info_df.Class         # 1 = Numeric ; 2 = Categorical
    catVar_type = info_df.CatType       # 1 = Nominal ; 2 = Ordinal
    num_labels  = info_df.numLabels     # Number of unique values

    # Define each condition as a lambda function in a list
    conditions = [
        lambda i, j: var_class[i] == 1 and var_class[j] == 1,
        lambda i, j: num_labels[i] == 2 and num_labels[j] == 2 and var_class[i] == 2 and var_class[j] == 2,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 1,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 2 and var_class[j] == 1,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 2 and var_class[i] == 1,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 2 and var_class[j] == 1,
        lambda i, j: num_labels[j] > 2 and catVar_type[j] == 2 and var_class[i] == 1,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and var_class[j] == 1,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and var_class[i] == 1,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and var_class[j] == 1,
        lambda i, j: num_labels[j] > 2 and catVar_type[j] == 1 and var_class[i] == 1,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] == 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[j] > 2 and catVar_type[j] == 1 and num_labels[i] == 2 and catVar_type[i] == 2,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[j] > 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 1,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 1,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 2 and num_labels[i] > 2 and catVar_type[i] == 2
    ]

    # Initialize num_corr_cat with zero counts, one for each condition.
    num_corr_cat = [0] * len(conditions)  # Update the number based on your total conditions
    overlap_count = {}  # Dictionary to track overlaps between conditions
    num_vars = len(variables)
    count = 0
    # Iterate through variable pairs
    for i in range(num_vars):
        for j in range(i, num_vars):  # Using range(i, num_vars) skips i > j

            if i > j:
                continue 
            else:
                count = count + 1

                # Track which conditions are met for the current i, j
                satisfied_conditions = [index for index, condition in enumerate(conditions) if condition(i, j)]
                # Count individual hits
                if len(satisfied_conditions) == 0:
                    print(variables[i], variables[j])
                for index in satisfied_conditions:
                    num_corr_cat[index] += 1

                # Count overlaps if two or more conditions are satisfied
                if len(satisfied_conditions) > 1:
                    # Create a tuple of condition indices for overlap tracking
                    overlap_key = tuple(satisfied_conditions)
                    if overlap_key not in overlap_count:
                        overlap_count[overlap_key] = 0
                    overlap_count[overlap_key] += 1

    print("Number of hits for each condition:", num_corr_cat)
    print("Total:", np.sum(num_corr_cat))
    print("Total Iterations:", count)
    print("Overlap count:", overlap_count)

    if np.sum(num_corr_cat) == count:
        print(f"3:: Total Number of If statement hits = {np.sum(num_corr_cat)}. Total Number of Iterations = {count}. QC Passed")
    else:
        print("3:: QC Failed")



# def find_non_intersecting_pairs(df, info_df):
#     """
#     Identify pairs of variables in a DataFrame that have no intersecting values.

#     Parameters:
#     df (pd.DataFrame): DataFrame containing the data.
#     info_df (pd.DataFrame): Information DataFrame containing 'VariableName'.

#     Returns:
#     list of tuple: Pairs of variable names with no intersecting values.
#     """
#     num_vars = len(info_df)
#     variable_names = info_df["VariableName"].values
#     non_intersecting_pairs = []

#     for i in range(num_vars):
#         column1 = df[variable_names[i]]
#         for j in range(i + 1, num_vars):  # Avoid redundant comparisons (i > j)
#             column2 = df[variable_names[j]]

#             # Create a mask to filter out NaN values from both columns
#             mask = ~np.isnan(column1) & ~np.isnan(column2)

#             # Filter columns using the mask
#             col1_filtered = column1[mask]
#             col2_filtered = column2[mask]

#             # Check if filtered columns have no intersection
#             if col1_filtered.empty or col2_filtered.empty or not np.intersect1d(col1_filtered, col2_filtered).size:
#                 non_intersecting_pairs.append((variable_names[i], variable_names[j]))

#     return non_intersecting_pairs



def find_non_intersecting_pairs(df, info_df):
    """
    Identify pairs of variables in a DataFrame where no row has both values non-missing.

    Parameters:
    df (pd.DataFrame): DataFrame containing the data.
    info_df (pd.DataFrame): Information DataFrame containing 'VariableName'.

    Returns:
    list of tuple: Pairs of variable names where no row has both values non-missing.
    """
    variable_names = info_df["VariableName"].values
    selected_df = df[variable_names]  # Select only relevant columns

    # Create a boolean mask (True = non-missing, False = missing)
    non_nan_mask = selected_df.notna().astype(int)

    # Compute pairwise overlaps using matrix multiplication
    overlap_matrix = non_nan_mask.T @ non_nan_mask  # (num_vars x num_vars) matrix

    # Find non-intersecting pairs
    num_vars = len(variable_names)
    non_intersecting_pairs = [
        (variable_names[i], variable_names[j])
        for i in range(num_vars)
        for j in range(i + 1, num_vars)
        if overlap_matrix.iloc[i, j] == 0  # Fix: Proper indexing for DataFrame
    ]

    return non_intersecting_pairs





def get_max_min_corr(corr_df):
    """
    Get the maximum and minimum values (excluding diagonal) for each column 
    in the correlation matrix.

    Parameters:
        corr_matrix (pd.DataFrame): A square correlation matrix (n x n).

    Returns:
        pd.DataFrame: A DataFrame with columns 'Column', 'Max', and 'Min'.
    """
    # Ensure the input is a DataFrame
    if not isinstance(corr_df, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")

    
    # Create a copy and replace diagonal elements with NaN to exclude them
    corr_no_diag = corr_df.copy()
    np.fill_diagonal(corr_no_diag.values, np.nan)

    # Find max and min for each column excluding the diagonal
    max_values = corr_no_diag.max()
    min_values = corr_no_diag.min()

    # Create a result DataFrame
    result_df = pd.DataFrame({        
        'Column': corr_df.columns,
        'Max': max_values.values,
        'Min': min_values.values
    })

    return result_df



def remove_columns_from_corr(corr_df, columns_to_remove):
    corr_df.index = corr_df.columns
    """
    Remove specified columns and their corresponding rows from a correlation matrix.

    Parameters:
        corr_df (pd.DataFrame): The correlation matrix (n*n DataFrame).
        columns_to_remove (list): List of column names to remove.

    Returns:
        pd.DataFrame: Updated correlation matrix with specified columns and rows removed.
    """
    # Drop the specified columns and their corresponding rows
    updated_corr_df = corr_df.drop(columns=columns_to_remove, errors='ignore').drop(index=columns_to_remove, errors='ignore')
    return updated_corr_df





def get_highly_correlated_pairs(corr_df, threshold=0.9):
    """
    Identify pairs of columns in the DataFrame that have a correlation greater than the given threshold.

    Parameters:
        df (pd.DataFrame): The input DataFrame.
        threshold (float): The correlation threshold (default is 0.9).

    Returns:
        list: A list of tuples containing pairs of highly correlated column names.
    """
    corr_matrix = corr_df.corr().abs()  # Get absolute correlation values
    high_corr_pairs = []

    for i in range(len(corr_matrix.columns)):
        for j in range(i + 1, len(corr_matrix.columns)):
            if corr_matrix.iloc[i, j] > threshold:
                col1, col2 = corr_matrix.columns[i], corr_matrix.columns[j]
                high_corr_pairs.append((col1, col2, corr_matrix.iloc[i, j]))
    
    output_df = pd.DataFrame(high_corr_pairs)
    output_df.columns = ["Var1", "Var2", "Corr_Coeff"]


    return output_df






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



def cattell_nelson_gorsuch_r(eigenvalues):
    r_code = """
            library(nFactors)
            eigenvalues <- c({})
            num_factors <- nCng(eigenvalues, details = TRUE, model = "factors")
            return(num_factors)
            """

    # Convert Python eigenvalues list to R format
    eigen_str = ", ".join(map(str, eigenvalues))
    r_code = r_code.format(eigen_str)
    
    # Execute R code
    result = ro.r(r_code)
    return result


def bartlett_r(eigenvalues):
    r_code = """
            library(nFactors)
            eigenvalues <- c({})
            num_factors <- nBartlett(eigenvalues, N=1485085, details = TRUE, model = "factors")
            return(num_factors)
            """

    # Convert Python eigenvalues list to R format
    eigen_str = ", ".join(map(str, eigenvalues))
    r_code = r_code.format(eigen_str)
    
    # Execute R code
    result = ro.r(r_code)
    return result











































