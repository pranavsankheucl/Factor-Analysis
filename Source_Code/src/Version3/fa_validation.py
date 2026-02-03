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
import matplotlib as mpl

import utils


mpl.rcParams['font.size'] = 12
mpl.rcParams['font.family'] = 'Times New Roman'
mpl.rcParams['font.style'] = 'normal'
mpl.rcParams['axes.labelsize'] = 14

#************************************************************************
#************************************************************************

# Check validity of BPL variable by correlating with per capita GDP of states
def validate_BPL_variable(df):

    #*********************************************************
    # Get BPL Card Household Data
    #*********************************************************    
    statewise_num_bpl_holders_df = df.groupby("region")["has_bpl"].value_counts()

    indices = statewise_num_bpl_holders_df.index.values
    statewise_num_bpl_holders = statewise_num_bpl_holders_df.values

    num_bpl_holders     = []
    num_non_bpl_holders = []

    for i in range(len(indices)):
        index        = indices[i]
        state_id     = index[0]
        has_bpl_val  = index[1]

        if has_bpl_val == 0:  #No BPL
            num_non_bpl_holders.append(statewise_num_bpl_holders[i])

        if has_bpl_val == 1:  #No BPL
            num_bpl_holders.append(statewise_num_bpl_holders[i])



    # Get Per Capita GDP per state
    state_gdp_filepath = "../DATA/Shared/StateGDP.xlsx"
    state_gdp_df       = pd.read_excel(state_gdp_filepath, sheet_name='CurrentPrices', engine='openpyxl')

    #*********************************************************
    # Plot Map of India with Statewise GDP
    #*********************************************************    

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

    # Perform the fuzzy merge
    states_gdf_gdp_merged = utils.fuzzy_merge(states_gdf, state_gdp_df, "State_Name", "State_Name", threshold=80)

    # Now plot on top of this the GDP data on states

    # Define Cmap
    # Example hex colors for start, middle, and end
    start_color  = "#eda268"
    end_color    = "#713200"

    # Create a custom colormap using LinearSegmentedColormap
    custom_cmap = mcolors.LinearSegmentedColormap.from_list(
        "custom_cmap", [start_color, end_color]
    )

    # Normalize the data range
    norm = mcolors.Normalize(
        vmin=states_gdf_gdp_merged["2020-21"].min(), 
        vmax=states_gdf_gdp_merged["2020-21"].max()
    )

    # Create ScalarMappable with custom colormap
    cmap = cm.ScalarMappable(norm=norm, cmap=custom_cmap)

    norm = mcolors.Normalize(vmin=states_gdf_gdp_merged["2020-21"].min(), vmax=states_gdf_gdp_merged["2020-21"].max())
    cmap = cm.ScalarMappable(norm=norm, cmap="YlGnBu")  # Use the Yellow-Orange-Red colormap    


    states_gdf_gdp_merged.plot(
    ax=ax,
    color=states_gdf_gdp_merged["2020-21"].map(lambda x: cmap.to_rgba(x)),
    edgecolor="black",
    linewidth=0.6,
    )

    cbar = fig.colorbar(cmap, ax=ax, orientation="vertical", shrink=0.5)


    ax.axis("off")
    filename = "state_gdp_IndiaMap.png"
    plt.tight_layout()
    filepath = "../../../Factor_Analysis/Presentations/figures/" + filename
    plt.savefig(filepath, format="png", dpi=300, transparent=True)

        #********************************************************
        # Plot Percentage BPL Holders
        #********************************************************
    fig, ax = plt.subplots(figsize=(12, 12))

    
    NFHS5_state_list = utils.NFHS5_state_list    # State order in NFHS-5 dataset

    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"] = NFHS5_state_list
    num_bpl_holders = np.array(num_bpl_holders)
    num_non_bpl_holders = np.array(num_non_bpl_holders)

    nfhs5_df["Num_BPL_Holders"]     = num_bpl_holders
    nfhs5_df["Num_Non_BPL_Holders"] = num_non_bpl_holders
    nfhs5_df["percentage_bpl_holders"] = 100*num_bpl_holders/(num_bpl_holders + num_non_bpl_holders) 

    # Perform the fuzzy merge
    states_gdf_nfhs_merged = utils.fuzzy_merge(states_gdf, nfhs5_df, "State_Name", "State_Name", threshold=80)


    norm = mcolors.Normalize(vmin=states_gdf_nfhs_merged["percentage_bpl_holders"].min(), vmax=states_gdf_nfhs_merged["percentage_bpl_holders"].max())
    cmap = cm.ScalarMappable(norm=norm, cmap="cividis")  # Use the Yellow-Orange-Red colormap    


    states_gdf_nfhs_merged.plot(
    ax=ax,
    color=states_gdf_nfhs_merged["percentage_bpl_holders"].map(lambda x: cmap.to_rgba(x)),
    edgecolor="black",
    linewidth=0.6,
    )

    cbar = fig.colorbar(cmap, ax=ax, orientation="vertical", shrink=0.5)


    ax.axis("off")
    filename = "state_BPL_Percent_IndiaMap.png"
    plt.tight_layout()
    filepath = "../../../Factor_Analysis/Presentations/figures/" + filename
    plt.savefig(filepath, format="png", dpi=300, transparent=True)


    state_gdp_df       = pd.read_excel(state_gdp_filepath, sheet_name='CurrentPrices', engine='openpyxl')
    from rapidfuzz import process, fuzz
    def match_states(df, state_list):
        matched_indices = []
        for name in df["State_Name"].tolist():
            match = process.extractOne(name, state_list, scorer=fuzz.token_sort_ratio)
            matched_indices.append((name, match[0], match[1], state_list.index(match[0])))
            matched_indices_df = pd.DataFrame(matched_indices, columns=["Matched_State", "NFHS_State", "Score", "Index"])
        return matched_indices_df

    # Perform matching
    matched_indices_df = match_states(state_gdp_df, NFHS5_state_list)
    state_gdp_df["NFHS_State_Index"] = matched_indices_df["Index"]

    state_gdp_df["Num_BPL_Holders"]     = np.array(num_bpl_holders)[state_gdp_df["NFHS_State_Index"].values.astype(int)]
    state_gdp_df["Num_Non_BPL_Holders"] = np.array(num_non_bpl_holders)[state_gdp_df["NFHS_State_Index"].values.astype(int)]
    state_gdp_df["percentage_bpl_holders"] = 100*state_gdp_df["Num_BPL_Holders"]/(state_gdp_df["Num_BPL_Holders"] + state_gdp_df["Num_Non_BPL_Holders"])

    # Scale down GDP Per Capita
    state_gdp_df['2020-21'] = state_gdp_df['2020-21']/10000

    r, p = stats.pearsonr(state_gdp_df["percentage_bpl_holders"], state_gdp_df['2020-21'])

    print(f"Correlation between Statewise Per Capita GDP and Percentage of Households having BPL Card: {r, p}")


    #*********************************************************
    # Plot a regression plot
    #*********************************************************



    regression_line_color = "#6d6875"  # Hex color for regression line
    swarm_point_color = "#b5838d"      # Hex color for points

    g = sns.lmplot(
        x='percentage_bpl_holders', 
        y='2020-21', 
        data=state_gdp_df, 
        scatter=True,
        line_kws={
            'color': regression_line_color, 
            'linewidth': 4.5
        },
        scatter_kws={
            'color': swarm_point_color, 
            'alpha': 0.6, 
            'edgecolor': 'black', 
            'linewidth': 1, 
            's': 32
        },
        ci=95  # Add shaded region for confidence interval
    )
    sns.despine()
    plt.tight_layout()
    plt.savefig("../../../Factor_Analysis/Presentations/figures/bpl_state_gdp.png", format="png", dpi=600, transparent=True)



def validate_with_stategdp(df, factor_scores_df, num_factors, plot_filepath, bar_colors, remove_selected_states, regression_line_color='black', swarm_point_color='blue'):

    # Add column containing state label to dataframe containing factor scores
    factor_scores_df["region"] = df["region"]

    if remove_selected_states:
        df               = df[~df["region"].isin(utils.state_indices_to_exclude)]
        factor_scores_df = factor_scores_df[~factor_scores_df["region"].isin(utils.state_indices_to_exclude)]
        

    # Import Statewise GDP Data
    state_gdp_filepath = "../../DATA/Shared/StateGDP.xlsx"
    state_gdp_df       = pd.read_excel(state_gdp_filepath, sheet_name='CurrentPrices', engine='openpyxl')

    # Create Dataframe of State-Names used in NFHS-5
    NFHS5_state_list       = utils.NFHS5_state_list
    NFHS5_state_short_list = utils.NFHS5_state_short_list
    nfhs5_state_df = pd.DataFrame()
    nfhs5_state_df["State_Name"]     = NFHS5_state_list
    nfhs5_state_df["StateShortName"] = NFHS5_state_short_list

    # Merge Statewise GDP dataframe and NFHS state name
    state_gdp_df = utils.fuzzy_merge(nfhs5_state_df, state_gdp_df, "State_Name", "State_Name", threshold=80)
    if remove_selected_states:
        state_gdp_df = state_gdp_df[~state_gdp_df["State_Name_x"].isin(utils.states_to_exclude)]

    # Create a big figure with subplots
    num_plots = num_factors
    fig, axes = plt.subplots(nrows=num_plots+1, ncols=1, figsize=(10, 5 * (num_plots+1)), constrained_layout=True)

    # Initialize a list to store results
    results = []    
    # Ensure axes is iterable even if there's only one subplot
    if num_plots == 1:
        axes = [axes]

    for factor_num in range(1, num_factors+1):

        # Get average factor score for every state
        score_by_region = factor_scores_df.groupby("region")["Factor_" + str(factor_num)].mean()
        avg_score_region = score_by_region.values
        
        # Add column of Average Factor Score per region to the dataframe
        state_gdp_df["Avg_Factor"+ str(factor_num) + "_Score"] = avg_score_region
        
        # Remove NANs
        valid_data = state_gdp_df[["Avg_Factor" + str(factor_num) + "_Score", "2020-21", "StateShortName"]].dropna()
        # Scale down GDP Per Capita
        valid_data['2020-21'] = valid_data['2020-21'].values/100000

        # Compute Correlation between Statwise GDO and Factor Score    
        r, p = stats.pearsonr(valid_data["Avg_Factor"+ str(factor_num) + "_Score"], valid_data['2020-21'])
        print(f"Correlation between Statewise Per Capita GDP and Factor {factor_num} is: {r, p}")

        # Linear Regression
        # Add constant for linear regression
        x_with_const = sm.add_constant(valid_data["Avg_Factor"+ str(factor_num) + "_Score"].values)
        y            = valid_data['2020-21'].values
        # Linear regression
        model = sm.OLS(y, x_with_const).fit()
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

        
        # Plot Individual Correlations
        # Create the dataframe to plot
        plot_df           = pd.DataFrame()
        plot_df['x']      = valid_data["Avg_Factor" + str(factor_num) + "_Score"]
        plot_df['y']      = valid_data["2020-21"]
        plot_df['labels'] = valid_data["StateShortName"]
        
        ax = axes[factor_num-1]  # Get the corresponding subplot axis

        # Call the function to plot on the given axis
        ax = utils.plot_regression_line_with_labels(ax, plot_df, regression_line_color=regression_line_color, swarm_point_color=swarm_point_color)

        # Set subplot title
        ax.set_title(f"Regression Plot for Factor Number {factor_num}", fontsize=12)
        sns.despine()

    
    ################################################
    # Plot Regression Coef Bar plot
    # Convert results to a DataFrame
    results_df = pd.DataFrame(results)

    if bar_colors == None:
        bar_colors = sns.palette('pastel', n_colors=num_factors)

    ax = utils.plot_regression_coef_bar_plot(axes[-1], results_df, bar_colors)

    # Save Plot
    plt.savefig(plot_filepath, format="pdf")



def validate_with_BPLCard(df, factor_score_df, num_factors, bar_colors, plot_filepath):
    # Add column containing state label to dataframe containing factor scores
    factor_score_df["region"] = df["region"]

    # if remove_selected_states:
    #     df               = df[~df["region"].isin(utils.state_indices_to_exclude)]
    #     factor_score_df = factor_score_df[~factor_score_df["region"].isin(utils.state_indices_to_exclude)]


    bpl_card = df["has_bpl"].values

    results  = []
    for factor_num in range(1, num_factors+1):

        data = pd.DataFrame({'score': factor_score_df["Factor_"+ str(factor_num)].values, 'validation_var': bpl_card})
        data = data.dropna()
        
        x_with_const = sm.add_constant(data.score.values)
        y = data.validation_var.values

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

    # Save the plot
    if bar_colors == None:
        bar_colors = sns.palette('pastel', n_colors=num_factors)

    fig, ax = plt.subplots(nrows=1, ncols=1, figsize=(10, 2.6), constrained_layout=True)
    ax = utils.plot_regression_coef_bar_plot(ax, results_df, bar_colors)    
    plt.savefig(plot_filepath, format="pdf")

    
    # # Sample equally from each category
    # sample_fraction = 0.05
    # data = data.groupby('area', group_keys=False).apply(
    #     lambda x: x.sample(frac=sample_fraction / x['area'].nunique())
    # ).reset_index(drop=True)
    # data = data[['score', 'validation_var']]
    # print(data.info())




def plot_bar_plots():

    # Example input data
    coefficients = [0.5, -0.8, 1.2, -0.6]  # List of coefficient values
    conf_int_lower = [0.2, -1.0, 0.9, -0.9]  # Lower bound of confidence intervals
    conf_int_upper = [0.8, -0.6, 1.5, -0.3]  # Upper bound of confidence intervals
    coeff_names = ['Factor 1', 'Factor 2', 'Factor 3', 'Factor 4']  # Names for the factors

    # Optional: List of hex color codes
    color_palette = ['#8e44ad', '#3498db', '#e74c3c', '#2ecc71']  # List of hex colors

    # Create a DataFrame for easy manipulation
    df = pd.DataFrame({
        'Coefficient': coefficients,
        'CI_Lower': conf_int_lower,
        'CI_Upper': conf_int_upper,
        'Factor': coeff_names,
        'Color': color_palette  # Add colors to the DataFrame
    })

    # Create the barplot with error bars (whiskers)
    plt.figure(figsize=(8, 6))
    sns.barplot(x='Factor', y='Coefficient', data=df, palette=df['Color'], ci=None)

    # Add error bars
    for i in range(len(df)):
        plt.errorbar(x=i, 
                     y=df['Coefficient'][i], 
                     yerr=[[df['Coefficient'][i] - df['CI_Lower'][i]], 
                           [df['CI_Upper'][i] - df['Coefficient'][i]]],
                     fmt='none', 
                     color='black', 
                     capsize=5)

    # Customize the plot
    plt.title('Bar Plot of Coefficients with Confidence Intervals', fontsize=16)
    plt.xlabel('Factors', fontsize=14)
    plt.ylabel('Coefficient Values', fontsize=14)
    plt.xticks(rotation=45)  # Rotate factor names if needed
    sns.despine()  # Remove top and right spines
    plt.tight_layout()

    # Show plot
    plt.show()



#************************************************************************
# RUN functions
#************************************************************************

#************************************************************************
# Import data
#************************************************************************


#***************************************************************************
# Version 1.3

# path_in = "../DATA/India-DHS-2019-21/processed_data/"   # folder path
# print(f"Reading Files")
# filename        = "PROCESSED_FAV_1_2.csv" # same file for version 1.3 as 1.2
# df              = pd.read_csv(path_in + filename)
# print(f"Done\n")


# factor_score_filename = "scores_FAV_1_3.csv"
# factor_score_filepath = "OUTPUT/factor_scores/" 
# factor_score_filepath = factor_score_filepath + factor_score_filename
# factor_scores_df = pd.read_csv(factor_score_filepath)

# filename      = "validation_stategdp_FAV_1_3.pdf"
# plot_filepath = "../../../Factor_Analysis/Presentations/figures/" + filename




# # Global paths
# path_in = "../DATA/India-DHS-2019-21/processed_data/"   # folder path
# path_in = path_in + "state_FAV_1_2_2/"
# print(f"Reading Files")
# filename        = "20_data.csv"
# df              = pd.read_csv(path_in + filename)
# print(f"Done\n")


# factor_score_filename = "20_scores_FAV_1_2_1.csv"

# factor_score_filepath = "OUTPUT/factor_scores/" 
# factor_score_filepath = factor_score_filepath + "state_FAV_1_2_2/"
# factor_score_filepath = factor_score_filepath + factor_score_filename
# factor_scores_df = pd.read_csv(factor_score_filepath)


# validate_with_BPLCard(df, factor_scores_df)



Version_Name = "FAV_1_4/"

# Folder where all the factors are stored
factor_path = "OUTPUT/factor_loadings/"
factor_path = factor_path + Version_Name


# Folder where all the sorted loadings are stored
sorted_loadings_path = "OUTPUT/sorted_factor_loadings/"
sorted_loadings_path = sorted_loadings_path + Version_Name

# Folder where all the factor scores are stored
factor_scores_path = "OUTPUT/factor_scores/"
factor_scores_path = factor_scores_path + Version_Name

# Folder where all the original data files are stored
data_dir = "../../DATA/India-DHS-2019-21/processed_data/" 
data_dir = data_dir + Version_Name

plot_filepath = "../../../../Factor_Analysis/Presentations/figures/"


orig_df_filename      = "PROCESSED_FAV_1_4.csv"
info_sheetName        = "Version1.4"
factor_filename       = "factor_loadings_FAV_1_4.csv"
factor_score_filename = "scores_FAV_1_4.csv"

plot_save_file_BPL       = "validation_BPLCard_1_FAV_1_4.pdf"
plot_save_file_StateGDP  = "validation_StateGDP_1_FAV_1_4.pdf"

num_factors = 4

print(f"Reading Files")
df              = pd.read_csv(data_dir + orig_df_filename)
factor_score_df = pd.read_csv(factor_scores_path + factor_score_filename)
print(f"Done\n")





# regression_line_color = "#6d6875"  # Hex color for regression line
# swarm_point_color = "#b5838d"      # Hex color for point
# bar_colors = sns.light_palette("#283618", n_colors=num_factors, as_cmap=False, reverse=True)
# remove_selected_states = True # Remove outlier states
# filepath = plot_filepath + plot_save_file_StateGDP
# validate_with_stategdp(df, factor_score_df, num_factors, filepath, bar_colors, remove_selected_states)


filepath      = plot_filepath + plot_save_file_BPL
bar_colors = sns.light_palette("#274472", n_colors=num_factors, as_cmap=False, reverse=True)
validate_with_BPLCard(df, factor_score_df, num_factors, bar_colors, filepath)










# path_in = "../../DATA/India-DHS-2019-21/processed_data/"   # folder path
# print(f"Reading Files")
# filename        = "PROCESSED_FAV_1_2.csv"
# df              = pd.read_csv(path_in + filename)
# print(f"Done\n")

# factor_score_filename = "scores_FAV_1_3.csv"
# factor_score_filepath = "OUTPUT/factor_scores/"
# factor_score_filepath = factor_score_filepath + factor_score_filename
# factor_score_df = pd.read_csv(factor_score_filepath)

# filename      = "validation_stategdp_1_FAV_1_3.pdf"
# plot_filepath = "../../../Factor_Analysis/Presentations/figures/" + filename

# num_factors = 5
# regression_line_color = "#6d6875"  # Hex color for regression line
# swarm_point_color = "#b5838d"      # Hex color for point
# bar_colors = sns.light_palette("blue", n_colors=num_factors, as_cmap=False, reverse=True)
# remove_selected_states = True # Remove outlier states
# validate_with_stategdp(df, factor_score_df, num_factors, plot_filepath, bar_colors, remove_selected_states)




