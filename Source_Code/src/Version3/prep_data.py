import pandas as pd
import numpy as np
from datetime import datetime
import os
from itertools import combinations
import time
import utils

# Global paths
path_in = "../../DATA/India-DHS-2019-21/processed_data/"   # folder path

#********************************************************************************
# 1: Functions for Importing and Processing Data
#********************************************************************************

# Read the DTA File produced by STATA code
def read_raw_stata_file(filename):
    df = pd.read_stata(path_in + filename,convert_categoricals=False)
    return df

def separate_rural_urban(df, Version_Name):
    print("Separating Urban and Rural Data")

    # Directory to save the CSV files
    output_folder = path_in + Version_Name
    
    # Create the folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Group by the 'region' column and save each sub-dataframe as a CSV
    for area, sub_df in df.groupby('area'):
        # Save each sub-dataframe to a CSV file
        if area == 0:
            rural_df = sub_df
            sub_df.to_csv(os.path.join(output_folder, f"rural_data.csv"), index=False)
        if area == 1:
            urban_df = sub_df
            sub_df.to_csv(os.path.join(output_folder, f"urban_data.csv"), index=False)

    print(f"Sub-dataframes saved in the folder: {output_folder}")
    return rural_df, urban_df



# Read the file containing information of variables
def read_info_file(sheetName): 
    filepath      = path_in + "VariablesUsed.xlsx"
    df            = pd.read_excel(filepath, sheet_name=sheetName, engine='openpyxl')
    return df

def process_FAV_3(hh_df):
    hh_df['sex'] = hh_df['sex'].replace({
        1: 0,  # Men
        2: 1,  # Women
    })

    hh_df['hh_head_sex'] = hh_df['hh_head_sex'].replace({
        1: 0,  # Men
        2: 1,  # Women
    })

    hh_df['marital'] = hh_df['marital'].replace({
        1: 0,  # "Never married" -> 0
        2: 1,  # "Married" -> 1
        3: 1,  # "Widowed" -> 1
        4: 1,  # "Divorced" -> 1
        5: 1   # "Not living together" -> 1
    })


    hh_df['ranked_caste_hh'] = hh_df['caste_hh'].replace({
        1: 1,  # "Scheduled caste" 
        2: 0,  # "Scheduled tribe" 
        3: 2,  # "Other backward class" 
        4: 3   # "None of them" 
    })

    hh_df['binary_caste_hh'] = hh_df['caste_hh'].replace({
        0: 0,  # "Scheduled tribe"
        1: 0,  # "Scheduled caste"
        2: 0,  # "Other backward class"
        3: 1   # "None of them"
    })


    hh_df['hh_structure'] = hh_df['hh_structure'].replace({
        1: 0,       # "Nuclear"
        2: 1       # "Non-Nuclear"
    })


    hh_df['improved_toilet_location'] = hh_df['toilet_location'].replace({
        1: 2,       # "In own dwelling"
        2: 1,       # "In own yard/plot"
        3: 0,       # "Elsewhere"
    })


    hh_df['improved_drainage'] = hh_df['drainage_facility_type'].replace({
        1:3,         # "Closed drainage"
        2:2,         # "Open drainage"
        3:1,         # "Drain to soak pit"
        4:0          # "No drainage"
    })


    hh_df['dist_water'] = hh_df['dist_water'].replace({
        996: 0,  #  On premises
    })


    hh_df['improved_water_location'] = hh_df['water_source_location'].replace({
        1: 2,       # "In own dwelling"
        2: 1,       # "In own yard/plot"
        3: 0,       # "Elsewhere"
    })    


    hh_df['improved_house'] = hh_df['house_type'].replace({
        1: 0,       # "Kaccha"
        2: 1,       # "Semi Pucca"
        3: 2,       # "Pucca"
    })


    hh_df['improved_stove'] = hh_df['stove_type'].replace({
        3: 0,       # "Open fire"
        2: 1,       # "Chullah"
        1: 2,       # "Stove"
        
    })


    hh_df['mosq_net_use'] = hh_df['mosq_net_use'].replace({
         3:0,   # "No net in household"
         0:1,   # "No"
         2:2,   # "Some children"
         1:3,   # "All children"
    })


    hh_df['salt_iodine_test'] = hh_df['salt_iodine_test'].replace({
        0:1, # "No iodine"
        1:2, # "Iodine present"
        3:0, # "No salt in household"
    })


    hh_df['anemia_combined'] = hh_df['anemia_combined'].replace({
         4:0, # "Not anemic"   
         3:1, # "Mild"
         2:2, # "Moderate"
         1:3  # "Severe"

    })

    hh_df['bp_cuff_size'] = hh_df['bp_cuff_size'].replace({
         1:0, # "Small: 17cm-22cm"
         2:1, # "Medium: 23cm-31cm"
         3:2  # "Large: 32cm-42cm"
    })


    def vehicle_type(df):
        vehicle_type = (
            df["car"] * 4 +  # Highest priority
            df["motorbike"] * (df["car"] == 0) * 3 +  
            df["bicycle"] * (df["car"] == 0) * (df["motorbike"] == 0) * 2 +  
            df["animal_cart"] * (df["car"] == 0) * (df["motorbike"] == 0) * (df["bicycle"] == 0) * 1
        )
        return vehicle_type.values


    def categorize_washing_agent(row):
        if row["none_items"] == 1:
            return 0  # No agent
        elif row["ash_washH"] == 1:
            return 1  # Ash
        elif row["soap_washH"] == 1:
            return 2  # Soap
        else:
            return np.nan  # Missing value

    def television_type(row):
        if row["television"] == 0:
            return 0  # No TV
        elif row["BW_tv"] == 1:
            return 1  # Black and White TV
        elif row["colour_tv"] == 1:
            return 2  # Colour TV
        else:
            return np.nan  # Missing value

    def create_has_tb(df):
                
        # Initialize TB_patient as zero for all individuals
        df["has_TB"] = 0

        # Process only households that have TB patients
        tb_hh = df[df["tuberculosis_hh"] == 1]  # Households with TB patients
        # Reshape TB patient line numbers into a single column for easier comparison
        tb_long = tb_hh.melt(
            id_vars=["hh_id"], 
            value_vars=["tb_P1_lineNo", "tb_P2_lineNo", "tb_P3_lineNo", "tb_P4_lineNo"], 
            var_name="tb_person", 
            value_name="TB_Patient_lineNo"
        )
        
        # Remove rows where line number is 95 (indicating no more TB patients)
        tb_long = tb_long[tb_long["TB_Patient_lineNo"] != 95]
        tb_long = tb_long.rename(columns={'TB_Patient_lineNo': 'lineNo'})    
        # Merge back with the original dataframe to mark TB patients
        df = df.merge(tb_long[["hh_id", "lineNo"]], on=["hh_id", "lineNo"], how="left", indicator=True)

        # Assign has_TB = 1 for individuals whose line number matches TB patient line numbers
        df.loc[df["_merge"] == "both", "has_TB"] = 1

        output_df = df.drop_duplicates(subset=['ind_id'])

        return output_df["has_TB"].values

    def create_has_disability(df):
        # Initialize TB_patient as zero for all individuals
        df["has_disability"] = 0

        # Process only households that have TB patients
        disability_hh = df[df["disability_hh"] == 1]  # Households with TB patients

        # Reshape TB patient line numbers into a single column for easier comparison
        disability_long = disability_hh.melt(
            id_vars=["hh_id"], 
            value_vars=["disability_P1_lineNo", "disability_P2_lineNo", "disability_P3_lineNo", "disability_P4_lineNo"], 
            var_name="tb_person", 
            value_name="Disablity_lineNo"
        )

        # Remove rows where line number is 95 (indicating no more TB patients)
        disability_long = disability_long[disability_long["Disablity_lineNo"] != 95]
        disability_long = disability_long.rename(columns={'Disablity_lineNo': 'lineNo'})

        # Merge back with the original dataframe to mark TB patients
        df = df.merge(disability_long[["hh_id", "lineNo"]], on=["hh_id", "lineNo"], how="left", indicator=True)

        # Assign TB_patient = 1 for individuals whose line number matches TB patient line numbers
        df.loc[df["_merge"] == "both", "has_disability"] = 1

        output_df = df.drop_duplicates(subset=['ind_id'])

        return output_df["has_disability"].values


    # def get_num_children15_attending_school(df):
    #     # Get Ratio of Number of Children under 25 attending school in the Household

    #     df['is_child'] = df['age'] < 25  # Identify children under 25
    #     df['is_attending'] = df['curr_member_attending'] == 1  # Identify children attending school

    #     # Group by household and calculate the ratio
    #     ratio_df = df.groupby('hh_id').apply(
    #         lambda x: x['is_attending'].sum() / x['is_child'].sum() if x['is_child'].sum() > 0 else np.nan
    #     ).reset_index(name='ratio_children_attending')

    #     # Merge back to the original dataframe
    #     df = df.merge(ratio_df, on='hh_id', how='left')

    #     df = df.drop_duplicates(subset=['ind_id'])
    #     output =  df["ratio_children_attending"].values
    #     return output

        
    # Creating New Variables

    hh_df["vehicle_type"] = vehicle_type(hh_df)
            
    hh_df["television_type"] = hh_df.apply(television_type, axis=1)
    # hh_df = pd.concat([hh_df, pd.DataFrame({'television_type': hh_df.apply(television_type, axis=1)})], axis=1)

    hh_df["hand_washing_agent"] = hh_df.apply(categorize_washing_agent, axis=1)

    # If number of rooms is reported to zero, convert them to 1
    hh_df['num_room_sleeping_dummy'] = hh_df['num_room_sleeping'].replace({0: 1}) 

    hh_df["crowding"] = hh_df["hhsize"]/hh_df["num_room_sleeping_dummy"]

    hh_df["has_TB"]         = create_has_tb(hh_df)

    hh_df["has_disability"] = create_has_disability(hh_df)


    # Number of Home Appliances 
    hh_df["home_appliances"] =  hh_df[['AC_cooler' ,'washing_machine' , 'refrigerator' , 'electric_fan', 'sewing_machine', 'pressure_cooker']].sum(axis=1)

    # Number of entertainment elec applicances owned
    hh_df["entertainment_electric_appliances_num"] =  hh_df[['computer',  'radio',  'watch',  'television']].sum(axis=1)


    # Number of Home Appliances 
    hh_df["appliances"] =  hh_df[['AC_cooler' ,'washing_machine' , 'refrigerator' , 'electric_fan', 'sewing_machine', 'pressure_cooker', 'computer',  'radio',  'watch',  'television']].sum(axis=1)

    # Combining ownership of animals to create a variable to contain number of animal classes that the household/individual owns
    hh_df['livestock_num'] = hh_df[['cattle', 'camels', 'horses', 'goat', 'pigs', 'chickens']].sum(axis=1)

    # Combining ownership of furniture items to create a variable to contain number of furniture classes that the household/individual owns
    hh_df['furniture_num']  = hh_df[['mattress', 'Chair', 'Cot', 'Table']].sum(axis=1)

    # Creating a variable to indicate ownership of farm equipment
    hh_df['farm_equipment'] = hh_df[['thresher', 'tractor']].any(axis=1).astype(int)

    # hh_df["ratio_children_attending_school"] = get_num_children15_attending_school(hh_df)


    hh_df['kitchen_seproom'] = hh_df['kitchen_seproom'].replace({
        0: 1,      # "No Separate Room for Kitchen in the House"
        1: 2       # "Separate Room for Kitchen in the House"
    })

    hh_df['improved_kitchen_location'] = np.where(hh_df['food_cook_location'] == 3, 0, hh_df['kitchen_seproom'])

    # Use owns_agri_land variable, assign 0 to land_area & irrigated_land to reduce missing value
    hh_df['land_area'] = np.where(hh_df['owns_agri_land'] == 0, 0, hh_df['land_area'])
    hh_df['irrigated_land'] = np.where(hh_df['land_area'] == 0, 0, hh_df['irrigated_land'])

    # # Select HHs with an eligible child to go to school
    # hh_df['curr_member_eduyears'] = np.where(hh_df['hh_children_schoolage'] == 1, hh_df['curr_member_eduyears'], 0)
    # hh_df['curr_member_edulevel'] = np.where(hh_df['hh_children_schoolage'] == 1, hh_df['curr_member_edulevel'], 0)
    
    # Take the Maximum Years of Child Education in a HH
    # hh_df['curr_member_eduyears'] = hh_df.groupby('hh_id')['curr_member_eduyears'].transform(lambda x: x.max(skipna=True))
    # # Take the Maximum Level of Child Education in a HH
    # hh_df['curr_member_edulevel'] = hh_df.groupby('hh_id')['curr_member_edulevel'].transform(lambda x: x.max(skipna=True))
    

    hh_df['d_preschool_attendance'] = hh_df.groupby('hh_id')['d_preschool_attendance'].transform(lambda x: x.max(skipna=True))
    hh_df['d_school_attendance'] = (hh_df['d_primary_attendance'].astype(bool) | hh_df['d_secondary_attendance'].astype(bool)).astype(int) 
    hh_df['d_school_attendance_all'] = (hh_df['d_primary_attendance'].astype(bool) | hh_df['d_secondary_attendance'].astype(bool) | hh_df['d_preschool_attendance'].astype(bool)).astype(int) 

    # identify preschool going children and assign the curr_member_edulevel some value (here 10).
    hh_df['curr_member_edulevel'] = np.where(hh_df['preschool_attendance'] == 1, 10, hh_df['curr_member_edulevel'])
    hh_df['curr_member_edulevel'] = hh_df['curr_member_edulevel'].replace({
            0: 0, # No Education 
            10:1, # Preschool
            1:2,  # Primary
            2:3,  # Secondary
            3:4   # Higher/No-Eligible Children
        })
    hh_df["child_flag"] = (hh_df["age"] < 18) # identify 18 or younger
    hh_df["nan_val"] = (hh_df["curr_member_eduyears"] > hh_df["age"]) # impossible data where edu years is more than age
    hh_df['curr_member_eduyears'] = np.where(hh_df['nan_val'] == 1, np.nan, hh_df['curr_member_eduyears'])
    hh_df['curr_member_edulevel'] = np.where(hh_df['nan_val'] == 1, np.nan, hh_df['curr_member_edulevel'])
    # Keep curr_member_eduyears/level information only for children (<18 years)
    hh_df['curr_member_eduyears'] = np.where(hh_df['child_flag'] == 0, 0, hh_df['curr_member_eduyears'])
    hh_df['child_edu_level']      = np.where(hh_df['child_flag'] == 0, 0, hh_df['curr_member_edulevel'])
    # Get number of children under 18 in the household
    hh_df["num_children"] = hh_df.groupby('hh_id')['child_flag'].transform(lambda x: x.sum(skipna=True))
    # Transform child_flag to indicate Households with atleast one child under 18
    hh_df['child_flag'] = hh_df.groupby('hh_id')['child_flag'].transform(lambda x: x.max(skipna=True))
    # If number of children is zero, then assign level of education to highest i.e. 4
    hh_df['child_edu_level'] = np.where(hh_df['num_children'] == 0, 4, hh_df['curr_member_edulevel'])
    import pdb; pdb.set_trace()
    # Average Child Education Level in the HH
    # hh_df['child_avg_edu_level'] = hh_df.groupby('hh_id')['child_edu_level'].transform(lambda x: x.sum(skipna=True))/hh_df["num_children"]
    # hh_df['child_edu_level'] = np.where(hh_df['num_children'] == 0, 4, hh_df['curr_member_edulevel'])
    hh_df['child_avg_edu_level'] = hh_df.groupby('hh_id')['child_edu_level'].transform(lambda x: x.mean(skipna=True))
    # Maximum Child Education Level in the HH
    hh_df['child_max_edu_level'] = hh_df.groupby('hh_id')['child_edu_level'].transform(lambda x: x.max(skipna=True))
    # Minimum Child Education Level in the HH
    hh_df['child_min_edu_level'] = hh_df.groupby('hh_id')['child_edu_level'].transform(lambda x: x.min(skipna=True))


    bins   = [0, 18.5, 25, 30, float('inf')]
    labels = [0, 1, 2, 3]  # Numeric categories
    hh_df['bmi_categorized']  = pd.cut(hh_df['bmi_combined'], bins=bins, labels=labels, right=False)
    hh_df['bmi_binarized'] = (hh_df['bmi_combined'] < 18.5).astype(int)

    hh_df['bmi_binarized'] = hh_df.groupby('hh_id')['bmi_binarized'].transform(lambda x: x.max(skipna=True))
    hh_df['anemia_combined'] = hh_df.groupby('hh_id')['anemia_combined'].transform(lambda x: x.max(skipna=True))

    return hh_df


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



def process_nutrition_data(df):
    
    # Combine BMI of adolescent boys and girls
    df['adolescent_bmi_z'] = df['z_bmi'].fillna(df['z_bmi_b'])

    # For a HH, assign the lowest BMI
    df['adolescent_bmi_z'] = df.groupby('hh_id')['adolescent_bmi_z'].transform(lambda x: x.min(skipna=True))
    # For a HH, assign the lowest underweight, stunted, wasting z-score 
    df['weight_for_age_z_score'] = df.groupby('hh_id')['weight_for_age_z_score'].transform(lambda x: x.min(skipna=True))
    df['height_for_age_z_score'] = df.groupby('hh_id')['height_for_age_z_score'].transform(lambda x: x.min(skipna=True))
    df['bmi_for_age_z_score']    = df.groupby('hh_id')['bmi_for_age_z_score'].transform(lambda x: x.min(skipna=True))
    
    threshold = -2.0
    # Binarize variables

    # In these variables, HHs that do not have eligible adolescents and children, have missing values
    df['low_adolescent_bmi_missing'] = np.where(df['adolescent_bmi_z'].isna(), np.nan, np.where(df['adolescent_bmi_z'] < threshold, 1, 0))
    df['stunted_missing'] = np.where(df['height_for_age_z_score'].isna(), np.nan, np.where(df['height_for_age_z_score'] < threshold, 1, 0))
    df['underweight_missing'] = np.where(df['weight_for_age_z_score'].isna(), np.nan, np.where(df['weight_for_age_z_score'] < threshold, 1, 0))
    df['wasting_missing'] = np.where(df['bmi_for_age_z_score'].isna(), np.nan, np.where(df['bmi_for_age_z_score'] < threshold, 1, 0))
    df['underweight_or_stunted_missing'] = (df['underweight_missing'].astype(bool) | df['stunted_missing'].astype(bool)).astype(int)
    df['underweight_or_stunted_or_wasting_missing'] = (df['underweight_missing'].astype(bool) | df['stunted_missing'].astype(bool)| df['wasting_missing'].astype(bool)).astype(int)

    # In these variables, HHs that do not have eligible adolescents and children, are assigned 0 value
    # This results into variables being recoded as:
    # "low_adolescent_bmi_mpi" <- HH has atleast one undernourished adolescent
    # "stunted_mpi"            <- HH has atleast one stunted child (<5)
    # "underweight_mpi"        <- HH has atleast one underweight child (<5)
    # "wasting_mpi"            <- HH has atleast one wasting child (<5)

    df['low_adolescent_bmi_mpi'] = np.where(df['adolescent_bmi_z'] < threshold, 1, 0)
    df['stunted_mpi'] = np.where(df['height_for_age_z_score'] < threshold, 1, 0)
    df['underweight_mpi'] = np.where(df['weight_for_age_z_score'] < threshold, 1, 0)
    df['wasting_mpi'] = np.where(df['bmi_for_age_z_score'] < threshold, 1, 0)
    # HH has atleast one underweight or stunted child (<5)
    df['underweight_or_stunted_mpi'] = (df['underweight_mpi'].astype(bool) | df['stunted_mpi'].astype(bool)).astype(int)
    # HH has atleast one underweight or stunted or wasting child (<5)
    df['underweight_or_stunted_or_wasting_mpi'] = (df['underweight_mpi'].astype(bool) | df['stunted_mpi'].astype(bool)| df['wasting_mpi'].astype(bool)).astype(int)


    return df





#********************************************************************************
# 3: RUN
#********************************************************************************

def main():



    ########################################################
    # Version 3.0
    ########################################################

    
    
    # household_ques_filename = "HOUSEHOLD_RECODE_DATA_FAV_3_0.dta"

    # print(f"Reading Files")
    # hh_df     = pd.read_stata(path_in + Version_Name + household_ques_filename, convert_categoricals=False)
    # print(f"Done\n")
    # hh_df = process_FAV_3(hh_df)
    
    # # Child Mortality Data
    # print(f"Merging CM Data")
    # cm_filename = "CM_FAV_3_0.dta"
    # cm_df = pd.read_stata(path_in + Version_Name + cm_filename, convert_categoricals=False) 
    # hh_df = hh_df.merge(cm_df, on=["ind_id"], how="left", indicator=False)    
    # print(f"Done\n")

    # # Nutrition Data
    # print(f"Merging Nutrition Data")    
    # nutr_filename = "nutrition_FAV_3_0.dta"
    # nutr_df = pd.read_stata(path_in + Version_Name + nutr_filename, convert_categoricals=False) 
    # nutr_df = process_nutrition_data(nutr_df)
    # hh_df = hh_df.merge(nutr_df, on=["ind_id"], how="left", indicator=False)
    # print(f"Done\n")



    # filename = "PROCESSED_FAV_3_0.csv"
    # filepath = path_in + Version_Name + filename
    # hh_df.to_csv(filepath, index=False)
    # print(f"Save Data to CSV File to {filepath}")





    # Normalise

    # normalised_data_path = path_in + Version_Name + "normalised/"
    # os.makedirs(normalised_data_path, exist_ok=True)
    # print(f"Reading Files...")
    # filename = "PROCESSED_FAV_3_0.csv"
    # df       = pd.read_csv(path_in + Version_Name + filename)
    # info_sheetName  = "Version3Test"
    # info_df         = read_info_file(info_sheetName)
    # print(f"Done")
    
    # min_age = 18
    # max_age = 49
    # filt_df = df[(df['age'] >= min_age) & (df['age'] <= max_age)]


    # print(f"New Normalising...")
    # norm_df = utils.normalize_origdata(df, info_df)
    # print(f"Done")
    # savepath = normalised_data_path + filename
    # norm_df.to_csv(savepath,index=False)
    # print("Save Normalised File")

    Version_Name = "FAV_3_0/"
    print(f"Reading Files...")
    filename = "PROCESSED_FAV_3_0.csv"
    df       = pd.read_csv(path_in + Version_Name + filename)
    print(f"Done")


    rural_df, urban_df = separate_rural_urban(df, Version_Name)

    normalised_data_path = path_in + Version_Name + "normalised/"
    os.makedirs(normalised_data_path, exist_ok=True)
    print(f"New Normalising...")
    info_sheetName  = "Version3Test"
    info_df         = read_info_file(info_sheetName)
    info_df         = info_df.drop([5]).reset_index(drop=True)
    rural_norm_df = utils.normalize_origdata(rural_df, info_df)
    urban_norm_df = utils.normalize_origdata(urban_df, info_df)
    print(f"Done")
    savepath = normalised_data_path + "rural.csv"
    rural_norm_df.to_csv(savepath,index=False)
    savepath = normalised_data_path + "urban.csv"
    urban_norm_df.to_csv(savepath,index=False)
    print("Save Normalised File")




    pass


main()





















