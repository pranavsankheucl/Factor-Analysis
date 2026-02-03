# Load required libraries
library(readr)
library(readxl)
library(dplyr)
library(stringdist)
library(BayesFactor)

filename <- "PROCESSED_FAV_1_2.csv"
filepath <- file.path("../DATA/India-DHS-2019-21/processed_data/", filename)
df <- read_csv(filepath)

# Filepaths and data loading
factor_score_filepath <- "OUTPUT/factor_scores/factor_scores_FAV_1_2_1.csv"
factor_scores_df <- read.csv(factor_score_filepath)

# Adding 'region' column to factor scores
factor_scores_df$region <- df$region

# Load State GDP data
state_gdp_filepath <- "../DATA/Shared/StateGDP.xlsx"
state_gdp_df <- read_excel(state_gdp_filepath, sheet = "CurrentPrices")


# List of NFHS5 state names
NFHS5_state_list <- c(
    "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", 
    "Chandigarh", "Chhattisgarh", "Dadra & Nagar Haveli and Daman & Diu", "Goa", "Gujarat", 
    "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka", "Kerala", 
    "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", 
    "Mizoram", "Nagaland", "Delhi", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", 
    "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
)

# Function to match states using string distance
match_states <- function(df, state_list) {
  matched_indices <- lapply(df$State_Name, function(name) {
    distances <- stringdist::stringdistmatrix(name, state_list, method = "jw")
    best_match <- which.min(distances)
    list(Matched_State = name, NFHS_State = state_list[best_match], Score = 1 - distances[best_match], Index = best_match)
  })
  matched_indices_df <- do.call(rbind, lapply(matched_indices, as.data.frame))
  colnames(matched_indices_df) <- c("Matched_State", "NFHS_State", "Score", "Index")
  return(matched_indices_df)
}

# Perform matching
matched_indices_df <- match_states(state_gdp_df, NFHS5_state_list)
state_gdp_df$NFHS_State_Index <- as.numeric(matched_indices_df$Index)
factor_scores_df$region = df$region
# Process factor scores and compute correlations
for (factor_num in 1:5) {
  # Calculate mean score by region
  score_by_region <- factor_scores_df %>%
    group_by(region) %>%
    summarise(Avg_Score = mean(get(paste0("Factor_", factor_num)), na.rm = TRUE))
  
  avg_score_region <- score_by_region$Avg_Score
  
  # Match average scores to State GDP
  state_gdp_df[paste0("Avg_Factor", factor_num, "_Score")] <- avg_score_region[state_gdp_df$NFHS_State_Index]
  
  # Scale down GDP Per Capita (optional)
  # state_gdp_df$`2020-21` <- state_gdp_df$`2020-21` / 10000
  
  # Calculate correlation
  corr_result <- cor.test(
    state_gdp_df[[paste0("Avg_Factor", factor_num, "_Score")]],
    state_gdp_df$`2020-21`,
    use = "complete.obs"
  )
  
  # Perform Bayes Factor correlation
  bf_result <- correlationBF(y = state_gdp_df[[paste0("Avg_Factor", factor_num, "_Score")]], x = state_gdp_df$`2020-21`)


  cat(sprintf(
    "Bayes Factor correlation between 'score' and 'validation_var' is: BF = %.3f ± %.3f\n", 
    bf_result@bayesFactor$bf, 
    bf_result@bayesFactor$error
  ))

  cat(sprintf("Correlation between Statewise Per Capita GDP and Factor %d is: r = %.3f, p = %.3f\n",
              factor_num, corr_result$estimate, corr_result$p.value))
}


#************************************************************
# Second 
#************************************************************


# Load necessary library
library(readr)
library(dplyr)
library(BayesFactor)

# Step 1: Read the main CSV file
# filename <- "PROCESSED_FAV_1_2.csv"
filename <- "1_data.csv"
# filepath <- file.path("../DATA/India-DHS-2019-21/processed_data/", filename)
filepath <- file.path("../../DATA/India-DHS-2019-21/processed_data/FAV_1_3_2", filename)

df <- read_csv(filepath)

# Step 2: Read the factor score CSV file
# factor_score_filename <- "factor_scores_FAV_1_2_1.csv"
factor_score_filename <- "1_scores_FAV_1_3_2.csv"
# factor_score_filepath <- file.path("OUTPUT", "factor_scores", factor_score_filename)
factor_score_filepath <- file.path("OUTPUT", "factor_scores", "FAV_1_3_2", factor_score_filename)
factor_score_df <- read_csv(factor_score_filepath)

# Step 3: Extract the "has_bpl" column
bpl_card <- df$has_bpl

num_factors <- 4
BF_matrix <- matrix(nrow = 1, ncol = num_factors)

# Loop through factor numbers 1 to 4
for (factor_num in 1:num_factors) {
  
  # Create the data frame for this factor
  data <- data.frame(
    score = factor_score_df[[paste0("Factor_", factor_num)]],  # Dynamically access each factor column
    validation_var = bpl_card,
    region = df$region
  )

  # Step 5: Remove rows with NA values
  data <- na.omit(data)


  # Step 2: Select relevant columns
  data <- data %>% select(score, validation_var)

  data <- as.data.frame(data)

  # Perform logistic regression
  logistic_model <- glm(
    validation_var ~ score,
    data = data,
    family = binomial
  )

  # Extract the model summary
  summary_model <- summary(logistic_model)
  # Extract coefficients
  coefficients <- summary_model$coefficients
  # Odds ratio for 'score'
  odds_ratio <- exp(coefficients["score", "Estimate"])
  # P-value for the score variable
  p_value <- coefficients["score", "Pr(>|z|)"]

  # Calculate the 95% Confidence Interval for the coefficient
  conf_int <- confint(logistic_model, "score", level = 0.95)

  
  # Output results
  cat(sprintf(
    "Logistic Regression with Validation Variable for Factor %d:\n",
    factor_num
  ))
  cat(sprintf("Odds Ratio for 'score': %.10f\n", odds_ratio))
  cat(sprintf("P-value for 'score': %.10f\n", p_value))
  cat(sprintf("95%% Confidence Interval for 'score' coefficient: [%.10f, %.10f]\n", conf_int[1], conf_int[2]))
  
  # Perform Bayes Factor correlation. Note that this is only for two continuous variables
  # bf = correlationBF(y = data$validation_var, x = data$score)

  bf_logistic <- lmBF(validation_var ~ score, data = data)
  bf_logistic <- as.data.frame(bf_logistic)
  
  BF_matrix[factor_num] <- bf_logistic$bf

}
BFs_df <- as.data.frame(BF_matrix)
























posterior_samples_list <- list()

SR_list <- c(0.01, 0.1, 0.25, 0.5, 0.75, 1)
num_factors <- 5
num_samples <- length(SR_list)
BF_matrix <- matrix(nrow = num_samples, ncol = num_factors)

# Loop through sample proportion 0.01 to 0.5
for (sample_index in 1:num_samples) {

  sample_fraction <- SR_list[sample_index]

  # Loop through factor numbers 1 to 5
  for (factor_num in 1:5) {
    
    # Create the data frame for this factor
    data <- data.frame(
      score = factor_score_df[[paste0("Factor_", factor_num)]],  # Dynamically access each factor column
      validation_var = bpl_card,
      region = df$region
    )

    # Step 5: Remove rows with NA values
    data <- na.omit(data)

    
    # Step 1: Sample equally from each category
    data <- data %>%
      group_by(region) %>%
      group_modify(~ .x %>% sample_frac(size = sample_fraction / n_distinct(data$region))) %>%
      ungroup()

    # Step 2: Select relevant columns
    data <- data %>% select(score, validation_var)

    data <- as.data.frame(data)

    # # Perform logistic regression
    # logistic_model <- glm(
    #   validation_var ~ score,
    #   data = data,
    #   family = binomial
    # )

    # # Extract the model summary
    # summary_model <- summary(logistic_model)
    # # Extract coefficients
    # coefficients <- summary_model$coefficients
    # # Odds ratio for 'score'
    # odds_ratio <- exp(coefficients["score", "Estimate"])
    # # P-value for the score variable
    # p_value <- coefficients["score", "Pr(>|z|)"]

    # # Calculate the 95% Confidence Interval for the coefficient
    # conf_int <- confint(logistic_model, "score", level = 0.95)

    
    # # Output results
    # cat(sprintf(
    #   "Logistic Regression with Validation Variable for Factor %d:\n",
    #   factor_num
    # ))
    # cat(sprintf("Odds Ratio for 'score': %.10f\n", odds_ratio))
    # cat(sprintf("P-value for 'score': %.10f\n", p_value))
    # cat(sprintf("95%% Confidence Interval for 'score' coefficient: [%.10f, %.10f]\n", conf_int[1], conf_int[2]))
    
    # Perform Bayes Factor correlation. Note that this is only for two continuous variables
    # bf = correlationBF(y = data$validation_var, x = data$score)

    bf_logistic <- lmBF(validation_var ~ score, data = data)
    bf_logistic <- as.data.frame(bf_logistic)
    
    BF_matrix[sample_index, factor_num] <- bf_logistic$bf

    
    # bf = correlationBF(y = data$validation_var, x = data$score)
    # BFs[factor_num] <- bf@bayesFactor$bf

    # Print the result for each factor
    # cat(sprintf(
    #   "Bayes Factor correlation with BPL Variable for Factor %d is: BF = %.10f ± %.10f\n", 
    #   factor_num, 
    #   bf@bayesFactor$bf, 
    #   bf@bayesFactor$error
    # ))


    # posterior <- posterior(bf, iterations = 10000)
    
    # # Convert the posterior samples to a dataframe
    # BF_posterior_df <- as.data.frame(posterior)$rho
    
    # # Rename the columns for each factor (Factor_1, Factor_2, etc.)
    # colnames(BF_posterior_df) <- str(paste0("Factor_", factor_num))
    
    # # Add the dataframe to the list
    # posterior_samples_list[[factor_num]] <- BF_posterior_df

  }
  # BF_list.append(BFs)
  # BF_list <- append(BF_list, BFs))
  # BFs[factor_num] <- bf@bayesFactor$bf

}

BFs_df <- as.data.frame(BF_matrix)

# Set column names
colnames(BFs_df) <- paste0("SR_", SR_list)

# Convert to a data frame (optional)
BFs_df <- as.data.frame(BFs_df)

write.csv(BFs_df, "OUTPUT/correlationBF/BF_FAV_1_2_1.csv", row.names = FALSE)


# Combine all the factor dataframes into one dataframe by column
final_posterior_df <- do.call(cbind, posterior_samples_list)

# Optional: Save the final dataframe to a CSV file
write.csv(final_posterior_df, "OUTPUT/correlationBF/posterior_factors_FAV_1_2_1.csv", row.names = FALSE)

# Inspect the final dataframe
head(final_posterior_df)


















