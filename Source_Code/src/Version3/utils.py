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
import rpy2.robjects as ro
from rpy2.robjects import r, numpy2ri
import sys
from matplotlib.gridspec import GridSpec
from collections import Counter
from matplotlib.text import Text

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

    # # Define each condition as a lambda function in a list
    # conditions = [
    #     lambda i, j: var_class[i] == 1 and var_class[j] == 1,
    #     lambda i, j: num_labels[i] == 2 and num_labels[j] == 2 and var_class[i] == 2 and var_class[j] == 2,
    #     lambda i, j: num_labels[i] > 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2,
    #     lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 1,
    #     lambda i, j: num_labels[i] == 2 and catVar_type[i] == 2 and var_class[j] == 1,
    #     lambda i, j: num_labels[j] == 2 and catVar_type[j] == 2 and var_class[i] == 1,
    #     lambda i, j: num_labels[i] > 2 and catVar_type[i] == 2 and var_class[j] == 1,
    #     lambda i, j: num_labels[j] > 2 and catVar_type[j] == 2 and var_class[i] == 1,
    #     lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and var_class[j] == 1,
    #     lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and var_class[i] == 1,
    #     lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and var_class[j] == 1,
    #     lambda i, j: num_labels[j] > 2 and catVar_type[j] == 1 and var_class[i] == 1,
    #     lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] == 2 and catVar_type[j] == 2,
    #     lambda i, j: num_labels[j] > 2 and catVar_type[j] == 1 and num_labels[i] == 2 and catVar_type[i] == 2,
    #     lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2,
    #     lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2,
    #     lambda i, j: num_labels[i] > 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2,
    #     lambda i, j: num_labels[j] > 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2,
    #     lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 1,
    #     lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 1,
    #     lambda i, j: num_labels[i] == 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2,
    #     lambda i, j: num_labels[j] == 2 and catVar_type[j] == 2 and num_labels[i] > 2 and catVar_type[i] == 2
    # ]

    conditions = [
        lambda i, j: var_class[i] == 1 and var_class[j] == 1,
        lambda i, j: num_labels[i] == 2 and num_labels[j] == 2 and var_class[i] == 2 and var_class[j] == 2,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 2 and var_class[j] == 1,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 2 and var_class[i] == 1,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and var_class[j] == 1,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and var_class[i] == 1,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 1 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 1 and num_labels[i] > 2 and catVar_type[i] == 2,
        lambda i, j: num_labels[i] == 2 and catVar_type[i] == 2 and num_labels[j] > 2 and catVar_type[j] == 2,
        lambda i, j: num_labels[j] == 2 and catVar_type[j] == 2 and num_labels[i] > 2 and catVar_type[i] == 2,
        lambda i, j: num_labels[i] > 2 and catVar_type[i] == 2 and var_class[j] == 1,
        lambda i, j: num_labels[j] > 2 and catVar_type[j] == 2 and var_class[i] == 1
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



def find_non_intersecting_pairs(df, info_df):
    """
    Identify pairs of variables in a DataFrame that have no intersecting values.

    Parameters:
    df (pd.DataFrame): DataFrame containing the data.
    info_df (pd.DataFrame): Information DataFrame containing 'VariableName'.

    Returns:
    list of tuple: Pairs of variable names with no intersecting values.
    """
    num_vars = len(info_df)
    variable_names = info_df["VariableName"].values
    non_intersecting_pairs = []

    for i in range(num_vars):
        column1 = df[variable_names[i]]
        for j in range(i + 1, num_vars):  # Avoid redundant comparisons (i > j)
            column2 = df[variable_names[j]]

            # Create a mask to filter out NaN values from both columns
            mask = ~np.isnan(column1) & ~np.isnan(column2)

            # Filter columns using the mask
            col1_filtered = column1[mask]
            col2_filtered = column2[mask]

            # Check if filtered columns have no intersection
            if col1_filtered.empty or col2_filtered.empty or not np.intersect1d(col1_filtered, col2_filtered).size:
                non_intersecting_pairs.append((variable_names[i], variable_names[j]))

    return non_intersecting_pairs



def is_positive_definite(mat):
    """Check if a matrix is positive definite."""
    try:
        np.linalg.cholesky(mat)
        return True
    except np.linalg.LinAlgError:
        return False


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



def draw_pie_chart(values, colors, labels=None, title="Pie Chart", fontfamily="Times New Roman", fontsize=12):
    """
    Draws a pie chart using an array of values and a list of colors.

    Parameters:
    - values (list or array): Numeric values for the pie chart (e.g., percentages or counts).
    - colors (list): List of colors in hexcode format corresponding to each segment.
    - labels (list, optional): Labels for each segment. Default is None.
    - title (str, optional): Title of the pie chart. Default is "Pie Chart".
    - fontfamily (str, optional): Font family for the labels and title. Default is "Times New Roman".
    - fontsize (int, optional): Font size for the labels and title. Default is 12.
    """
    if len(values) != len(colors):
        raise ValueError("Length of values and colors must be the same.")
    
    # Plot the pie chart
    fig, ax = plt.subplots(figsize=(4, 4))
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=colors,
        autopct='%1.1f%%',
        textprops=dict(color="black", fontfamily=fontfamily, fontsize=fontsize)
    )

    # Set aspect ratio to ensure the circle stays the same size
    ax.set_aspect('equal')

    # Set the title
    ax.set_title(title, fontfamily=fontfamily, fontsize=fontsize+2)

    # Adjust layout
    plt.tight_layout()

    return fig

def first_digit_after_decimal(n):
    """
    Returns the first digit after the decimal point of a number.

    Parameters:
    - n (float or int): The input number.

    Returns:
    - int: The first digit after the decimal point.
    """
    n = abs(n)  # Work with absolute value
    decimal_part = n - int(n)  # Extract decimal part
    return int(decimal_part * 10)  # Get the first digit after the decimal


def round_to_100(a, b):
    """
    Rounds two float numbers to integers such that their sum remains exactly 100.

    Parameters:
    - a (float): First number.
    - b (float): Second number.

    Returns:
    - (int, int): Rounded integers that sum to 100.
    """
    a_rounded = round(a)
    b_rounded = round(b)
    
    # Adjust for rounding errors to ensure sum is exactly 100
    difference = 100 - (a_rounded + b_rounded)

    if difference != 0:
        # Adjust the number with the larger decimal part
        if abs(a - a_rounded) > abs(b - b_rounded):
            a_rounded += difference
        else:
            b_rounded += difference

    return a_rounded, b_rounded


def draw_stacked_bar(data, colors, txt_colour, labels=None, title="Chart", fontfamily="Times New Roman", fontsize=12):
    """
    Draws a horizontal stacked bar chart with segment lengths corresponding to data.

    Parameters:
    - data (list): Proportions that sum to 1.
    - colors (list): List of hex colors for each segment.
    - labels (list, optional): Labels for each segment. Default is None.
    - title (str, optional): Title of the chart. Default is "Chart".
    - fontfamily (str, optional): Font family for the labels and title. Default is "Times New Roman".
    - fontsize (int, optional): Font size for labels and title. Default is 12.
    """
    if len(data) != len(colors):
        raise ValueError("Length of data and colors must be the same.")
    
    if not (sum(data) == 1):
        raise ValueError("Data values must sum to 1.")

    fig, ax = plt.subplots(figsize=(8, 2))  # Adjust size as needed

    # Initialize starting position for stacking
    left = 0
    val1, val2 = round_to_100(data[0]*100, data[1]*100)
    txt_val = [va1, val2]
    for i, value in enumerate(data):
        ax.barh(0, value, color=colors[i], left=left, height=0.5, edgecolor="black", linewidth=6)  # Black border
        x_pos = left + value / 2  # Center of the segment
        

        # # Add percentage label in the center
        # if first_digit_after_decimal(value) == 0:
        #     val_text = f"{value*100:.0f}%"
        # else:
        #     val_text = f"{value*100:.1f}%"
        

        # ax.text(
        #     x_pos, 0, f"{round(value*100):.0f}%", 
        #     ha='center', va='center', fontsize=fontsize, 
        #     fontfamily=fontfamily, color=txt_colour[i]
        # )
        
        left += value  # Update left position for next bar

    # Formatting
    ax.set_xlim(0, 1)  # Ensure the full width is used
    ax.set_yticks([])  # Remove y-axis labels
    ax.set_xticks([])  # Remove x-axis labels
    ax.set_frame_on(False)  # Remove border
    
    ax.set_title(title, fontsize=fontsize + 2, fontfamily=fontfamily)  # Set title

    plt.tight_layout()
    return fig



def plot_factor_items(num_factors, loadings_df, info_df):

    fig, axs = plt.subplots(nrows=num_factors, ncols=1, figsize=(30, 10), constrained_layout=True)
    for factor_index in range(num_factors):
        plot_df = pd.DataFrame()
        plot_df['loadings'] = loadings_df[loadings_df.columns.tolist()[factor_index]].values
        plot_df['items'] = loadings_df.index.tolist()
        # plot_df = plot_df.sort_values(by='loadings', ascending=False)
        colors = ['#747474']*len(plot_df)
        for i in range(len(plot_df)):
            if abs(plot_df.loadings.iloc[i]) > 0.2:
                colors[i] = '#DBA40E'


        sns.barplot(y='loadings', x='items', data=plot_df, palette=colors, edgecolor='black', linewidth=1, ax=axs[factor_index])

        # axs[factor_index].axhline(y=0.2, color='black', linestyle='dashed', linewidth=0.2)
        # axs[factor_index].axhline(y=-0.2, color='black', linestyle='dashed', linewidth=0.2)
        axs[factor_index].set_xlabel(None)
        axs[factor_index].set_ylabel(None)
        
        axs[factor_index].set_xticks([])  # Disable x-ticks
        axs[factor_index].set_ylim(-0.7, 1.1)
        plt.tight_layout()
        sns.despine(ax=axs[factor_index])
        axs[factor_index].spines['bottom'].set_visible(False)

    help_fig, ax = plt.subplots(figsize=(25, 6), constrained_layout=True)

    # Set x-ticks
    ax.set_xticks(range(len(plot_df['items'])))  # Tick positions
    ax.set_xticklabels(plot_df['items'], rotation=90)  # Tick labels rotated

    # Remove y-axis elements
    ax.set_yticks([])  # Remove y-ticks
    ax.yaxis.set_visible(False)  # Hide y-axis

    # Remove spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['bottom'].set_visible(False)  # Optional: Hide bottom spine

    # Hide axis labels
    ax.set_xlabel(None)
    ax.set_ylabel(None)

    return fig, help_fig


def plot_scree_plot(eigenvalues, num_factors):
    fig, ax = plt.subplots(nrows=1, ncols=1, figsize=(18, 6), constrained_layout=True)

    colors = ['#FFFFFF']*len(plot_df)
    for i in range(num_factors):
        colors[i] = '#CF6F47'

    sns.barplot(x=np.arange(1, len(eigenvalues) + 1), y=eigenvalues, palette=colors, edgecolor='black', linewidth=2, ax=ax)
    ax.set_xlabel(None)
    ax.set_ylabel(None)
    ax.set_xticks([])  # Disable x-ticks
    plt.tight_layout()
    sns.despine(ax=ax)

    return fig



def compare_gaussian_powerlaw(data, bins=50):
    """
    Compare how well a 1D data array fits a Gaussian vs. a Power-law distribution.
    Includes visualization of both distributions.

    Parameters:
        data (array-like): 1D numerical data.
        bins (int): Number of bins for histogram.

    Returns:
        dict: Comparison results including log-likelihoods, AIC scores, and best fit.
    """
    data = np.array(data)  # Ensure input is a NumPy array

    # 1. Fit Gaussian (Normal) Distribution
    mu, sigma = stats.norm.fit(data)  # Maximum Likelihood Estimation (MLE)
    log_likelihood_gaussian = np.sum(stats.norm.logpdf(data, mu, sigma))
    aic_gaussian = -2 * log_likelihood_gaussian + 2 * 2  # AIC = -2LL + 2*k (k=2 for mu, sigma)

    # 2. Fit Power-Law Distribution
    fit = powerlaw.Fit(data)
    alpha = fit.power_law.alpha
    log_likelihood_powerlaw = fit.distribution_compare('power_law', 'exponential')[1]  # Second value is log-likelihood difference
    # log_likelihood_powerlaw = fit.power_law.loglikelihood
    aic_powerlaw = -2 * log_likelihood_powerlaw + 2 * 1  # k=1 for alpha

    # 3. Compare AIC Scores
    best_fit = "Gaussian" if aic_gaussian < aic_powerlaw else "Power-law"

    # ---- Plot the Data and Fits ----
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Histogram and Gaussian Fit
    sns.histplot(data, bins=bins, kde=False, stat="density", ax=axes[0], color="gray", edgecolor="black")
    x_vals = np.linspace(min(data), max(data), 1000)
    axes[0].plot(x_vals, stats.norm.pdf(x_vals, mu, sigma), 'r-', label=f'Gaussian Fit\nμ={mu:.2f}, σ={sigma:.2f}')
    axes[0].set_title("Gaussian Fit")
    axes[0].set_xlabel("Data")
    axes[0].set_ylabel("Density")
    axes[0].legend()

    # Power-Law Fit (Log-Log Scale)
    fit.plot_pdf(ax=axes[1], color="gray", label="Empirical Data")
    fit.power_law.plot_pdf(ax=axes[1], linestyle="--", color="red", label=f'Power-Law Fit\nα={alpha:.2f}')
    axes[1].set_title("Power-Law Fit (Log-Log Scale)")
    axes[1].set_xlabel("Data")
    axes[1].set_ylabel("Probability Density")
    axes[1].legend()

    plt.tight_layout()
    plt.show()

    return {
        "Gaussian Log-Likelihood": log_likelihood_gaussian,
        "Gaussian AIC": aic_gaussian,
        "Power-Law Alpha": alpha,
        "Power-Law Log-Likelihood": log_likelihood_powerlaw,
        "Power-Law AIC": aic_powerlaw,
        "Best Fit": best_fit
    }






# def plot_factor_items(factor_num, num_items, loadings_df, info_df):
#     # Define the colors based on the sign of the loading
#     positive_loading_colour = "#84a59d"
#     negative_loading_colour = "#f28482"

#     # Get the loadings for the specified factor (factor_num)
#     factor_loadings = loadings_df.iloc[:, factor_num-1]

#     # Get the absolute values of the loadings and sort by them to get top items
#     sorted_loadings = factor_loadings.abs().sort_values(ascending=False).head(num_items)

#     # Filter the loadings for the top items
#     top_items = sorted_loadings.index
#     # Create a DataFrame for plotting
#     plot_data = pd.DataFrame({
#         'VariableName': top_items,
#         'Loading': factor_loadings[top_items],
#         'Sign': ['Positive' if factor_loadings[item] > 0 else 'Negative' for item in top_items]
#     })
#     plot_data.index = np.arange(num_items)
#     plot_data['Loading'] = plot_data['Loading'].abs()
    
#     plot_data = plot_data.merge(info_df[["VariableName", "ColloqVariableName"]], on="VariableName", how="left", indicator=False)

#     colours = [""]*len(plot_data)
#     positive_sign_indices = plot_data[plot_data['Sign'] == 'Positive'].index
#     for index in positive_sign_indices:
#         colours[index] = positive_loading_colour

#     negative_sign_indices = plot_data[plot_data['Sign'] == 'Negative'].index
#     for index in negative_sign_indices:
#         colours[index] = negative_loading_colour

#     plot_data["colour"] = colours

#     # Create the figure with 2 subplots side by side
#     # fig, ax = plt.subplots(1, 2, figsize=(10, 6))

#     fig = plt.figure(figsize=(10, 6))
#     gs = GridSpec(1, 2, width_ratios=[2, 1], figure=fig)  # Adjust width ratios

#     # Create subplots with GridSpec
#     ax0 = fig.add_subplot(gs[0])  # Left subplot
#     ax1 = fig.add_subplot(gs[1])  # Right subplot (smaller width)


#     # Left subplot: Text labels
#     ax0.axis('off')  # Turn off axis for the left subplot
#     for i, label in enumerate(plot_data['ColloqVariableName'][::-1]):  # Reverse order
#         ax0.text(0, i, label, va='center', ha='right', fontsize=20, color='black')
#     ax0.set_xlim([-0.5, 0])  # Adjust x-axis limits for spacing
#     ax0.set_ylim([-0.5, len(plot_data) - 0.5])  # Adjust y-axis limits to match the bar graph
#     # ax0.set_title("Text Labels", fontsize=20)

#     # Right subplot: Bar plot
#     sns.barplot(x='Loading', y='VariableName', data=plot_data, palette=plot_data['colour'].tolist(), ax=ax1, width=1.0, edgecolor="black")

#     # Title and labels for the bar plot
#     ax1.set_xlabel("")  # Remove x-axis label
#     ax1.set_ylabel("")  # Remove y-axis label
#     # ax1.set_title("Bar Plot", fontsize=14)

#     # Draw a vertical line at x = 0 to the bar plot
#     ax1.axvline(x=0, color='black', linestyle='-', linewidth=1)

#     # Remove both the x-axis and y-axis
#     ax1.axis('off')

#     # Disable both x and y ticks and labels
#     ax1.set_xticks([])  # Disable x-ticks
#     ax1.set_yticks([])  # Disable y-ticks
#     sns.despine(ax=ax1)



#     # Adjust the spacing between the subplots to bring them closer
#     plt.subplots_adjust(wspace=0.05)  # Reduce the space between the subplots


#     # Return the figure
#     return fig


def dict_to_numpy(correlations_dict):
    # Determine the size of the matrix
    max_index = max(max(key) for key in correlations_dict.keys()) + 1
    matrix = np.full((max_index, max_index), np.nan)  # Initialize with NaNs

    # Fill the matrix with values from the dictionary
    for (i, j), value in correlations_dict.items():
        matrix[i, j] = value

    return matrix

def correlate_columns(df1, df2, iteration_col="Iteration"):
    # Get unique iteration values
    iterations = df1[iteration_col].unique()

    # Matrix to store correlations
    correlations = np.zeros((len(iterations), len(df1.columns)-1))

    # Iterate over each iteration value
    for iteration in iterations:
        # Filter rows for the current iteration
        df1_iter = df1[df1[iteration_col] == iteration].drop(columns=iteration_col)
        df2_iter = df2[df2[iteration_col] == iteration].drop(columns=iteration_col)
        # Compute correlations for matching columns
        for col in df1_iter.columns:
            if col in df2_iter.columns:
                # corr = df1_iter[col].corr(df2_iter[col])
                corr = df1_iter[col].corr(df2_iter[col], method="spearman")
                position = df1.columns.get_loc(col)
                correlations[iteration, position] = corr

    return correlations


def plot_heatmap(fig, ax, matrix, xticks, mask, color_scheme="coolwarm", title="Heatmap", colorbar=True):
    """
    Plots a heatmap using seaborn.

    Parameters:
        matrix (2D array-like): The matrix to be visualized as a heatmap.
        xticks (list): Labels for the x-axis.
        yticks (list): Labels for the y-axis.
        color_scheme (str): The color scheme for the heatmap (default: 'coolwarm').
        title (str): Title of the heatmap (default: 'Heatmap').
    """
    sns.heatmap(
        matrix,
        annot=False,  # Set to True if you want annotations in the cells
        cmap=color_scheme,
        xticklabels=xticks,
        yticklabels=[],
        linewidths=0.5,        # Add borders between cells
        linecolor='white',     # Border color        
        cbar=colorbar,
        ax=ax,
        mask=mask
    )
    
    # Customize font styles
    plt.xticks(fontsize=15, fontfamily="Times New Roman", fontweight="normal")
    # plt.yticks(fontsize=12, fontfamily="Times New Roman", fontweight="normal")
    return fig     


def get_nth_element_per_iteration(df, column, n):
    # Group by 'Iteration' and get the nth element in 'Factor 1' for each iteration
    nth_elements = df.groupby('Iteration').nth(n)

    return nth_elements[column]



def get_unique_values_proportions(item_list):
    # Count occurrences of each item in the list
    item_counts = Counter(item_list)
    
    # Calculate the total number of items in the list
    total_items = len(item_list)
    
    # Calculate the proportion for each unique item
    proportions = {item: count / total_items for item, count in item_counts.items()}
    
    # Sort the items by their proportion in descending order
    sorted_proportions = dict(sorted(proportions.items(), key=lambda x: x[1], reverse=True))
    
    return sorted_proportions


def convert_dict_df(list_of_dicts):

    all_values = []
    all_keys   = []
    item_order = []
    for i in range(len(list_of_dicts)):
        dic = list_of_dicts[i]
        all_values = all_values + list(dic.values())
        all_keys   = all_keys   + list(dic.keys())
        item_order = item_order + [i+1]*len(list(dic.keys()))

    df = pd.DataFrame()
    df["Values"]    = all_values
    df["VariableName"] = all_keys
    df["ItemOrder"] = item_order

    return df


import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

def generate_sequential_colors(base_color, num_colors):
    """
    Generate a sequential list of colors based on a base color, getting darker.
    
    Args:
        base_color (str): The base color in hex format (e.g., "#e09f3e").
        num_colors (int): Number of sequential colors to generate.
        
    Returns:
        list: A list of hex color codes.
    """
    # Convert the base color to an RGB value
    base_rgb = mcolors.to_rgb(base_color)
    
    # Create a range of lightness values, from lighter (1.0) to darker (base color)
    lightness_steps = [1 - (i / (num_colors + 1)) for i in range(1, num_colors + 1)]
    
    # Generate colors by scaling the RGB components
    sequential_colors = [
        mcolors.to_hex(tuple(c * lightness for c in base_rgb))
        for lightness in lightness_steps
    ]
    
    return sequential_colors

from matplotlib.transforms import Bbox

def get_max_width(fig, ax):
    # Plot the bar
    bar = ax.barh(0, 1, left=0, height=1, color='white', edgecolor='black')
    bar_bbox = Bbox.union([patch.get_window_extent(renderer=fig.canvas.get_renderer()) for patch in ax.patches if patch.get_x() == 0 and patch.get_width() == 1])
    max_width = bar_bbox.width        
    # Remove the bar after plotting
    bar[0].remove()

    return max_width


def plot_stacked_bars_with_text(plot_df_part1, plot_df_part2, factor_num):

    fig, ax = plt.subplots(figsize=(5, plot_df_part1.ItemOrder.nunique()))
    height = 2
    y_pos = []
    for i in range(plot_df_part1.ItemOrder.nunique()):
        y_pos = y_pos + [1 + 5*i]
    y_pos = y_pos[::-1]

    length = []
    for i in range(plot_df_part1.ItemOrder.nunique()):
        filt_df = plot_df_part1[plot_df_part1.ItemOrder == i+1]
        length.append(len(filt_df))
    max_length = np.max(length)
    
    max_width = get_max_width(fig, ax)

    for i in range(plot_df_part1.ItemOrder.nunique()):
        filt_df = plot_df_part1[plot_df_part1.ItemOrder == i+1]
        bottom = 0  # Bottom of the first section (start at 0)

        
        base_color = "#f59d9b"
        num_colors = max_length
        colors = generate_sequential_colors(base_color, 5)
        
        print(f"Part 1: ItemOrder: {i} Item Names: {filt_df.ColloqVariableName.to_list()}")
        for j in range(len(filt_df)):
            value = filt_df["Values"].iloc[j]
            # Create the text instance and add it to the axis
            txt = ax.text(bottom + value / 2, y_pos[i] , filt_df.ColloqVariableName.iloc[j], ha='center', va='center', fontsize=17, color='black', fontfamily='Times New Roman')
            bbox = txt.get_window_extent() # Get the bounding box in display coordinates (in pixels)
            text_width = bbox.width
            bar_width = max_width*value
            # If text is within the box, add it at the center, else shift it at the end of the box.
            if text_width < bar_width:
                pass # do nothing because text is already added
            else:
                txt.remove() # Remove the text from the axis
                
                # new_x, new_y = get_new_pos(len(filt_df), txt, j, height)
                # txt.set_position((new_x, new_y))  # Set the new position
                # txt.set_fontsize(8)


            ax.barh(y_pos[i], value, left=bottom, height=height, color=colors[j], edgecolor='black')    
            
            bottom += value  # Update bottom for next section
                
    y_pos = list(np.array(y_pos) + 2)
    for i in range(plot_df_part2.ItemOrder.nunique()):
        filt_df = plot_df_part2[plot_df_part2.ItemOrder == i+1]
        bottom = 0  # Bottom of the first section (start at 0)
        
        base_color = "#83c5be"
        num_colors = max_length
        colors = generate_sequential_colors(base_color, 5)
        print(f"Part 2: ItemOrder: {i} Suborder: {j} Item Name: {filt_df.ColloqVariableName.to_list()}")    
        for j in range(len(filt_df)):
            value = filt_df["Values"].iloc[j]
            # Create the text instance and add it to the axis
            txt = ax.text(bottom + value / 2, y_pos[i] , filt_df.ColloqVariableName.iloc[j], ha='center', va='center', fontsize=17, color='black', fontfamily='Times New Roman')
            bbox = txt.get_window_extent() # Get the bounding box in display coordinates (in pixels)
            text_width = bbox.width
            bar_width = max_width*value
            # If text is within the box, add it at the center, else shift it at the end of the box.
            if text_width < bar_width:
                pass # do nothing because text is already added
            else:
                txt.remove() # Remove the text from the axis
                print(f"Part 2: ItemOrder: {i} Suborder: {j} Item Name: {filt_df.ColloqVariableName.iloc[j]}")
                # new_x, new_y = get_new_pos(len(filt_df), txt, j, height)
                # txt.set_position((new_x, new_y))  # Set the new position
                # txt.set_fontsize(8)
        
            ax.barh(y_pos[i], value, left=bottom, height=height, color=colors[j], edgecolor='black')    
            
            bottom += value  # Update bottom for next section

    # Remove both the x-axis and y-axis
    ax.axis('off')

    # # Left subplot: Text labels
    # if factor_num == 0:    
    #     for i in range(plot_df_part1.ItemOrder.nunique()):  # Reverse order
    #         ax.text(0, y_pos[i], "Item " + str(i+1), va='center', ha='right', fontsize=17, color='black', fontfamily='Times New Roman')

    # Disable both x and y ticks and labels
    ax.set_xticks([])  # Disable x-ticks
    ax.set_yticks([])  # Disable y-ticks
    sns.despine(ax=ax)


    return fig

def plot_colorbar_with_values(values, colors, orientation='horizontal'):
    if len(values) != len(colors):
        raise ValueError("Length of values and colors must be the same.")

    # Normalize values
    norm = mcolors.Normalize(vmin=min(values), vmax=max(values))
    
    # Create colormap from the given colors
    cmap = mcolors.LinearSegmentedColormap.from_list("custom_cmap", list(zip(norm(values), colors)))

    # Create figure
    fig, ax = plt.subplots(figsize=(8, 2) if orientation == 'horizontal' else (2, 8))

    # Create colorbar
    cb = plt.colorbar(cm.ScalarMappable(norm=norm, cmap=cmap), cax=ax, orientation=orientation)

    # Set colorbar label
    cb.set_label("Values", fontsize=15)

    # # Add values as text alongside the colorbar
    # for val in values:
    #     pos = norm(val)  # Normalize position
    #     if orientation == 'horizontal':
    #         ax.text(pos, -0.2, f"{val:.2f}", ha='center', va='center', fontsize=15, transform=ax.transAxes)
    #     else:
    #         ax.text(-0.2, pos, f"{val:.2f}", ha='center', va='center', fontsize=15, transform=ax.transAxes, rotation=0)

    plt.show()



def spaced_coordinates(y_pos, h, num_points):
    # Generate a range from -h/2 to +h/2
    range_points = np.linspace(-h/2, h/2, num_points)
    
    # Apply a Gaussian weighting to place more points near the center
    weights = np.exp(-0.5 * (range_points / (h/4))**2)  # Gaussian distribution (std = h/4)
    
    # Normalize the weights so that they sum to 1
    weights /= weights.sum()
    
    # Apply weights to the points to make them closer to the center
    coordinates = y_pos + range_points * weights

    return coordinates


def get_new_pos(num_texts, txt, j, height):
    if num_texts == 2:
        new_x = 1.05 # Adjust x (positive to move right, negative to move left)
        _, new_y = txt.get_position()  # keep at the same level as bar
        return new_x, new_y
    if num_texts >  2:
        _, y_pos = txt.get_position()
        coordinates = spaced_coordinates(y_pos, height, num_texts-1)
        new_x = 1.05
        new_y = coordinates[j-1]
        return new_x, new_y
            

def bootstrapping_results(bootstrapping_path, info_df):
    # Factor Loadings
    FL_Part1_df = pd.read_csv(bootstrapping_path + "FL_Part1.csv")
    FL_Part2_df = pd.read_csv(bootstrapping_path + "FL_Part2.csv")
    VI_Part1_df = pd.read_csv(bootstrapping_path + "VI_Part1.csv")
    VI_Part2_df = pd.read_csv(bootstrapping_path + "VI_Part2.csv")

    num_variables = len(info_df)
    num_iterations = len(FL_Part1_df)//num_variables
    iteration_column = np.repeat(np.arange(0, num_iterations), num_variables)

    FL_Part1_df["Iteration"] = iteration_column
    FL_Part2_df["Iteration"] = iteration_column
    VI_Part1_df["Iteration"] = iteration_column
    VI_Part2_df["Iteration"] = iteration_column

    FL_correlations = correlate_columns(FL_Part1_df, FL_Part2_df)

    n_factors = FL_correlations.shape[-1]
    # n_factors = 4
    num_iterations = FL_Part1_df["Iteration"].nunique()

    
    factor_list = [f"{i}" for i in range(1, n_factors + 1)]

    FL_correlations = np.mean(FL_correlations, axis=0)
    FL_correlations = FL_correlations[0:n_factors]
    FL_correlations = np.reshape(FL_correlations, (1,len(FL_correlations)))
    # Plot heatmap of factors loadings
    heatmap_fig, ax = plt.subplots(figsize=(10, 3))
    heatmap_fig = plot_heatmap(heatmap_fig, ax, FL_correlations, factor_list, color_scheme=sns.cubehelix_palette(as_cmap=True))
    # heatmap_fig.savefig(bootstrapping_path + 'heatmap.png', transparent=True, bbox_inches="tight")
    # import pdb; pdb.set_trace()
    ax.set_xlabel("Factor Number", fontsize=20, fontfamily="Times New Roman")
    # heatmap_fig.savefig(bootstrapping_path + 'heatmap.pdf', bbox_inches="tight")
    
    
    # Plot structure similarity of factors
    num_top_items_list = [15, 5, 5, 5, 5, 5, 5, 5, 5, 5]
    top_items_matrix_part1 = []
    for factor_num in range(n_factors):
        top_items = []
        num_top_items = num_top_items_list[factor_num]
        for i in range(num_top_items):
            factor_name = "Factor " + str(factor_num+1)
            item_list = get_nth_element_per_iteration(VI_Part1_df, factor_name, i)
            sorted_proportions = get_unique_values_proportions(item_list)
            top_items.append(sorted_proportions)
        top_items_matrix_part1.append(top_items)         
        
    top_items_matrix_part2 = []
    for factor_num in range(n_factors):
        top_items = []
        num_top_items = num_top_items_list[factor_num]
        for i in range(num_top_items):
            factor_name = "Factor " + str(factor_num+1)
            item_list = get_nth_element_per_iteration(VI_Part2_df, factor_name, i)
            sorted_proportions = get_unique_values_proportions(item_list)
            top_items.append(sorted_proportions)
        top_items_matrix_part2.append(top_items)

    for factor_num in range(4):
        print(f"Factor Number: {factor_num}")
        plot_df_part1 = convert_dict_df(top_items_matrix_part1[factor_num])
        plot_df_part1 = plot_df_part1.merge(info_df[["VariableName", "ColloqVariableName"]], on="VariableName", how="left", indicator=False)

        plot_df_part2 = convert_dict_df(top_items_matrix_part2[factor_num])
        plot_df_part2 = plot_df_part2.merge(info_df[["VariableName", "ColloqVariableName"]], on="VariableName", how="left", indicator=False)

        fig = plot_stacked_bars_with_text(plot_df_part1, plot_df_part2, factor_num)
        # fig.savefig(bootstrapping_path + 'factor_' + str(factor_num) +'.pdf', bbox_inches="tight", format='pdf')


def calculate_MPI(df):
    filepath = "stata/mpi_stata_files/cdta/ind_dhs19-21.dta"
    mpi_df = pd.read_stata(filepath, convert_categoricals=False)

    # Selecting indviduals in the original dataset
    mpi_df = mpi_df[mpi_df['ind_id'].isin(df['ind_id'])]
    
    # Keep rows that have all non-missing values
    mpi_df = mpi_df.dropna()

    

    mpi_indicators = ["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]
    weights        = [0.1667, 0.1667, 0.1667, 0.1667, 0.0556, 0.0556, 0.0556, 0.0556, 0.0556, 0.0556]

    deprivation_count = (mpi_df[mpi_indicators] * weights).sum(axis=1)
    mpi_df["deprivation_count"] = deprivation_count

    # Define the cutoff
    cutoff = 1/3
    # Identify the Multidimensionally Poor
    mpi_df['mpoor'] = (mpi_df['deprivation_count'] >= cutoff).astype(int)

    # columns_to_keep = mpi_indicators + ['deprivation_count', 'mpoor']

    mpi_df.to_csv()

    return mpi_df

def extract_bottom_percent_with_indices(array, x):
    """
    Extract values and their indices that are in the bottom x% of the array.
    
    Parameters:
    - array (numpy array or list): Input array of continuous values.
    - x (float): Percentage (0 to 100) to extract from the bottom of the array.
    
    Returns:
    - tuple: (bottom_values, indices)
        - bottom_values (numpy array): Values in the bottom x% of the array.
        - indices (numpy array): Indices of the bottom x% values.
    """
    if not (0 <= x <= 100):
        raise ValueError("x must be between 0 and 100")
    
    # Convert to numpy array if not already
    array = np.array(array)
    
    # Calculate the threshold value for the bottom x%
    threshold = np.percentile(array, x)
    
    # Get boolean mask of values less than or equal to the threshold
    mask = array <= threshold
    
    # Extract the values and their indices
    bottom_values = array[mask]
    indices = np.where(mask)[0]
    
    return bottom_values, indices


def extract_top_percent_with_indices(array, x):
    """
    Extract values and their indices that are in the bottom x% of the array.
    
    Parameters:
    - array (numpy array or list): Input array of continuous values.
    - x (float): Percentage (0 to 100) to extract from the bottom of the array.
    
    Returns:
    - tuple: (bottom_values, indices)
        - bottom_values (numpy array): Values in the bottom x% of the array.
        - indices (numpy array): Indices of the bottom x% values.
    """
    if not (0 <= x <= 100):
        raise ValueError("x must be between 0 and 100")
    
    # Convert to numpy array if not already
    array = np.array(array)
    
    # Calculate the threshold value for the bottom x%
    threshold = np.percentile(array, x)
    
    # Get boolean mask of values more than or equal to the threshold
    mask = array >= threshold
    
    # Extract the values and their indices
    bottom_values = array[mask]
    indices = np.where(mask)[0]
    
    return bottom_values, indices


def get_top_bottom_percent(array, percentage=5):
    """
    Get the top and bottom percentage of an array based on value thresholds.

    Parameters:
    - array (numpy array or list): The input array containing scores.
    - percentage (float): The percentage (between 0 and 100) to extract from the top and bottom.

    Returns:
    - bottom_values (numpy array): Values in the bottom x% of the array.
    - bottom_indices (numpy array): Indices of the bottom x% values.
    - top_values (numpy array): Values in the top x% of the array.
    - top_indices (numpy array): Indices of the top x% values.
    """

    array = np.array(array)  # Convert to numpy array if not already
    lower_threshold = np.percentile(array, percentage)  # Bottom x% threshold
    upper_threshold = np.percentile(array, 100 - percentage)  # Top x% threshold
    
    # Get indices where values are in bottom or top x%
    bottom_indices = np.where(array <= lower_threshold)[0]
    top_indices = np.where(array >= upper_threshold)[0]

    return bottom_indices, top_indices


def compare_variance_range(original_array, indices, colors):
    """
    Compare the variance and range of an original array and its subsample based on given indices.
    
    Parameters:
    - original_array (numpy array or list): Array of continuous values.
    - indices (list or numpy array): Indices to select the subsample.
    
    Returns:
    - stats (dict): Dictionary with variance and range for both arrays.
    """
    # Convert to numpy array
    original_array = np.array(original_array)
    
    # Subsample the array
    subsample_array = original_array[indices]
    
    # Calculate variance and range for original and subsample arrays
    stats = {
        "original_variance": np.var(original_array),
        "subsample_variance": np.var(subsample_array),
        "original_range": np.ptp(original_array),  # ptp gives max - min
        "subsample_range": np.ptp(subsample_array),
    }
    
    # Plot comparison
    fig, ax = plt.subplots(figsize=(10, 8))
    plt.hist(original_array, bins=20, alpha=1, label='Original Array', color=colors[0], edgecolor='black')
    plt.hist(subsample_array, bins=20, alpha=1, label='Subsample Array', color=colors[1], edgecolor='black')
    plt.axvline(np.mean(original_array), color=colors[0], linestyle='dashed', linewidth=1, label='Mean (Original)')
    plt.axvline(np.mean(subsample_array), color=colors[1], linestyle='dashed', linewidth=1, label='Mean (Subsample)')
    
    sns.despine(ax=ax)
    # ax.axis("off")
    # plt.title('Comparison of Original Array and Subsample Array')
    # plt.xlabel('Values')
    # plt.ylabel('Frequency')
    # plt.legend()
    plt.grid(False)
    plt.tight_layout()
    
    
    return stats, fig


def plot_hist(original_array, indices1, indices2, colors):
    """
    Compare the variance and range of an original array and two subsamples based on given indices.
    
    Parameters:
    - original_array (numpy array or list): Array of continuous values.
    - indices1 (list or numpy array): Indices to select the first subsample.
    - indices2 (list or numpy array): Indices to select the second subsample.
    - colors (list): List of three colors [original_color, subsample1_color, subsample2_color].
    
    Returns:
    - stats (dict): Dictionary with variance and range for all arrays.
    """
    # Convert to numpy array
    original_array = np.array(original_array)
    
    # Subsample the arrays
    subsample_array1 = original_array[indices1]
    subsample_array2 = original_array[indices2]
    
    
    # Plot comparison
    fig, ax = plt.subplots(figsize=(10, 8))
    plt.hist(original_array, bins=20, alpha=0.5, label='Original Array', color=colors[0], edgecolor='black')
    plt.hist(subsample_array1, bins=20, alpha=0.7, label='Subsample 1', color=colors[1], edgecolor='black')
    plt.hist(subsample_array2, bins=20, alpha=0.7, label='Subsample 2', color=colors[2], edgecolor='black')

    plt.axvline(np.mean(original_array), color=colors[0], linestyle='dashed', linewidth=1, label='Mean (Original)')
    plt.axvline(np.mean(subsample_array1), color=colors[1], linestyle='dashed', linewidth=1, label='Mean (Subsample 1)')
    plt.axvline(np.mean(subsample_array2), color=colors[2], linestyle='dashed', linewidth=1, label='Mean (Subsample 2)')
    
    sns.despine(ax=ax)
    plt.grid(False)
    plt.legend()
    plt.tight_layout()
    
    return fig



def plot_mpipoor_factor_coefs():

    results  = []
    num_factors = 4
    for factor_num in range(1, num_factors+1):

        data = pd.DataFrame({'score': mpi_df["Factor_"+ str(factor_num)].values, 'MPI_Poor': mpi_df['mpoor']})
        data = data.dropna()
        
        x_with_const = sm.add_constant(data.score.values)
        y = data.MPI_Poor.values

        # Linear regression
        model = sm.Logit(y, x_with_const).fit(disp=0)
        
        # Extract coefficient, confidence intervals, and p-value for the predictor
        coef = model.params[-1]
        ci_lower, ci_upper = model.conf_int()[-1]
        p_value = model.pvalues[-1]
        
        # Store the results in a dictionary
        results.append({
            'Factor': f"Factor {factor_num}",
            'Coefficient': coef,
            'CI_Lower': ci_lower,
            'CI_Upper': ci_upper,
            'P_Value': p_value
        })

    # Logistic Regression Coef Bar plot
    # Convert results to a DataFrame
    results_df = pd.DataFrame(results)

    bar_colors = sns.light_palette("#4297A0", n_colors=num_factors, as_cmap=False, reverse=True)

    fig, ax = plt.subplots(nrows=1, ncols=1, figsize=(10, 2.6), constrained_layout=True)
    ax = utils.plot_regression_coef_bar_plot(ax, results_df, bar_colors)    
    filepath = plot_filepath +  Version_Name.split('/')[0] + 'MPI_regression.pdf'
    plt.savefig(filepath, format="pdf")




def check_variation_within_household(df, hh_col, var_col):
    """
    Check if a column has varying values within the same household.
    
    Parameters:
    - df: DataFrame containing the data.
    - hh_col: Column name indicating household ID.
    - var_col: Column name to check for variation within households.
    
    Returns:
    - Series indicating whether the column varies within each household.
    """
    variation = df.groupby(hh_col)[var_col].nunique() > 1
    return variation.rename(f"Varies within {var_col}")




