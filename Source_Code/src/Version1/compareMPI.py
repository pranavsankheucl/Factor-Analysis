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

Version_Name = "FAV_1_4/"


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
factor_score_df = pd.read_csv(factor_scores_path + factor_score_filename)
factor_score_df['ind_id'] = df["ind_id"]

# Merge Factor Scores to the Main Dataframe
df = df.merge(factor_score_df, on="ind_id", how="left", indicator=False)

# Merge data from main dataframe to MPI Dataframe
mpi_df = mpi_df.merge(df, on="ind_id", how="left", indicator=False)

#********************************************************************************
# Print Correlation of Factor Scores with MPI Poor
#********************************************************************************
# correlations, p_values = [], []
# num_factors = 5
# for factor_num in range(1, num_factors+1):

#     # data = pd.DataFrame({'score': mpi_df["Factor_"+ str(factor_num)].values, 'MPI_Poor': mpi_df['mpoor']})
    
#   correlation, p_value = stats.pointbiserialr(mpi_df['mpoor'], mpi_df["Factor_"+ str(factor_num)].values)
#   print(f"Point-Biserial Correlation: {correlation}, p-value: {p_value}")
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

# Select individuals who are multidimensionally poor according to MPI
mpi_poor_df = mpi_df[mpi_df['mpoor'] == 1].reset_index(drop=True)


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



#********************************************************************************
# According to Deprivation Count, looking at the bottom 5% and the top 5% of the multidimensionally poor
#********************************************************************************



# Get density plots of bottom and top percentile
colors      = ['#fff3b0', '#335c67', "#9e2a2b"]
richest_indices_mpi, poorest_indices_mpi = utils.get_top_bottom_percentile(mpi_poor_df['deprivation_count'].values, percentage=5)
fig = utils.plot_hist(mpi_poor_df['deprivation_count'].values, richest_indices_mpi, poorest_indices_mpi, colors)
plt.show()

mpi_poor_df.loc[richest_indices_mpi]['house_type'].value_counts(normalize=True).sort_index()
mpi_poor_df.loc[poorest_indices_mpi]['house_type'].value_counts(normalize=True).sort_index()



mpi_poor_df[['deprivation_count', 'd_hsg', 'house_type', 'Factor_3']].corr()


temp_df = pd.DataFrame({'col1': mpi_poor_df['house_type'], 'col2': mpi_poor_df['d_hsg']}).dropna()
scipy.stats.pearsonr(temp_df['col1'], temp_df['col2'])

temp_df = pd.DataFrame({'col1': mpi_poor_df['house_type'], 'col2': mpi_poor_df['Factor_3']}).dropna()
scipy.stats.pearsonr(temp_df['col1'], temp_df['col2'])


test_df = mpi_poor_df[['house_type', 'd_hsg']].dropna()
X = sm.add_constant(test_df['house_type'])
Y = test_df['d_hsg']
# Fit linear regression
model = sm.Logit(Y, X).fit()
# Get log-likelihood values
ll_model = model.llf      # Log-likelihood of fitted model
ll_null = model.llnull    # Log-likelihood of null model (intercept only)

# Compute pseudo R-squared values
r2_cox_snell = 1 - np.exp((2 / len(Y)) * (ll_null - ll_model))
print(f"Cox & Snell's R²: {r2_cox_snell:.4f}")



test_df = mpi_poor_df[['house_type', 'Factor_3']].dropna()
X = sm.add_constant(test_df['house_type'])
Y = test_df['Factor_3']
# Fit linear regression
model = sm.OLS(Y, X).fit()
# Get R-squared (proportion of variance explained)
r_squared = model.rsquared
print(f"Proportion of variance explained: {r_squared:.4f}")




from scipy.stats import kendalltau, spearmanr

test_df = mpi_poor_df[['house_type', 'd_hsg', 'Factor_3']].dropna()
# Compute Kendall's Tau for ordinal var1
tau_var1, p_var1 = kendalltau(test_df["house_type"], test_df["d_hsg"])

# Compute Spearman's Rho for continuous var2
rho_var2, p_var2 = spearmanr(test_df["house_type"], test_df["Factor_3"])

print(f"Kendall's Tau (MPI vs house_type): {tau_var1:.3f} (p = {p_var1:.3f})")
print(f"Spearman's Rho (FA vs house_type): {rho_var2:.3f} (p = {p_var2:.3f})")

mpi_poor_df[['d_cm', 'd_nutr', 'd_satt', 'd_educ', 'd_elct', 'd_wtr', 'd_sani', 'd_hsg', 'd_ckfl', 'd_asst']].corr()


mpi_poor_df[['Factor_1', 'Factor_2', 'Factor_3']].corr()

import pandas as pd
import statsmodels.api as sm
from statsmodels.miscmodels.ordinal_model import OrderedModel


# Fit Ordinal Logistic Regression
X = test_df[['d_hsg', 'Factor_3']].values
y = test_df["house_type"].values
model = OrderedModel(y, X, distr='logit')
result = model.fit(method='bfgs')

# Print results
print(result.summary())








test_df = mpi_poor_df[['house_type', 'd_hsg', 'Factor_3']].dropna()
# Define the two models
model_binary = OrderedModel(test_df['house_type'].values, test_df['d_hsg'].values, distr='logit').fit(method='bfgs')
model_continuous = OrderedModel(test_df['house_type'].values, test_df['Factor_3'].values, distr='logit').fit(method='bfgs')

# Compare pseudo R² values
def pseudo_r2(model):
    ll_null = model.llnull  # Null model log-likelihood
    ll_model = model.llf  # Fitted model log-likelihood
    return 1 - (ll_model / ll_null)

r2_binary = pseudo_r2(model_binary)
r2_continuous = pseudo_r2(model_continuous)

print(f"Pseudo R² (Binary Variable): {r2_binary:.4f}")
print(f"Pseudo R² (Continuous Variable): {r2_continuous:.4f}")



# Extract AIC and BIC
aic_binary, bic_binary = model_binary.aic, model_binary.bic
aic_continuous, bic_continuous = model_continuous.aic, model_continuous.bic

print(f"AIC (Binary): {aic_binary:.2f}, BIC (Binary): {bic_binary:.2f}")
print(f"AIC (Continuous): {aic_continuous:.2f}, BIC (Continuous): {bic_continuous:.2f}")

# Proportion of Variance Explained Plot
r2_total = r2_binary + r2_continuous
r2_binary_pct = r2_binary / r2_total
r2_continuous_pct = r2_continuous / r2_total

# Plot
plt.figure(figsize=(6, 6))
plt.pie([r2_binary_pct, r2_continuous_pct], labels=['Binary Variable', 'Continuous Variable'],
        autopct='%1.1f%%', colors=['lightblue', 'salmon'], startangle=140)
plt.title('Proportion of Variance Explained')
plt.show()




def bootstrap_r2(df, n_bootstraps=1000):
    """ Bootstraps pseudo R² values to compute confidence intervals """
    boot_r2_bin = []
    boot_r2_cont = []
    boot_r2_comb = []

    for _ in range(n_bootstraps):
        boot_sample = df.sample(frac=1, replace=True)
        
        model_b = OrderedModel(boot_sample['house_type'], boot_sample['d_hsg'], distr='logit').fit(method='bfgs', disp=False)
        model_c = OrderedModel(boot_sample['house_type'], boot_sample['Factor_3'], distr='logit').fit(method='bfgs', disp=False)
        model_cb = OrderedModel(boot_sample['house_type'], boot_sample[['d_hsg', 'Factor_3']], distr='logit').fit(method='bfgs', disp=False)
        
        boot_r2_bin.append(pseudo_r2(model_b))
        boot_r2_cont.append(pseudo_r2(model_c))
        boot_r2_comb.append(pseudo_r2(model_cb))

    return boot_r2_bin, boot_r2_cont, boot_r2_comb

boot_r2_bin, boot_r2_cont, boot_r2_comb = bootstrap_r2(test_df)

# Compute Confidence Intervals
ci_low_bin, ci_high_bin = np.percentile(boot_r2_bin, [2.5, 97.5])
ci_low_cont, ci_high_cont = np.percentile(boot_r2_cont, [2.5, 97.5])
ci_low_comb, ci_high_comb = np.percentile(boot_r2_comb, [2.5, 97.5])

print(f"Bootstrap CI (Binary): [{ci_low_bin:.4f}, {ci_high_bin:.4f}]")
print(f"Bootstrap CI (Continuous): [{ci_low_cont:.4f}, {ci_high_cont:.4f}]")
print(f"Bootstrap CI (Combined): [{ci_low_comb:.4f}, {ci_high_comb:.4f}]")




import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

plot_df = mpi_poor_df[['house_type', 'deprivation_count', 'd_hsg', 'Factor_3']].dropna()

# Melt data for easier aggregation
df_melted = plot_df.melt(id_vars=["house_type"], var_name="variable", value_name="value")


# Compute average for each (house_type, variable)
grouped = df_melted.groupby(["house_type", "variable"])["value"].sum().reset_index()

# Set up the plot
fig, ax = plt.subplots(figsize=(8, 6))

# Define y-axis positions for variables
y_labels = ['deprivation_count', 'd_hsg', 'Factor_3']
y_positions = {var: i for i, var in enumerate(y_labels)}

# Define x-axis positions for house_type
x_labels = sorted(plot_df["house_type"].unique())  # Ensure sorted order
x_positions = {house: i for i, house in enumerate(x_labels)}

# Normalize values for circle size scaling
max_val = grouped["value"].max()

# Use Seaborn sequential colormap
cmap = sns.color_palette("Blues", as_cmap=True)

# Plot circles
for _, row in grouped.iterrows():
    x = x_positions[row["house_type"]]
    y = y_positions[row["variable"]]
    size = (row["value"] / max_val) * 500  # Scale radius for better visibility
    color = cmap(row["value"] / max_val)   # Map value to colormap
    
    ax.scatter(x, y, s=size, color=color, alpha=0.7, edgecolors="black")

# Set axis labels and ticks
ax.set_xticks(range(len(x_labels)))
ax.set_xticklabels(x_labels, fontsize=12)
ax.set_yticks(range(len(y_labels)))
ax.set_yticklabels(y_labels, fontsize=12)

# Titles and labels
ax.set_xlabel("House Type", fontsize=14)
ax.set_ylabel("Variables", fontsize=14)
ax.set_title("Average Values Represented by Circle Sizes", fontsize=16)

# Show the plot
plt.show()


contingency_table = pd.crosstab(mpi_poor_df['house_type'], mpi_poor_df['d_hsg'], dropna=True)






mpi_poor_df['deprivation_count'].iloc[richest_indices_mpi].describe()

# Get density plots of bottom and top percentile
poorest_indices_FA1, richest_indices_FA1  = utils.get_top_bottom_percent(mpi_poor_df['Factor_1'].values, percentage=5)
fig = plot_hist(mpi_poor_df['Factor_1'].values, richest_indices_FA1, poorest_indices_FA1, colors)
plt.show()



bottom_living_standards, bottom_indices = utils.extract_bottom_percent_with_indices(mpi_poor_df['deprivation_count'].values, 5)
var_compare, bottom_fig = utils.compare_variance_range(mpi_poor_df['deprivation_count'].values, bottom_indices, colors)
bottom_fig.savefig(plot_filepath + 'Factor1_Bottom.pdf', bbox_inches="tight")
print("Variance and Range Comparison:", var_compare)

top_living_standards, top_indices = utils.extract_top_percent_with_indices(mpi_poor_df['deprivation_count'].values, 95)
var_compare, top_fig = utils.compare_variance_range(mpi_poor_df['Factor_1'].values, top_indices, colors)
top_fig.savefig(plot_filepath + 'Factor1_Top.pdf', bbox_inches="tight")
print("Variance and Range Comparison:", var_compare)




# Get density plots of bottom and top percentile
colors      = ['#048ba8', '#f18f01']

bottom_living_standards, bottom_indices = utils.extract_bottom_percent_with_indices(mpi_poor_df['Factor_1'].values, 5)
var_compare, bottom_fig = utils.compare_variance_range(mpi_poor_df['Factor_1'].values, bottom_indices, colors)
bottom_fig.savefig(plot_filepath + 'Factor1_Bottom.pdf', bbox_inches="tight")
print("Variance and Range Comparison:", var_compare)

top_living_standards, top_indices = utils.extract_top_percent_with_indices(mpi_poor_df['Factor_1'].values, 95)
var_compare, top_fig = utils.compare_variance_range(mpi_poor_df['Factor_1'].values, top_indices, colors)
top_fig.savefig(plot_filepath + 'Factor1_Top.pdf', bbox_inches="tight")
print("Variance and Range Comparison:", var_compare)


# ************************************************************************


living_standards_mpi_indicators = ["d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]
living_standards_mpi_weights = [1/3*1/len(living_standards_mpi_indicators)]*len(living_standards_mpi_indicators)
living_standard_MPI_deprivation_count = (mpi_poor_df[living_standards_mpi_indicators] * living_standards_mpi_weights).sum(axis=1)
mpi_poor_df['LS_MPI_deprivation_count'] = living_standard_MPI_deprivation_count 


# Get density plots of bottom and top percentile
# Note that LS_MPI_deprivation_count indicates counts of deprivation in LS so to obtain poorest 5%,
# we will have to get people who score the highest (top 5%) in this count.
colors      = ['#048ba8', '#f18f01']
richest_indices_mpi, poorest_indices_mpi = get_top_bottom_percent(mpi_poor_df['LS_MPI_deprivation_count'].values, percentage=5)
var_compare, poorest_fig = utils.compare_variance_range(mpi_poor_df['LS_MPI_deprivation_count'].values, poorest_indices, colors)
var_compare, richest_fig = utils.compare_variance_range(mpi_poor_df['LS_MPI_deprivation_count'].values, richest_indices, colors)

poorest_fig.savefig(plot_filepath + 'LS_MPI_poorest.pdf', bbox_inches="tight")
richest_fig.savefig(plot_filepath + 'LS_MPI_richest.pdf', bbox_inches="tight")


colors      = ['#048ba8', '#f18f01']
poorest_indices_FA, richest_indices_FA = get_top_bottom_percent(mpi_poor_df['Factor_1'].values, percentage=5)
var_compare, poorest_fig = utils.compare_variance_range(mpi_poor_df['Factor_1'].values, poorest_indices, colors)
var_compare, richest_fig = utils.compare_variance_range(mpi_poor_df['Factor_1'].values, richest_indices, colors)



richest_indices_mpi = richest_indices_mpi[0:len(richest_indices_FA)]
poorest_indices_mpi = poorest_indices_mpi[0:len(poorest_indices_FA)]



utils.compare_variance_range(mpi_poor_df['LS_MPI_deprivation_count'].values, bottom_indices, colors)
utils.compare_variance_range(mpi_poor_df['LS_MPI_deprivation_count'].values, top_indices, colors)








# Describe the bottom and top percentile in terms of items in the factor

values = mpi_poor_df.loc[richest_indices]['appliances'].value_counts(normalize=True).sort_index().values
base_color = "#faedcd"
colors = utils.generate_sequential_colors(base_color, len(values))
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_Applicance_richest.pdf', bbox_inches="tight")


values = mpi_poor_df.loc[poorest_indices]['appliances'].value_counts(normalize=True).sort_index().values
fig = draw_pie_chart(values, colors[0:len(values)], title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_Applicance_poorest.pdf', bbox_inches="tight")



values = mpi_poor_df.loc[poorest_indices_mpi]['cooking_fuel'].value_counts(normalize=True).sort_index().values
colors = ["#868B8E", "#EEEDE7"]
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_CK_poorest.pdf', bbox_inches="tight")

values = mpi_poor_df.loc[richest_indices_mpi]['cooking_fuel'].value_counts(normalize=True).sort_index().values
colors = ["#868B8E", "#EEEDE7"]
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_CK_richest.pdf', bbox_inches="tight")


colors = ["#868B8E", "#EEEDE7"]
values = mpi_poor_df.loc[poorest_indices_mpi]['owns_agri_land'].value_counts(normalize=True).sort_index().values
fig = draw_pie_chart(values, colors, title="MPI Poorest 5%", fontsize=15)
values = mpi_poor_df.loc[richest_indices_mpi]['owns_agri_land'].value_counts(normalize=True).sort_index().values
fig = draw_pie_chart(values, colors, title="MPI Richest 5%", fontsize=15)




values = mpi_poor_df.loc[poorest_indices_FA]['owns_agri_land'].value_counts(normalize=True).sort_index().values
fig = draw_pie_chart(values, colors, title="FA Poorest 5%", fontsize=15)
values = mpi_poor_df.loc[richest_indices_FA]['owns_agri_land'].value_counts(normalize=True).sort_index().values
fig = draw_pie_chart(values, colors, title="FA Richest 5%", fontsize=15)

plt.show()



values = mpi_poor_df.loc[poorest_indices]['area_x'].value_counts(normalize=True).sort_index().values
colors = ["#81b29a", "#f2cc8f"]
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_Area_poorest.pdf', bbox_inches="tight")

values = mpi_poor_df.loc[richest_indices]['area_x'].value_counts(normalize=True).sort_index().values
colors = ["#81b29a", "#f2cc8f"]
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_Area_richest.pdf', bbox_inches="tight")



values = mpi_poor_df.loc[poorest_indices]['has_toilet'].value_counts(normalize=True).sort_index().values
colors = ["#385E72", "#B7CFDC"]
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_Toilet_poorest.pdf', bbox_inches="tight")

values = mpi_poor_df.loc[richest_indices]['has_toilet'].value_counts(normalize=True).sort_index().values
colors = ["#385E72", "#B7CFDC"]
fig = draw_pie_chart(values, colors, title="", fontsize=15)
fig.savefig(plot_filepath + 'LS_MPI_Toilet_richest.pdf', bbox_inches="tight")


living_standards_mpi_indicators = ["d_elct", "d_wtr", "d_sani", "d_hsg", "d_ckfl", "d_asst"]
living_standards_mpi_weights = [1/3*1/len(living_standards_mpi_indicators)]*len(living_standards_mpi_indicators)
living_standard_MPI_deprivation_count = (mpi_poor_df[living_standards_mpi_indicators] * living_standards_mpi_weights).sum(axis=1)
mpi_poor_df['LS_MPI_deprivation_count'] = living_standard_MPI_deprivation_count 

richest_indices_mpi, poorest_indices_mpi = utils.get_top_bottom_percent(mpi_poor_df['LS_MPI_deprivation_count'].values, percentage=5)
poorest_indices_FA, richest_indices_FA = utils.get_top_bottom_percent(mpi_poor_df['Factor_1'].values, percentage=5)

items = ['cooking_fuel', 'has_toilet', 'house_type', 'internet']
poorest_indices = poorest_indices_mpi
richest_indices = richest_indices_mpi
title = "MPI"
colors = ["#385E72", "#B7CFDC", "#f2cc8f"]
decsribe_richest_poorest_people(items, mpi_poor_df, poorest_indices, richest_indices, colors=colors, title=title)

poorest_indices = poorest_indices_FA
richest_indices = richest_indices_FA
title = "FA"
colors = ["#385E72", "#B7CFDC", "#f2cc8f"]
decsribe_richest_poorest_people(items, mpi_poor_df, poorest_indices, richest_indices, colors=colors, title=title)


mpi_poor_df.loc[richest_indices_mpi]['house_type'].value_counts(normalize=True).sort_index().values
mpi_poor_df.loc[poorest_indices_mpi]['house_type'].value_counts(normalize=True).sort_index().values

mpi_poor_df.loc[poorest_indices_FA]['house_type'].value_counts(normalize=True).sort_index().values

poorest_indices_FA, richest_indices_FA = utils.get_top_bottom_percent(mpi_poor_df['Factor_3'].values, percentage=5)
mpi_poor_df.loc[richest_indices_FA]['house_type'].value_counts(normalize=True).sort_index()
mpi_poor_df.loc[poorest_indices_FA]['house_type'].value_counts(normalize=True).sort_index()

mpi_poor_df[['d_hsg', "house_type"]].corr()



plt.show()
def decsribe_richest_poorest_people(items, data_df, poorest_indices, richest_indices, colors=["#385E72", "#B7CFDC"], title=''):
    num_items = len(items)
    fig, axes = plt.subplots(num_items, 2, figsize=(num_items*3,10), constrained_layout=True)
    # remove axis
    flatten_axes = axes.flatten()

    # Set font properties
    fontfamily="Times New Roman"
    fontsize=12

    for ax in flatten_axes:
        ax.axis("off")

    for i in range(len(items)):
        
        item = items[i]
        
        values = mpi_poor_df.loc[poorest_indices][item].value_counts(normalize=True).sort_index().values
        ax = axes[i, 0]
        # ax.set_xticks(item)
        wedges, texts, autotexts = ax.pie(
            values,
            colors=colors,
            autopct='%1.1f%%',
            textprops=dict(color="black", fontfamily=fontfamily, fontsize=fontsize)
        )

        # Set aspect ratio to ensure the circle stays the same size
        ax.set_aspect('equal')
        # Set the title for the column
        if i == 0:
            # Set the title
            ax.set_title("Poorest", fontfamily=fontfamily, fontsize=fontsize+2)

       
        # Adjust layout
        plt.tight_layout()


        values = mpi_poor_df.loc[richest_indices][item].value_counts(normalize=True).sort_index().values
        ax = axes[i, 1]
        
        wedges, texts, autotexts = ax.pie(
            values,
            colors=colors,
            autopct='%1.1f%%',
            textprops=dict(color="black", fontfamily=fontfamily, fontsize=fontsize)
        )

        # Set aspect ratio to ensure the circle stays the same size
        ax.set_aspect('equal')
        # Set the title for the column
        if i == 0:
            # Set the title
            ax.set_title("Richest", fontfamily=fontfamily, fontsize=fontsize+2)

       
        # Adjust layout
        plt.tight_layout()

    plt.suptitle(title)











