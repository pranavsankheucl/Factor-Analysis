
'''
General Utility Functions and Variables
'''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import time
import scipy.stats as stats
import matplotlib.cm as cm
import matplotlib.colors as mcolors
from matplotlib.colors import to_hex
from matplotlib.gridspec import GridSpec
from matplotlib.colors import ListedColormap
from matplotlib.colors import LinearSegmentedColormap



def plot_heatmap_with_annotations(data, annotations, colors):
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

    return fig

# # Example Usage
# # Create a 5x10 matrix
# data = np.random.rand(10, 5)
# # Define the same set of annotations and colors
# base_annotations = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
# num_colors = len(base_annotations)
# # Generate a list of colors
# colors = sns.color_palette("gray", num_colors)
# heatmap_with_annot_fig = plot_heatmap_with_annotations(data, annotations, colors)
# # heatmap_with_annot_fig.savefig('heatmap_with_annot.png', transparent=True, bbox_inches="tight")
# plt.show()


def plot_heatmap(fig, ax, matrix, xticks, color_scheme="coolwarm", title="Heatmap", colorbar=True):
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
        ax=ax
    )
    
    # Customize font styles
    plt.xticks(fontsize=15, fontfamily="Times New Roman", fontweight="normal")
    # plt.yticks(fontsize=12, fontfamily="Times New Roman", fontweight="normal")
    return fig

# # Example Use
# heatmap_fig, ax = plt.subplots(figsize=(10, 10))
# data = np.random.rand(10,10)
# heatmap_fig = plot_heatmap(heatmap_fig, ax, data, labels, color_scheme=sns.cubehelix_palette(as_cmap=True))
# heatmap_fig.savefig('heatmap.png', transparent=True, bbox_inches="tight")
# heatmap_fig.savefig('heatmap.pdf', format='pdf', bbox_inches="tight")
# plt.show()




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




