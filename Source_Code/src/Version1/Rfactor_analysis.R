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
path_in  <- "../DATA/India-DHS-2019-21/processed_data/"   # folder path
filename <- "PROCESSED_FAV_1_2.csv"
filepath <- paste0(path_in, filename)

df <- read.csv(filepath, header=TRUE)
info_df <- read_excel("../DATA/India-DHS-2019-21/processed_data/VariablesUsed.xlsx", sheet = "Version1.2")

print("Done")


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




corr_matrix <- hetcor(df, ML = FALSE, std.err = TRUE, use = c("pairwise.complete.obs"), 
			  bins=4, pd=TRUE, parallel=TRUE, ncores=8,)

corr_matrix$correlations

filename  <- "R_correlation_matrix_FAV_1_2.csv"
filepath  <- paste0("OUTPUT/correlation_matrices/", filename)
write.csv(corr_matrix$correlations, filepath, row.names = TRUE)



#################################################
# Perform Factor Analysis
#################################################




corr_matrix <- as.matrix(fread(paste0("OUTPUT/correlation_matrices/", "R_correlation_matrix_FAV_1_2.csv")))
pycorr_matrix <- as.matrix(fread(paste0("OUTPUT/correlation_matrices/", "python_correlation_matrix_FAV_1_2.csv")))

# Replace NA values in matrix1 with corresponding values from matrix2
# corr_matrix <- ifelse(is.na(corr_matrix), pycorr_matrix, corr_matrix)

# Step 2: Make correlation matrix positive semidefinite
corr_matrix <- corr_matrix[, -1]
corr_matrix <- apply(corr_matrix, c(1, 2), as.numeric)
corr_matrix_psd <- as.matrix(nearPD(corr_matrix, corr=TRUE)$mat)

# Step 3: Perform factor analysis
factor_analysis <- fa(r = corr_matrix_psd, nfactors = 10, rotate = "oblimin", fm = "ml", scores="regression",  use="pairwise")




# Step 4: Compute factor scores for each individual
factor_scores <- factor.scores(df, factor_analysis, missing=TRUE)

# Combine factor scores with original data
data_with_scores <- cbind(data, factor_scores$scores)

# Display the first few rows of the dataset with factor scores
head(data_with_scores)




# Convert loadings to a matrix
loadings_matrix <- as.matrix(factor_analysis$loadings)

# Convert to a data frame for manipulation
loadings_df <- as.data.frame(loadings_matrix)

# Prepare data for the Excel sheet
loadings_list <- list()
for (i in 1:ncol(loadings_df)) {
  factor_loadings <- loadings_df[, i]
  factor_data <- data.frame(
    Loading = factor_loadings,
    Variable = rownames(loadings_df)  # Use row names for variable names
  )
  # Sort by absolute loading values (descending)
  factor_data <- factor_data[order(abs(factor_data$Loading), decreasing = TRUE), ]
  # Add sorted columns for each factor
  loadings_list[[paste0("Factor_", i, "_Loadings")]] <- factor_data$Loading
  loadings_list[[paste0("Factor_", i, "_Variables")]] <- factor_data$Variable
}

# Combine all columns into a single data frame
loadings_excel <- do.call(cbind, loadings_list)

# Write the data to an Excel file
library(openxlsx)

loadings_excel <- as.matrix(loadings_excel)
write.csv(loadings_excel, "OUTPUT/sorted_factor_loadings/psych_Factor_Loadings_FAV_1_2.csv", row.names = FALSE)

write.xlsx(loadings_excel, file = "OUTPUT/sorted_factor_loadings/psych_Factor_Loadings_FAV_1_2.xlsx", rowNames = FALSE)

# Message indicating success
cat("Factor loadings have been saved to 'Factor_Loadings.xlsx'.\n")















