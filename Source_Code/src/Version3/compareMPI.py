import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import utils
from mpl_toolkits.mplot3d import Axes3D
from sklearn.model_selection import train_test_split
import utils
import statsmodels.api as sm
import scipy.stats as stats


#********************************************************************************
# Setup global paths and variables
#********************************************************************************

Version_Name = "FAV_3_0/"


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

orig_df_filename      = "PROCESSED_FAV_3_0.csv"
info_sheetName        = "Version3Test"
factor_filename       = "factor_loadings_FAV_3.csv"
factor_score_filename = "scores_FAV_3.csv"


#********************************************************************************
# Load and Process Data
#********************************************************************************

# Read Data and Info files
print(f"Reading Files")
filepath        = data_dir + orig_df_filename
df              = pd.read_csv(filepath)
info_df         = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
print(f"Done\n\n")


# Calculate who is Multidimensionally poor
mpi_df = utils.calculate_MPI(df)
factor_scores_df = pd.read_csv(factor_scores_path + factor_score_filename)
factor_scores_df['ind_id'] = df["ind_id"]

# Merge Factor Scores to the Main Dataframe
df = df.merge(factor_scores_df, on="ind_id", how="left", indicator=False)
df = df.rename(columns={'hh_id': 'hh_id_df'})  
# Merge data from main dataframe to MPI Dataframe
mpi_df = mpi_df.merge(df, on="ind_id", how="left", indicator=False)

#********************************************************************************
# Print Correlation of Factor Scores with MPI Poor
#********************************************************************************
# correlations, p_values = [], []
# num_factors = 5
# for factor_num in range(1, num_factors+1):

#   data = pd.DataFrame({'score': mpi_df["Factor_"+ str(factor_num)].values, 'MPI_Poor': mpi_df['mpoor']}).dropna()
    
#   correlation, p_value = stats.pointbiserialr(data['MPI_Poor'], data['score'].values)
#   print(f"Point-Biserial Correlation: {correlation}, p-value: {p_value}")
#   correlations.append(correlation)
#   p_values.append(p_value)

# for factor_num in range(1, num_factors+1):

#   data = pd.DataFrame({'score': mpi_df["Factor_"+ str(factor_num)].values, 'd_count': mpi_df['deprivation_count']}).dropna()
    
#   correlation, p_value = stats.pearsonr(data['d_count'], data['score'].values)
#   print(f"Pearson Correlation: {correlation}, p-value: {p_value}")
#   correlations.append(correlation)
#   p_values.append(p_value)


# correlations = np.array(correlations)
# correlations = np.reshape(correlations, (4,1))
# heatmap_fig, ax = plt.subplots(figsize=(1, 10))
# heatmap_fig = utils.plot_heatmap(heatmap_fig, ax, np.abs(correlations), xticks, color_scheme='coolwarm')
# heatmap_fig.savefig(plot_filepath + 'MPIheatmap.pdf', bbox_inches="tight")



#********************************************************************************
# MPI Poor Dataframe Analysis
#********************************************************************************


living_mpi_indicators = ["d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]
living_mpi_weights    = [0.0556, 0.0556, 0.0556, 0.0556, 0.0556, 0.0556]
living_deprivation_count = (mpi_df[living_mpi_indicators] * living_mpi_weights).sum(axis=1)
mpi_df["living_deprivation_count"] = living_deprivation_count


nutr_mpi_indicators = ["d_cm", "d_nutr"]
nutr_mpi_weights    = [0.1667, 0.1667]
nutr_deprivation_count = (mpi_df[nutr_mpi_indicators] * nutr_mpi_weights).sum(axis=1)
mpi_df["nutr_deprivation_count"] = nutr_deprivation_count

edu_mpi_indicators = ["d_satt", "d_educ"]
edu_mpi_weights    = [0.1667, 0.1667]
edu_deprivation_count = (mpi_df[edu_mpi_indicators] * edu_mpi_weights).sum(axis=1)
mpi_df["edu_deprivation_count"] = edu_deprivation_count

# Select individuals who are multidimensionally poor according to MPI
mpi_poor_df = mpi_df[mpi_df['mpoor'] == 1].reset_index(drop=True)
mpi_poor_df['dsum'] = mpi_poor_df[["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].sum(axis=1).values


mpi_df[["living_deprivation_count", "Factor_2"]].corr()
mpi_poor_df[["Factor_1", "Factor_2", "Factor_3", "Factor_4", "Factor_5", "deprivation_count", "nutr_deprivation_count", "edu_deprivation_count", "living_deprivation_count" ]].corr()

mpi_poor_df[["Factor_1", "house_type", "improved_roof_source", "improved_wall_source", "improved_floor_source"]].corr()

scipy.stats.spearmanr(mpi_not_poor_df['Factor_1'], mpi_not_poor_df['house_type'], nan_policy='omit')


mpi_poor_df[["house_type", 'appliances', 'furniture_num', 'vehicle_type', 'internet',
       'improved_kitchen_location', 'edu_level', 'crowding',
       'hand_washing_agent', 'has_toilet', 'owns_agri_land',
       'improved_drainage', 'cooking_fuel', 'dist_water',
       'improved_toilet_location', 'telephone', 'water_present', 'elct',
       'caste_hh', 'water_treated']].corr()

scipy.stats.spearmanr(column1, column2, nan_policy='omit')

sns.scatterplot(y="house_type", x="Factor_1", data=mpi_poor_df)


mpi_poor_df.groupby("house_type")["Factor_1"].mean() 

mpi_df.groupby("house_type")["Factor_1"].mean() 

mpi_poor_df[mpi_poor_df["house_type"] == 3].deprivation_count.value_counts().sort_index()

mpi_poor_df[mpi_poor_df["house_type"] == 1].deprivation_count.value_counts().sort_index()


mpi_df[["mpoor", "Factor_2"]].corr()

mpi_df[["deprivation_count", "Factor_1"]].corr()


mpi_poor_df['dsum'] = mpi_poor_df[["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].sum(axis=1).values


sns.kdeplot(factor_scores_df[['Factor_1', 'Factor_2', 'Factor_3']], fill=True, color="blue")


# Example Usage:
result = compare_gaussian_powerlaw(factor_scores_df['Factor_1'].dropna().values.flatten())
print(result)


test_df = mpi_poor_df[mpi_indicators] == [0 , 0 , 1, 1, 1, 0, 0, 0, 0 ,0].sum(axis=1)


cols = ["hh_id", "ind_id", "sex_x", "age_x",  "area_x", "region_x", "district", "headship", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"] 

mpi_poor_df[(mpi_poor_df[mpi_indicators] == [0, 0, 1, 1, 0, 0, 0, 0, 1, 0]).all(axis=1)][cols].region_x.unique()

mpi_poor_df[(mpi_poor_df[mpi_indicators] == [1, 1, 0, 0, 0, 0, 1, 0, 0, 0]).all(axis=1)][cols].region_x.unique()


nutr_sani_df  = mpi_poor_df[(mpi_poor_df[mpi_indicators] == [1, 1, 0, 0, 0, 0, 1, 0, 0, 0]).all(axis=1)]
nutr_sani_df = nutr_sani_df[nutr_sani_df['area_x'] == 1] # Urban
nutr_sani_df = nutr_sani_df[nutr_sani_df['hhsize'] ==4] # Small Urban Family lives in pucca house 
# hh_id = 840360069

nutr_sani_df[nutr_sani_df['region_x'] == 25]

nutr_sani_df.region_x.unique()



edu_ckfl_df  = mpi_poor_df[(mpi_poor_df[mpi_indicators] == [0, 0, 1, 1, 0, 0, 0, 0, 1, 0]).all(axis=1)]
edu_ckfl_df = edu_ckfl_df[edu_ckfl_df['area_x'] == 0] # Rural
# Big Rural Family in semi-pucca house
edu_ckfl_df = edu_ckfl_df[edu_ckfl_df['hhsize'] ==8]

# hh_id = 438070095


mpi_poor_df[mpi_poor_df['hh_id'] == 438070095][["sex_x", "age_x"]]
mpi_poor_df[mpi_poor_df['hh_id'] == 840360069][["sex_x", "age_x"]]



mpi_poor_df[mpi_poor_df['hh_id'] == 438070095]['district']

mpi_poor_df[mpi_poor_df['hh_id'] == 840360069][['age_x', 'curr_member_edulevel', 'curr_member_eduyears', "edu_level", "d_school_attendance_all", 'cooking_fuel']]










mpi_not_poor_df = mpi_df[mpi_df['mpoor'] == 0].reset_index(drop=True)
mpi_not_poor_df['dsum'] = mpi_not_poor_df[["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].sum(axis=1).values
mpi_not_poor_df = mpi_not_poor_df[mpi_not_poor_df['deprivation_count'] == 0.2779].reset_index(drop=True)

mpi_not_poor_df = mpi_not_poor_df[mpi_not_poor_df['d_nutr'] == 1]
mpi_not_poor_df = mpi_not_poor_df[mpi_not_poor_df["d_sani"] == 1]
# mpi_not_poor_df = mpi_not_poor_df[mpi_not_poor_df["region_x"] == 31]
mpi_not_poor_df = mpi_not_poor_df[mpi_not_poor_df["d_ckfl"] == 1]
mpi_not_poor_df = mpi_not_poor_df[mpi_not_poor_df["house_type"] == 2]
mpi_not_poor_df[mpi_not_poor_df["region_x"] == 15]

mpi_not_poor_df[["hh_id", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]]

mpi_not_poor_df[["hh_id", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].head(50)

mpi_not_poor_df[mpi_not_poor_df['hh_id'] == 558190019][["hh_id", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]]
mpi_not_poor_df[mpi_not_poor_df['hh_id'] == 558190019].house_type
mpi_not_poor_df[mpi_not_poor_df['hh_id'] == 558190019].improved_wall_source
mpi_not_poor_df[mpi_not_poor_df['hh_id'] == 558190019].improved_floor_source
mpi_not_poor_df[mpi_not_poor_df['hh_id'] == 558190019].improved_roof_source

mpi_not_poor_df[mpi_not_poor_df['hh_id'] == 558190019].district






mpi_poor_df = mpi_df[mpi_df['mpoor'] == 1].reset_index(drop=True)
mpi_poor_df['dsum'] = mpi_poor_df[["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].sum(axis=1).values
mpi_poor_df = mpi_poor_df[mpi_poor_df['deprivation_count'] <= 0.3337].reset_index(drop=True)
# mpi_poor_df = mpi_poor_df[mpi_poor_df["region_x"] == 31]
# mpi_poor_df = mpi_poor_df[mpi_poor_df["hhsize"] == 4]
mpi_poor_df = mpi_poor_df[mpi_poor_df["d_sani"] == 1]
mpi_poor_df = mpi_poor_df[mpi_poor_df["d_ckfl"] == 1]
mpi_poor_df = mpi_poor_df[mpi_poor_df["d_nutr"] == 1]
mpi_poor_df = mpi_poor_df[mpi_poor_df["region_x"] == 5]

mpi_poor_df[mpi_poor_df["hhsize"]==4][["hh_id", "hhsize", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].head(50)





mpi_poor_df[mpi_poor_df['hh_id'] == 203080090][["hh_id", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]]
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090][["hh_id", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]]
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090].district
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090].house_type
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090].improved_wall_source
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090].improved_floor_source
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090].improved_roof_source
mpi_poor_df[mpi_poor_df['hh_id'] == 203080090].improved_roof_source


mpi_poor_df[mpi_poor_df['dsum'] == 4].reset_index(drop=True)[["hh_id", "age_x", "area_x", "region_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].iloc[12000:12060]







np.min(mpi_poor_df.deprivation_count.unique())
mpi_poor_df.deprivation_count.value_counts()






mpi_poor_df = mpi_poor_df[mpi_poor_df['deprivation_count'] == np.min(mpi_poor_df['deprivation_count'].unique())].reset_index(drop=True)

mpi_poor_df[["hh_id", "age_x", "area_x", "d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]].head(50)


mpi_poor_df[(mpi_poor_df[["d_cm", "d_nutr", "d_satt", "d_educ"]] == [0, 0, 1, 1]).all(axis=1)]







import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# Compute the correlation matrix
matrix = mpi_poor_df[["d_nutr", "d_cm", "d_educ", "d_satt", "d_ckfl", "d_sani", "d_wtr", "d_elct", "d_hsg", "d_asst"]].corr().values

# Create upper-triangle mask
mask = np.triu(np.ones_like(matrix, dtype=bool))

# Create a separate mask to ensure diagonal elements are visible but uncolored
diag_mask = np.eye(matrix.shape[0], dtype=bool)

# Set diagonal values to NaN so they appear white
matrix[diag_mask] = np.nan

# Define labels
xticks = ["d_nutr", "d_cm", "d_educ", "d_satt", "d_ckfl", "d_sani", "d_wtr", "d_elct", "d_hsg", "d_asst"]

# Create figure
fig, ax = plt.subplots(figsize=(12, 12))

# Plot heatmap
heatmap = sns.heatmap(
    matrix,
    annot=False,  # Change to True if annotations are needed
    cmap="RdBu_r",  # Color scheme
    xticklabels=xticks,
    yticklabels=xticks,
    linewidths=0.5,        # Add borders between cells
    linecolor='black',     # Border color
    cbar=True,             # Show colorbar
    ax=ax,
    mask=mask & ~diag_mask,  # Mask upper triangle but keep diagonal visible
)

# Remove borders from the entire heatmap
for spine in ax.spines.values():
    spine.set_visible(False)


cbar = heatmap.collections[0].colorbar
cbar.ax.tick_params(labelsize=25)  # Change the font size here
ax.axis("off")
plt.tight_layout()
# plt.show()

fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/MPI_heatmap.pdf", format='pdf')

plt.show()



num_hhs = []
for dep_count in np.sort(mpi_poor_df.deprivation_count.unique()):
    
    filt_df =  mpi_poor_df[mpi_poor_df['deprivation_count'] == dep_count].reset_index(drop=True)
    mpi_indicators = ["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]
    filt_df = filt_df[["hh_id"] + binary_cols]
    filt_df = filt_df.drop_duplicates(subset=["hh_id"]).reset_index(drop=True)
    pairs = find_non_intersecting_pairs_fast(filt_df, mpi_indicators)
    print(dep_count, len(pairs))
    num_hhs.append(len(pairs))


    # binary_matrix = filt_df[mpi_indicators].values  # Convert to NumPy first
    # pair_indices = np.array(pairs).flatten()     # Flatten index pairs
    # all_values = binary_matrix[pair_indices].flatten()  # Fast NumPy indexing

    # flatten_matrix = binary_matrix[pairs, :].reshape(len(pairs), 20)
    # unique_combinations  = np.unique(flatten_matrix, axis=0)
    # # np.save('unique_combinations.npy', unique_combinations)

    # mpi_indicators_1 = ["d_cm_1", "d_nutr_1", "d_satt_1", "d_educ_1", "d_elct_1", "d_wtr_1", "d_sani_1", "d_hsg_1", "d_ckfl_1", "d_asst_1"]
    # mpi_indicators_2 = ["d_cm_2", "d_nutr_2", "d_satt_2", "d_educ_2", "d_elct_2", "d_wtr_2", "d_sani_2", "d_hsg_2", "d_ckfl_2", "d_asst_2"]
    # uniq_cols = mpi_indicators_1 + mpi_indicators_2
    # uniq_df = pd.DataFrame(unique_combinations, columns=uniq_cols)
    # uniq_df['sum1'] = uniq_df[mpi_indicators_1].sum(axis=1)
    # uniq_df['sum2'] = uniq_df[mpi_indicators_2].sum(axis=1)
    # uniq_df['deprivation_count'] = 




mpi_poor_df.region_x.value_counts()


def find_non_intersecting_pairs_fast(df, binary_cols):
    """
    Finds pairs of individuals who do not have any intersecting positive values (1s)
    using fast NumPy matrix operations.

    Parameters:
    - df (pd.DataFrame): Input dataframe.
    - binary_cols (list): List of binary column names.

    Returns:
    - list: A list of tuples containing non-overlapping individual indices.
    """
    

    df = df[["hh_id"] + binary_cols]
    indices = df.index.to_numpy()  # Get indices as NumPy array
    binary_matrix = df[binary_cols].to_numpy(dtype=np.uint8)  # Convert to NumPy array

    # Compute intersection matrix (dot product)
    intersection_matrix = binary_matrix @ binary_matrix.T  # Fast pairwise intersection count

    # Find pairs with no intersection (zero in matrix, excluding diagonal)
    mask = (intersection_matrix == 0)
    np.fill_diagonal(mask, False)  # Ignore self-pairs

    # Extract non-intersecting pairs
    row_idx, col_idx = np.where(mask)  # Get row and column indices of valid pairs
    unique_pairs = [(indices[i], indices[j]) for i, j in zip(row_idx, col_idx) if i < j]

    return unique_pairs




data = [len(mpi_poor_df), len(mpi_df) - len(mpi_poor_df)]
colors = ["#EEEDE7", "#868B8E"]
labels = ['Multidimensionally Poor', '']
fig = utils.draw_pie_chart(data, colors, labels, title="")
fig.savefig(plot_filepath + "Mpoor_piechart.pdf", format='pdf', bbox_inches="tight")

#************************************************
# Rural
rural_df = mpi_df[mpi_df['area_x'] == 0]
rural_mpi_poor_df = mpi_poor_df[mpi_poor_df['area_x'] == 0]
data = [len(rural_mpi_poor_df), len(rural_df) - len(rural_mpi_poor_df)]
colors = ["#EEEDE7", "#868B8E"]
labels = ['Multidimensionally Poor', '']
fig = utils.draw_pie_chart(data, colors, labels, title="")
fig.savefig(plot_filepath + "Rural_Mpoor_piechart.pdf", format='pdf', bbox_inches="tight")

#************************************************
# Urban
urban_df = mpi_df[mpi_df['area_x'] == 1]
urban_mpi_poor_df = mpi_poor_df[mpi_poor_df['area_x'] == 1]
data = [len(urban_mpi_poor_df), len(urban_df) - len(urban_mpi_poor_df)]
colors = ["#EEEDE7", "#868B8E"]
labels = ['Multidimensionally Poor', '']
fig = utils.draw_pie_chart(data, colors, labels, title="")
fig.savefig(plot_filepath + "Urban_Mpoor_piechart.pdf", format='pdf', bbox_inches="tight")


#********************************************************************************************************
# Look at the distrubution of MPI poor people in MPI Indicators
#********************************************************************************************************
mpi_indicators = ["d_cm", "d_nutr", "d_satt", "d_educ", "d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]



for i in range(len(mpi_indicators)):
    colors = ['#FFFFFF', '#444444'] # Not-Deprieved, Deprieved
    txt_colour = ['white', 'white']
    data = mpi_poor_df[mpi_indicators[i]].value_counts(normalize=True).sort_index().values
    fig = draw_stacked_bar(data, colors, txt_colour, title='', fontsize=50)
    fig.savefig(plot_filepath + f"{mpi_indicators[i]}.pdf", format='pdf', bbox_inches="tight")


for i in range(len(mpi_indicators)):
    data = mpi_poor_df[mpi_indicators[i]].value_counts(normalize=True).sort_index().values
    print(f"{mpi_indicators[i]} : Not-Deprieved: {data[0]}, Deprieved: {data[1]}")

#********************************************************************************************************
# According to Deprivation Count, looking at the bottom 5% and the top 5% of the multidimensionally poor
#********************************************************************************************************

# Get density plots of bottom and top percentile
colors      = ['#fff3b0', '#335c67', "#9e2a2b"]
richest_indices_mpi, poorest_indices_mpi = utils.get_top_bottom_percent(mpi_poor_df['deprivation_count'].values, percentage=5)
richest_indices_mpi = richest_indices_mpi[0:len(poorest_indices_mpi)] 
fig = utils.plot_hist(mpi_poor_df['deprivation_count'].values, richest_indices_mpi, poorest_indices_mpi, colors)


