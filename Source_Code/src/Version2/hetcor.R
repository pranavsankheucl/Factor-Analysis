# Import polycor library
library(polycor)
library(haven)
library(readxl)
library(dplyr)
library(psych)  # For factor analysis
library(Matrix)  # For nearPD to make matrix positive semidefinite
library(data.table) 

#################################################
# Read Files
#################################################


print("Reading File....")
path_in  <- "../../DATA/India-DHS-2019-21/processed_data/"   # folder path
filename <- "PROCESSED_FAV_2.csv"
filepath <- paste0(path_in, filename)

df <- read.csv(filepath, header=TRUE)
info_df <- read_excel("../../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet = "Version2.1")

print("Done")


#################################################
# Filter Columns Based on info_df
#################################################

# Select only the variables that are listed in info_df
selected_vars <- info_df$VariableName  # Get variable names from info_df
df <- df[, colnames(df) %in% selected_vars]

print("Data filtered based on info_df")


#################################################
# Preprocess Data
#################################################


# Convert Variables Based on info_df
for (i in 1:nrow(info_df)) {
  
  var_name   <- info_df$VariableName[i]    # Name of the variable
  class_type <- info_df$Class[i]           # Class of the variable. 1 == Numeric, 2 == Categorical
  cat_type   <- info_df$CatType[i]         # Type of categorical variable. 1 == Nominal, 2 == Ordinal
  
  if (class_type == 1) {
    # Numeric: Ensure variable is numeric
    df[[var_name]] <- as.numeric(df[[var_name]])
  } else if (class_type == 2) {
    # Categorical: Convert variable to factor
    df[[var_name]] <- factor(df[[var_name]])
    if (!is.na(cat_type) && cat_type == 2) {
      # Ordinal: Specify levels explicitly
      df[[var_name]] <- ordered(df[[var_name]])
    }
  }
}


#################################################
# Compute Correlation Matrix
#################################################




corr_matrix <- hetcor(df, ML = FALSE, std.err = TRUE, use = c("pairwise.complete.obs"),bins=4, pd=TRUE, parallel=TRUE, ncores=10)

corr_matrix$correlations

filename  <- "hetcor_correlation_matrix_FAV_2_1.csv"
filepath  <- paste0("OUTPUT/correlation_matrices/", filename)
write.csv(corr_matrix$correlations, filepath, row.names = TRUE)
