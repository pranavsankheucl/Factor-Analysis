import geopandas as gpd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import ListedColormap
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import split
import matplotlib.cm as cm
import matplotlib.colors as mcolors
import pandas as pd
import utils
from matplotlib.colors import to_hex
# Set global path for 
map_data_dir = "../../DATA/IndiaMaps/"


var_desciptors =["Age",
                "Sex",
                "HH Size",
                "HH Size",
                "Caste",
                "Area",
                "No. Of Children",
                "Sex of HH Head",
                "Age of HH Head",
                "HH Structure",
                "Residential Status",
                "Has Electricity",
                "Toilet Location",
                "Has Toilet",
                "Toilet Sharing",
                "Type of Drainage Facility",
                "Has Improved Water Source",
                "Location of Water Source",
                "Availability of Water",
                "Has Improved Floor",
                "Has Improved Wall",
                "Has Improved Roof",
                "House Type",
                "Has Improved Cooking Fire",
                "Kitchen Location",
                "Type of Stove",
                "Has Bank Account",
                "Has Mosquito Net",
                "Has Treated Water",
                "Has Medical Insurance",
                "Frequency of Smoking",
                "Consumes Alcohol",
                "No. Of Entertainment Appliances",
                "No. Of Home Appliances",
                "Has Improved Vehicles",
                "Has Non-improved Vehicles",
                "Has Telephone/Mobile",
                "Owns Agricultural Land",
                "Area of Land Owned",
                "No. Of Livestock Owned",
                "No. Of Furniture Items",
                "Has Internet",
                "HH Owns House",
                "Sex of Land Ownership",
                "HH has Tuberculosis",
                "HH has Disability",
                "Years of Education",
                "Level of Education",
                "Highest Year of Education",
                "Has High BP",
                "Takes BP Medicines",
                "Has High Glucose",
                "Takes Glucose Medicines",
                "Weight",
                "Height",
                "HH had underweight Child",
                "HH had stunted Child",
                "HH had wasting Child",
                "No. Of Dead Children"]



def plot_mosq_net_dist():
    path_in  = "../DATA/India-DHS-2019-21/processed_data/"   # folder path
    filename = "PROCESSED_FAV_1_2.csv"

    print("Reading Files")
    df = pd.read_csv(path_in + filename)
    print("Done")


    NFHS5_state_list = [
        "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", 
        "Chandigarh", "Chhattisgarh", "Dadra & Nagar Haveli and Daman & Diu", "Goa", "Gujarat", 
        "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka", "Kerala", 
        "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", 
        "Mizoram", "Nagaland", "Delhi", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", 
        "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
    ]

    NFHS5_state_list_AB = [
        "ANI", "AP", "ARP", "ASM", "BH",  
        "CHD", "CHG", "DNH", "GOA", "GJ",  
        "HR", "HP", "JK", "JH", "KA",  
        "KL", "LDK", "LKW", "MP", "MH",  
        "MNP", "MEG", "MZ", "NL", "DL",  
        "OD", "PUD", "PB", "RJ", "SK",  
        "TN", "TG", "TR", "UP", "UK", "WB"
    ]


    #************************************************************
    # Plot Has Mosquito Net HHs
    #************************************************************

    mosq_net_population = df.groupby(["region", "mosq_net"])["hh_id"].nunique().unstack()

    regions = mosq_net_population.index
    has_mosq_net = mosq_net_population[0].values
    no_mosq_net  = mosq_net_population[1].values
    filename = "has_mosq_net_dist_India.png"

    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"] = NFHS5_state_list
    nfhs5_df["stateShort"] = NFHS5_state_list_AB
    nfhs5_df["values"]     = has_mosq_net

    # base_color = "#825f45"
    # num_colors = len(nfhs5_df)
    # cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors

    cmap = sns.color_palette("gray", as_cmap=True)

    plot_dataOn_india_states(nfhs5_df, cmap, filename)


    #************************************************************
    # Plot Has Mosquito Net HHs Ratio
    #************************************************************

    filename = "mosq_net_Percentage_dist_India.png"

    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"]    = NFHS5_state_list
    nfhs5_df["values"]        = has_mosq_net/(has_mosq_net + no_mosq_net)
    nfhs5_df["stateShort"]    = NFHS5_state_list_AB
    nfhs5_df["HH_population"] = has_mosq_net + no_mosq_net

    # base_color = "#825f45"
    # num_colors = len(nfhs5_df)
    # cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors

    cmap = sns.color_palette("gray", as_cmap=True)

    plot_dataOn_india_states(nfhs5_df, cmap, filename)



    # Create a figure and axis
    plt.figure(figsize=(10, 6))

    r, p = stats.pearsonr(nfhs5_df["values"], nfhs5_df['HH_population'])
    print(f"Correlation between Mosquito Net Percentage and No. of Households: {r, p}")

    # Plot regression line with shaded confidence interval
    ax = sns.lmplot(
        data=nfhs5_df,
        x="HH_population",
        y="values",
        height=6, aspect=1.5,
        scatter_kws={'s': 50},  # Size of points
        line_kws={'color': 'black'}  # Regression line color
    )

    # Overlay swarmplot for individual points
    # sns.swarmplot(data=nfhs5_df, x="HH_population", y="values", color="blue", size=6)

    # Add text labels for each point
    for i, row in nfhs5_df.iterrows():
        plt.text(
            x=i, y=row["values"], s=row["stateShort"],
            ha='center', va='bottom', fontsize=10, color="black", fontweight="bold"
        )

    # Rotate x-axis labels for better readability
    plt.xticks(rotation=90)
    plt.xlabel("State")
    plt.ylabel("Mosquito Net Usage")
    plt.title("Regression of Mosquito Net Usage by State")
    plt.savefig("../../../Factor_Analysis/Presentations/figures/mosq_net_ratio_HH_population.png", format="png", dpi=400, transparent=True)

    # Correlate % Number of HHs with Mosquito Net with Statewise GDP
    state_gdp_filepath = "../DATA/Shared/StateGDP.xlsx"
    state_gdp_df       = pd.read_excel(state_gdp_filepath, sheet_name='CurrentPrices', engine='openpyxl')
    state_gdp_df = utils.fuzzy_merge(state_gdp_df, nfhs5_df, "State_Name", "State_Name", threshold=80)    

    r, p = stats.pearsonr(state_gdp_df["values"], state_gdp_df['2020-21'])
    print(f"Correlation between Mosquito Net Percentage and No. of Households: {r, p}")

    # Plot Regression
    num_plots = 1
    fig, axes = plt.subplots(nrows=num_plots, ncols=1, figsize=(5, 3), constrained_layout=True)
    # Ensure axes is iterable even if there's only one subplot
    if num_plots == 1:
        axes = [axes]    
    plot_df           = pd.DataFrame()
    plot_df["x"]      = state_gdp_df["values"]
    plot_df["y"]      = state_gdp_df['2020-21']/100000.0
    plot_df["labels"] = state_gdp_df["stateShort"]
    regression_line_color = 'black'
    swarm_point_color     = 'blue'
    for ax in axes:
        ax = ax = plot_regression_line_with_labels(ax, plot_df, regression_line_color=regression_line_color, swarm_point_color=swarm_point_color, regression_linewidth=5, swarm_point_size=70, swarm_point_linewidth=1.5, alpha=0.8)
    plt.savefig("../../../Factor_Analysis/Presentations/figures/mosq_net_pecentage_StateGDP.pdf", format="pdf")


def plot_urban_rural_dist():
    path_in = "../DATA/India-DHS-2019-21/processed_data/FAV_1_3_2/"   # folder path
    rural_filename  = "0_data.csv"
    urban_filename  = "1_data.csv"

    print("Reading Files")
    rural_df = pd.read_csv(path_in + rural_filename)
    urban_df = pd.read_csv(path_in + urban_filename)
    print("Done")

    NFHS5_state_list = [
        "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", 
        "Chandigarh", "Chhattisgarh", "Dadra & Nagar Haveli and Daman & Diu", "Goa", "Gujarat", 
        "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka", "Kerala", 
        "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", 
        "Mizoram", "Nagaland", "Delhi", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", 
        "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
    ]

    #************************************************************
    # Plot Population
    #************************************************************

    #************************************************************
    # Plot Rural Population
    rural_population = rural_df['region'].value_counts().sort_index()
    regions = rural_population.index
    rural_population = rural_population.values
    filename = "rural_Pop_dist_India.png"

    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"] = NFHS5_state_list
    nfhs5_df["values"]      = rural_population


    base_color = "#825f45"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)

    #************************************************************
    # Plot Urban Population

    urban_population = urban_df['region'].value_counts().sort_index()
    regions = urban_population.index
    urban_population = urban_population.values
    filename = "urban_Pop_dist_India.png"


    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"] = NFHS5_state_list
    nfhs5_df["values"]      = urban_population


    base_color = "#797d62"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)


    #************************************************************
    # Plot Rural/Urban Population Percentage

    filename = "urban_rural_Pop_ratio_India.png"
    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"]  = NFHS5_state_list
    nfhs5_df["values"]      = rural_population/urban_population

    base_color = "#bc6c25"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)


    #************************************************************
    # Plot Household
    #************************************************************


    #************************************************************
    # Plot Rural HH Population
    rural_HH_population = rural_df.groupby("region")["hh_id"].nunique()
    regions = rural_HH_population.index
    rural_HH_population = rural_HH_population.values
    filename = "rural_HH_dist_India.png"


    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"] = NFHS5_state_list
    nfhs5_df["values"]      = rural_HH_population


    base_color = "#825f45"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)

    #************************************************************
    # Plot Urban HH Population

    urban_HH_population = urban_df.groupby("region")["hh_id"].nunique()
    regions = urban_HH_population.index
    urban_HH_population = urban_HH_population.values
    filename = "urban_HH_dist_India.png"

    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"] = NFHS5_state_list
    nfhs5_df["values"]      = urban_HH_population


    base_color = "#797d62"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)


    #************************************************************
    # Plot Rural/Urban HH Population Ratio

    filename = "urban_rural_HH_ratio_India.png"
    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"]  = NFHS5_state_list
    nfhs5_df["values"]      = rural_HH_population/urban_HH_population

    base_color = "#bc6c25"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)

    #************************************************************
    # Plot Rural/Urban HH Population Percentage

    filename = "urban_rural_HH_percentage_India.png"
    nfhs5_df = pd.DataFrame()
    nfhs5_df["State_Name"]  = NFHS5_state_list
    nfhs5_df["values"]      = rural_HH_population/(rural_HH_population + urban_HH_population)

    base_color = "#bc6c25"
    num_colors = len(nfhs5_df)
    cmap = sns.light_palette(base_color, as_cmap=True)  # List of colors


    plot_dataOn_india_states(nfhs5_df, cmap, filename)




def dhs_data():
    import prep_data
    # Global paths
    path_in = "../DATA/India-DHS-2019-21/processed_data/"   # folder path

    print(f"Reading Files")
    filename        = "FILTERED_HOUSEHOLD_RECODE_PROCESSED_DATA.csv"
    df              = prep_data.read_processed_csv_file(filename)
    print(f"Done\n\n")


    # Count Number of Households across area and plot
    num_hh_area = df.groupby('area')['hh_id'].nunique()
    percentages = [100*num_hh_area[0]/num_hh_area.sum(), 100*num_hh_area[1]/num_hh_area.sum()]
    print(f"Percentages: {percentages[0]}, {percentages[1]}")
    categories  = ["Rural", "Urban"]
    colors      = ["#DAD2BC", "#616B4C"]
    filename    = "hh_area.png"
    plot_pie_chart(percentages, categories, colors, filename)


    sex_dist = df['sex'].value_counts().values
    percentages = [100*sex_dist[0]/sex_dist.sum(), 100*sex_dist[1]/sex_dist.sum()]
    print(f"Percentages: {percentages[0]}, {percentages[1]}")
    categories  = ["Women", "Men"]
    colors      = ["#BD897E", "#05668D"]
    filename    = "sex_dist.png"
    plot_pie_chart(percentages, categories, colors, filename)




    # Define age brackets
    age_brackets = {
        "0-9": (0, 9),
        "10-17": (10, 17),
        "18-35": (18, 35),
        "36-60": (36, 60),
        "60+": (60, float("inf"))
    }

    # Count individuals in each bracket
    age_counts = {
        bracket: df[(df['age'] >= min_age) & (df['age'] <= max_age)].shape[0]
        for bracket, (min_age, max_age) in age_brackets.items()
    }

    # Convert to a DataFrame for readability
    age_counts_df = pd.DataFrame(list(age_counts.items()), columns=["Age Bracket", "Count"])
    num_individuals = age_counts_df.values[:,1]

    percentages = np.divide(num_individuals, np.sum(num_individuals))*100
    print(f"Percentages: {percentages}")
    categories  = age_counts_df.values[:,0]
    colors      = ["#B6BABB", "#84ACC4", "#848CC4", "#C4BC84", "#D8A7B1"]
    filename    = "age_brackets_hhq.png"
    plot_pie_chart(percentages, categories, colors, filename)


    region_HH_population = df['region'].value_counts()
    region_HH_population_values = x.values
    regions = region_HH_population.index
    filename = "population_states.png"

    matches_df = match_dhsdata_shapfile()

    indices = matches_df.Index.values
    indices = indices + 1
    HH_population = []
    for index in indices:
        HH_population.append(region_HH_population[index])
    matches_df["population"] = HH_population

    plot_dataOn_india_states(HH_population, filename)



    women_df = df[df["sex"] == 2]
    women_df = women_df[women_df['age'] >= 15]
    women_df = women_df[women_df['age'] <= 49]
    women_df.groupby('area')['hh_id'].nunique()



    df.groupby("region")["sex"].value_counts().unstack(fill_value=0)


    # Distribution of Men and Women across rural and urban areas
    df.groupby("area")["sex"].value_counts().unstack(fill_value=0)


    # women_filtered_df = df[(df["age"] > 14) & (df["age"] < 50)]
    # men_filtered_df   = df[(df["age"] > 14) & (df["age"] < 55)]


    # Count Number of Households across states
    num_hh_states = df.groupby('region')['hh_id'].nunique()


    


    # Count Number of Households across states
    num_hh_states = df.groupby('region')['sex'].count()



def plot_pie_chart(percentages, categories, colors, filename):
    
    # Create the pie chart
    plt.figure(figsize=(8, 8))  # Set figure size
    wedges, texts = plt.pie(
        percentages, 
        # labels=categories, 
        colors=colors,
        startangle=90,  # Start at the top
        # wedgeprops={'edgecolor': 'black', 'linewidth': 1},  # Add edge styling
        textprops={'fontsize': 12}  # Set text properties
    )

    # # Style the text inside the pie
    # for autotext in autotexts:
    #     autotext.set_color("black")
    #     autotext.set_fontweight("bold")
    #     autotext.set_fontfamily("Times New Roman")


    # Add a title
    plt.title("Distribution of Categories", fontsize=16, weight='bold')
    plt.axis("off")
    filepath = "../../../Factor_Analysis/Presentations/figures/" + filename
    plt.savefig(filepath, format="png", dpi=400, transparent=True)




def plot_india_states(input_cmap, filename):

    # Directory for all Shapefiles of India
    map_data_dir = "../DATA/IndiaMaps/"
    filepath = map_data_dir + "India-State-and-Country-Shapefile/India_State_Boundary.shp"
    states_gdf = gpd.read_file(filepath)

    states_gdf.plot(
        ax=ax,
        color=states_gdf["color_id"].map(lambda x: cmap(x)),
        edgecolor="black",
        linewidth=0.6,
    )
    
    ax.axis("off")
    plt.tight_layout()
    filepath = "../../../Factor_Analysis/Presentations/figures/" + filename
    plt.savefig(filepath, format="png", dpi=600, transparent=True)



# ************************************************************************
# 1. Read State Maps Files
# ************************************************************************


def plot_dataOn_india_states(input_df, input_cmap, filename):

    # Directory for all Shapefiles of India
    map_data_dir = "../DATA/IndiaMaps/"
    filepath = map_data_dir + "India-State-and-Country-Shapefile/India_State_Boundary.shp"
    states_gdf = gpd.read_file(filepath)



    num_dists = len(district_gdf)
    # cmap = ListedColormap(sns.color_palette("flare", num_dists))
    cmap = ListedColormap(sns.color_palette("mako", num_dists))


    # Plot the state boundaries with colors based on population
    fig, ax = plt.subplots(figsize=(12, 12))
    states_gdf.plot(
        ax=ax,
        color=states_gdf_nfhs_merged["values"].map(lambda x: cmap.to_rgba(x)),
        edgecolor="black",
        linewidth=0.6,
    )


    # Add a colorbar for population
    cbar = fig.colorbar(cmap, ax=ax, orientation="vertical", shrink=0.5)
    cbar.set_label("values", fontsize=12)


    ax.axis("off")
    plt.tight_layout()
    filepath = "../../../Factor_Analysis/Presentations/figures/" + filename
    plt.savefig(filepath, format="png", dpi=600, transparent=True)




# ************************************************************************
# 2. Plot Districts
# ************************************************************************

def plot_india_districts():


    fig, ax = plt.subplots(figsize=(12, 12))
    filepath = map_data_dir + "india_shp_2020-master/district/in_district.shp"
    district_gdf = gpd.read_file(filepath)

    num_dists = len(district_gdf)
    # cmap = ListedColormap(sns.color_palette("flare", num_dists))
    cmap = ListedColormap(sns.color_palette("mako", num_dists))


    # Add an identifier for colors
    district_gdf["color_id"] = range(num_dists)

    district_gdf.plot(
        ax=ax,
        color=district_gdf["color_id"].map(lambda x: cmap(x)),
        edgecolor="black",
        linewidth=0.6,
    )


    # Add title and styling
    # ax.set_title("Map of India with District Boundaries", fontsize=16, weight="bold")
    
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("../../../Factor_Analysis/Presentations/figures/india_map_with_districts.jpg", format="jpeg", dpi=1000)
    

def plot_one_district():  
    fig, ax = plt.subplots(figsize=(8, 8))
    filepath = map_data_dir + "india_shp_2020-master/district/in_district.shp"
    district_gdf = gpd.read_file(filepath)

    num_dists = len(district_gdf)
    # cmap = ListedColormap(sns.color_palette("flare", num_dists))
    # cmap = sns.color_palette("#", as_cmap=True)

    # cmap = get_cmap_colours(start_colour, end_colour)
    cmap = ListedColormap(sns.light_palette("#d4a373", num_dists))

    
    districts_filt = district_gdf[(district_gdf["dtname"].isin(["Latur"]))]
    # Add an identifier for colors
    districts_filt["color_id"] = range(len(districts_filt))

        
    area_colour = "#616b4c"

    districts_filt.plot(
        ax=ax,
        color=area_colour,
        edgecolor="black",
        linewidth=1,
    )


    # Add title and styling
    # ax.set_title("Map of India with District Boundaries", fontsize=16, weight="bold")
    
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("../../../Factor_Analysis/Presentations/figures/area10.png", format="png", dpi=400, transparent=True)

    # for illustration purposes only
def plot_random_corr_matrix():
    # Create a 1x10 matrix
    # data = np.random.rand(1, 10)

    # # Custom annotations
    # annotations = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']

    # # Create a DataFrame for easier labeling
    # df = pd.DataFrame(data, columns=annotations)

    # # Plot the heatmap
    # fig, ax = plt.subplots(figsize=(10, 2))
    # heatmap = sns.heatmap(df, annot=np.array(annotations).reshape(1, -1), fmt='', cmap='pastel', cbar=False, linewidths=0.5, ax=ax)

    # # Customize annotation font
    # for text in heatmap.texts:
    #     text.set_fontsize(12)  # Set font size
    #     text.set_fontfamily("Times New Roman")  # Set font family


    # Create a 5x10 matrix
    data = np.random.rand(10, 5)

    # Define the same set of annotations and colors
    base_annotations = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']

    # Generate a list of colors using the "Pastel2" palette
    num_colors = 10  # Specify the number of colors you want
    colors = sns.color_palette("gray", num_colors)


    # Convert colors to hex format for compatibility with custom plotting
    base_colors = [to_hex(color) for color in colors]

    # Generate a 5x10 annotation array and corresponding color matrix with shuffled values for each column
    annotations = []
    color_matrix = []
    for col in range(data.shape[1]):
        shuffled_annotations = np.random.permutation(base_annotations)
        annotations.append(shuffled_annotations)
        color_order = [base_colors[base_annotations.index(a)] for a in shuffled_annotations]
        color_matrix.append(color_order)

    # Transpose the arrays to align with the data shape (row-wise)
    annotations = np.array(annotations).T
    color_matrix = np.array(color_matrix).T

    # Flatten annotations for heatmap plotting
    annotations_flattened = annotations.flatten()

    # Create a custom colormap from the color matrix
    flattened_colors = color_matrix.flatten()
    custom_cmap = ListedColormap(flattened_colors)

    # Plot the heatmap
    fig, ax = plt.subplots(figsize=(5, 10))
    heatmap = sns.heatmap(
        data,
        annot=annotations,
        fmt='', 
        cmap=custom_cmap,  # Custom color mapping
        cbar=False,
        linewidths=0.5,
        ax=ax
    )

    # Customize annotation font
    for text in heatmap.texts:
        text.set_fontsize(25)
        text.set_fontfamily("Times New Roman")
        # text.set_rotation(90)


    # Customize x and y labels
    ax.set_xticks([])
    ax.set_yticks([])  # Remove y-ticks since it's just 1 row

    fig.savefig('heatmap.png', transparent=True, bbox_inches="tight")





def plot_correlation_matrix():
    # Folder where all the correlation matrices are stored
    corr_matrix_path = "OUTPUT/correlation_matrices/"
    # corr_matrix_path = corr_matrix_path + "state_FAV_1_2_2/"
    corr_filename         = "correlation_matrix_FAV_1_3.csv"
    corr_filepath = corr_matrix_path + corr_filename
    corr_df       = pd.read_csv(corr_filepath)
    variables    = corr_df.columns.values
    corr_matrix   = corr_df.values

    # Set up the matplotlib figure
    plt.figure(figsize=(20, 15))

    # Create a heatmap using the coolwarm color palette
    sns.heatmap(
        corr_matrix,
        annot=False,  # Display correlation values
        cmap="coolwarm",  # Color palette
        vmin=-1, vmax=1,  # Value range for colors
        linewidths=0.5,  # Add gridlines
        xticklabels=variables,  # Add variable names to x-axis
        yticklabels=variables,  # Add variable names to y-axis
        cbar_kws={"shrink": 0.8}  # Shrink the colorbar
    )

    # Add title and adjust axes
    plt.title("Correlation Matrix", fontsize=16)
    plt.xticks(fontsize=12, rotation=90)
    plt.yticks(fontsize=12, rotation=0)

    # Show plot
    plt.tight_layout()
    plt.show()        




def plot_bpl_correlation():
    corr_matrix_path = "OUTPUT/correlation_matrices/"
    # corr_matrix_path = corr_matrix_path + "state_FAV_1_2_2/"
    corr_filename         = "correlation_matrix_FAV_1_2.csv"
    corr_filepath = corr_matrix_path + corr_filename
    corr_df       = pd.read_csv(corr_filepath)
    variables    = corr_df.columns.to_list()
    corr_matrix   = corr_df.values


    bpl_index = variables.index('has_bpl')

    corr_matrix = np.reshape(corr_matrix[:, 27], (1,60))
    corr_matrix = np.delete(corr_matrix, 27, axis=1)
    variables.pop(27)
    # Set up the matplotlib figure
    plt.figure(figsize=(20, 5))

    # Create a heatmap using the coolwarm color palette
    sns.heatmap(
        corr_matrix,
        annot=False,  # Display correlation values
        cmap="coolwarm",  # Color palette
        vmin=-1, vmax=1,  # Value range for colors
        linewidths=0.5,  # Add gridlines
        xticklabels=variables,  # Add variable names to y-axis
        cbar_kws={"shrink": 0.8}  # Shrink the colorbar
    )

    # Add title and adjust axes

    plt.title("Correlation with HAS_BPL Variable", fontsize=16)
    plt.xticks(fontsize=12, rotation=90)
    plt.yticks(fontsize=12, rotation=0)
    
    plt.tight_layout()
    plot_filepath = sorted_loadings_path + "itemsPlot_" + filepath.split("/")[-1].split(".")[0] + ".pdf"
    plt.savefig("../../../Factor_Analysis/Presentations/figures/BPL_Correlation.pdf", format='pdf')
    

def plot_bootstrapping_results():
    Version_Name = "GPUFAV_1_4-500ITERS"
    bootstrapping_path = "OUTPUT/Bootstrapping/"
    bootstrapping_path = bootstrapping_path + Version_Name + "/"

    path_in = "../../DATA/India-DHS-2019-21/processed_data"   # folder path
    path_in = path_in + "/"
    
    info_sheetName      = "Version1.4"
    info_df = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')

    utils.bootstrapping_results(bootstrapping_path, info_df)



def plot_factor_loadings():
    Version_Name = "FAV_3_0/"
    num_factors = 3

    factor_path = "OUTPUT/factor_loadings/"
    factor_path = factor_path + Version_Name

    info_sheetName    = "Version3Test"
    factor_filename   = "factor_loadings_FAV_3.csv"


    loadings_df = pd.read_csv(factor_path + factor_filename)
    info_df     = pd.read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet_name=info_sheetName, engine='openpyxl')
    
    fig, help_fig = plot_factor_items(3, loadings_df, info_df)

    fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/FactorLoadings_{Version_Name.split('/')[0]}.pdf", format='pdf')
    help_fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/FactorLoadingsHelp_{Version_Name.split('/')[0]}.pdf", format='pdf')


def screeplot(fa):
    Version_Name = "FAV_3_0/"
    num_factors = 3
    eigenvalues, _ = fa.get_eigenvalues()
    fig = plot_scree_plot(eigenvalues, num_factors)
    fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/screeplot_{Version_Name.split('/')[0]}.pdf", format='pdf')


def plot_india_and_district(name):


    # Define file paths
    state_filepath = map_data_dir + "India-State-and-Country-Shapefile/India_State_Boundary.shp"
    district_filepath = map_data_dir + "india_shp_2020-master/district/in_district.shp"
    india_path = map_data_dir + "India-State-and-Country-Shapefile/India_Country_Boundary.shp"

    # Read shapefiles
    states_gdf   = gpd.read_file(state_filepath)
    district_gdf = gpd.read_file(district_filepath)
    india_gdf    = gpd.read_file(india_path)

    centroid_delhi = states_gdf.iloc[3].geometry.centroid  # Get the centroid of the first matching district
    centroid_dhar = states_gdf.iloc[9].geometry.centroid  # Get the centroid of the first matching district    
    centroid_bihar = states_gdf.iloc[34].geometry.centroid  # Get the centroid of the first matching district
    centroid_karnataka = states_gdf.iloc[6].geometry.centroid  # Get the centroid of the first matching district


    # Create figure and axis for plotting
    fig, ax = plt.subplots(figsize=(6, 6))
    states_gdf.plot(ax=ax, color='white', edgecolor="black", linewidth=1.5)

    # Add a marker at the centroid (location pin)
    ax.plot(centroid_delhi.x, centroid_delhi.y, marker='*', color="#DB1F48", markersize=20, label='Delhi')

    # # Add title and remove axis
    ax.axis("off")

    # Tight layout for better spacing
    plt.tight_layout()
    # fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_Delhi.pdf", format='pdf')
    fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_Delhi.jpeg", format='JPEG', dpi=900)


    fig, ax = plt.subplots(figsize=(6, 6))
    states_gdf.plot(ax=ax, color='white', edgecolor="black", linewidth=1.5)

    # Add a marker at the centroid (location pin)
    ax.plot(centroid_dhar.x, centroid_dhar.y, marker='*', color='#DB1F48', markersize=20, label='Dhar')

    # # Add title and remove axis
    ax.axis("off")

    # Tight layout for better spacing
    plt.tight_layout()
    # fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_Dhar.pdf", format='pdf')
    fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_Dhar.jpeg", format='JPEG', dpi=900)


    fig, ax = plt.subplots(figsize=(6, 6))
    states_gdf.plot(ax=ax, color='white', edgecolor="black", linewidth=1.5)

    # Add a marker at the centroid (location pin)
    ax.plot(centroid_bihar.x, centroid_bihar.y, marker='*', color='#DB1F48', markersize=20, label='bihar')

    # # Add title and remove axis
    ax.axis("off")

    # Tight layout for better spacing
    plt.tight_layout()
    # fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_bihar.pdf", format='pdf')
    fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_bihar.jpeg", format='JPEG', dpi=900)


    fig, ax = plt.subplots(figsize=(6, 6))
    states_gdf.plot(ax=ax, color='white', edgecolor="black", linewidth=1.5)

    # Add a marker at the centroid (location pin)
    ax.plot(centroid_karnataka.x, centroid_karnataka.y, marker='*', color='#DB1F48', markersize=20, label='karnataka')

    # # Add title and remove axis
    ax.axis("off")

    # Tight layout for better spacing
    plt.tight_layout()
    # fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_karnataka.pdf", format='pdf')
    fig.savefig(f"../../../../Factor_Analysis/Presentations/figures/India_karnataka.jpeg", format='JPEG', dpi=900)




# ************************************************************************
# RUN
# ************************************************************************
# plot_random_corr_matrix()
# plot_bootstrapping_results()
# plot_urban_rural_dist()
# plot_correlation_matrix()
# plot_bpl_correlation()
# plot_india_states()
# plot_india_districts()
# plot_one_district()
# dhs_data()








