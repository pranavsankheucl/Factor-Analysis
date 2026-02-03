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

def process_data_v1_1(df):
    '''
    According to the Factor Analysis Version: 1.1: https://liveuclac-my.sharepoint.com/:w:/r/personal/ucjupms_ucl_ac_uk/Documents/Pranav-PhD/Projects/Factor_Analysis/Project%20Log%20-%20Factor%20Analysis.docx?d=w103d11a0d6fb41fba827ab1072b9340d&csf=1&web=1&e=zZ4kN7&nav=eyJoIjoiMjEzODExODkyMCJ9
    1. Remove variables with large missing data 
       Done in the information dataframe 
    2. Recode variables with lots of labels 
       Done in the stata code
    3. Remove redundant/unecessary variables    
       Done in the information dataframe 
    4. Variables with low correlation with everyone    
       Done in the information dataframe  
    5. Combine variables
       Done Below  
    '''
    # These variables are calculated for children. Assigning these variables to all the members of household
    df['stunting'] = df.groupby('hh_id')['stunting'].transform(lambda x: x.max(skipna=True))
    df['underweight'] = df.groupby('hh_id')['underweight'].transform(lambda x: x.max(skipna=True))
    df['wasting'] = df.groupby('hh_id')['wasting'].transform(lambda x: x.max(skipna=True))

    # These variable is calculated for mother. Assigning these variables to all the members of household
    df['childu18_died_per_wom_5y'] = df.groupby('hh_id')['childu18_died_per_wom_5y'].transform(lambda x: x.max(skipna=True))

    # Combining ownership of animals to create a variable to contain number of animal classes that the household/individual owns
    df['livestock_num'] = df[['cattle', 'camels', 'horses', 'goat', 'pigs', 'chickens']].sum(axis=1)

    # Combining ownership of furniture items to create a variable to contain number of furniture classes that the household/individual owns
    df['furniture_num']  = df[['mattress', 'Chair', 'Cot', 'Table']].sum(axis=1)

    # Creating a variable to indicate ownership of affluent vehicles
    df['improved_vehicles'] = df[['motorbike', 'car']].any(axis=1).astype(int)
    # Creating a variable to indicate ownership of non-affluent vehicles 
    df['non_improved_vehicles'] = df[['bicycle', 'animal_cart', 'tractor']].any(axis=1).astype(int)

    # Number of entertainment elec applicances owned
    df["entertainment_electric_appliances_num"] =  df[['computer',  'radio',  'watch',  'television']].sum(axis=1)
    # Number of home/essential elec applicances owned
    df["home_electric_appliances_num"] =  df[['AC_cooler' ,'washing_machine' , 'refrigerator' , 'electric_fan']].sum(axis=1)
        
    return df


def process_data_v1_3_2(df):
    print(f"Processing Data According to protocol of Factor Analysis Version: 1.3.2")
    print("Separating Urban and Rural Data")

    # Directory to save the CSV files
    output_folder = path_in + "FAV_1_3_2/"
    
    # Create the folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Group by the 'region' column and save each sub-dataframe as a CSV
    for area, sub_df in df.groupby('area'):
        # Save each sub-dataframe to a CSV file
        sub_df.to_csv(os.path.join(output_folder, f"{area}_data.csv"), index=False)

    print(f"Sub-dataframes saved in the folder: {output_folder}")


def process_data_v1_3_1(df):
    print(f"Processing Data According to protocol of Factor Analysis Version: 1.3.1")
    print("Separating States")

    # Directory to save the CSV files
    output_folder = path_in + "FAV_1_3_1/"
    
    # Create the folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Group by the 'region' column and save each sub-dataframe as a CSV
    for region, sub_df in df.groupby('region'):
        # Save each sub-dataframe to a CSV file
        sub_df.to_csv(os.path.join(output_folder, f"{region}_data.csv"), index=False)

    print(f"Sub-dataframes saved in the folder: {output_folder}")


def process_data_v1_2(df):

    '''
    According to the Factor Analysis Version: 1.2
    
    ** Removing/Recode Non-Dichotomous Nominal Variables **
    1. Remove: Religion, Region (State), District, Relationship, Sex of Landowner
    2. Recode: Caste, Marital, land_ownership_sex, land_ownership_sex, hh_structure, toilet_location, drainage_facility_type, water_source_location, house_type, food_cook_location, stove_type
    '''
    print(f"Processing Data According to protocol of Factor Analysis Version: 1.2")

    df['marital'] = df['marital'].map({
        1: 0,  # "Never married" -> 0
        2: 1,  # "Married" -> 1
        3: 1,  # "Widowed" -> 1
        4: 1,  # "Divorced" -> 1
        5: 1   # "Not living together" -> 1
    })


    df['caste_hh'] = df['caste_hh'].map({
        1: 0,  # "Scheduled caste" -> 0
        2: 0,  # "Scheduled tribe" -> 0
        3: 0,  # "Other backward class" -> 0
        4: 1,  # "None of them" -> 1
    })


    # df['house_ownership_sex'] = df['house_ownership_sex'].map({
    #     1: 0,       # "Male Member"
    #     2: 1,       # "Female Member"
    #     3: np.nan,  # "Both"
    # })


    df['land_ownership_sex'] = df['land_ownership_sex'].map({
        1: 0,       # "Male Member"
        2: 1,       # "Female Member"
        3: np.nan,  # "Both"
    })


    df['hh_structure'] = df['hh_structure'].map({
        1: 0,       # "Nuclear"
        2: 1,       # "Non-Nuclear"
    })



    df['toilet_location'] = df['toilet_location'].map({
        1: 0,       # "In own dwelling"
        2: 1,       # "In own yard/plot"
        3: 2,       # "Elsewhere"
    })


    df['drainage_facility_type'] = df['drainage_facility_type'].map({
        1:0,         # "Closed drainage"
        2:1,         # "Open drainage"
        3:2,         # "Drain to soak pit"
        4:3          # "No drainage"
    })


    df['water_source_location'] = df['water_source_location'].map({
        1: 0,       # "In own dwelling"
        2: 1,       # "In own yard/plot"
        3: 2,       # "Elsewhere"
    })


    df['house_type'] = df['house_type'].map({
        1: 0,       # "Kaccha"
        2: 1,       # "Semi Pucca"
        3: 2,       # "Pucca"
    })


    df['food_cook_location'] = df['food_cook_location'].map({
        1: 0,       # "In the house"
        2: 1,       # "In a separate building"
        3: 2,       # "Outdoors""
    })



    df['stove_type'] = df['stove_type'].map({
        1: 0,       # "Stove"
        2: 1,       # "Chullah"
        3: 2,       # "Open fire"
    })
    
    print("Done")

    return df

def save_corr_matrix_FAV_1_3(df):
    # Remove a specific row and column
    row_to_remove = 27  # Index of the row to remove
    column_to_remove = 'has_bpl'  # Name of the column to remove

    # Dropping the row and column
    df = df.drop(index=row_to_remove, columns=column_to_remove)    

    return df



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


    hh_df['caste_hh'] = hh_df['caste_hh'].replace({
        1: 1,  # "Scheduled caste" 
        2: 0,  # "Scheduled tribe" 
        3: 2,  # "Other backward class" 
        4: 3   # "None of them" 
    })

    hh_df['binary_caste_hh'] = hh_df['binary_caste_hh'].replace({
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


    # Select HHs with an eligible child to go to school
    hh_df['curr_member_eduyears'] = np.where(hh_df['hh_children_schoolage'] == 1, hh_df['curr_member_eduyears'], 0)
    hh_df['curr_member_edulevel'] = np.where(hh_df['hh_children_schoolage'] == 1, hh_df['curr_member_edulevel'], 0)
    # Take the Maximum Years of Child Education in a HH
    hh_df['curr_member_eduyears'] = hh_df.groupby('hh_id')['curr_member_eduyears'].transform(lambda x: x.max(skipna=True))
    # Take the Maximum Level of Child Education in a HH
    hh_df['curr_member_edulevel'] = hh_df.groupby('hh_id')['curr_member_edulevel'].transform(lambda x: x.max(skipna=True))


    return hh_df


def process_FAV_1_4(hh_df):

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


    hh_df['caste_hh'] = hh_df['caste_hh'].replace({
        1: 1,  # "Scheduled caste" -> 0
        2: 0,  # "Scheduled tribe" -> 0
        3: 2,  # "Other backward class" -> 0
        4: 3  # "None of them" -> 1
    })


    hh_df['hh_structure'] = hh_df['hh_structure'].replace({
        1: 0,       # "Nuclear"
        2: 1       # "Non-Nuclear"
    })

    hh_df['mother_alive'] = hh_df['mother_alive'].replace({
        0: 0,  # "No"
        1: 1,  # "Yes"
        8: np.nan,  # "Don't know"
    })


    hh_df['father_alive'] = hh_df['father_alive'].replace({
        0: 0,  # "No"
        1: 1,  # "Yes"
        8: np.nan,  # "Don't know"
    })


    hh_df['num_hh_toilet_share'] = hh_df['num_hh_toilet_share'].replace({
        95: 10,  #  10 or more households
    })


    hh_df['toilet_location'] = hh_df['toilet_location'].replace({
        1: 0,       # "In own dwelling"
        2: 1,       # "In own yard/plot"
        3: 2,       # "Elsewhere"
    })


    hh_df['toilet_facility_type'] = hh_df['toilet_facility_type'].replace({
        1:2,         # "Own toilet"
        2:1,         # "Community toilet"
        3:0          # "Shared toilet with other household"
    })


    hh_df['drainage_facility_type'] = hh_df['drainage_facility_type'].replace({
        1:3,         # "Closed drainage"
        2:2,         # "Open drainage"
        3:1,         # "Drain to soak pit"
        4:0          # "No drainage"
    })


    hh_df['dist_water'] = hh_df['dist_water'].replace({
        996: 0,  #  On premises
    })


    hh_df['water_source_location'] = hh_df['water_source_location'].replace({
        1: 2,       # "In own dwelling"
        2: 1,       # "In own yard/plot"
        3: 0,       # "Elsewhere"
    })    


    hh_df['house_type'] = hh_df['house_type'].replace({
        1: 0,       # "Kaccha"
        2: 1,       # "Semi Pucca"
        3: 2,       # "Pucca"
    })


    # hh_df['food_cook_location'] = hh_df['food_cook_location'].replace({
    #     1: 0,       # "In the house"
    #     2: 1,       # "In a separate building"
    #     3: 2,       # "Outdoors""
    # })


    hh_df['stove_type'] = hh_df['stove_type'].replace({
        3: 0,       # "Open fire"
        2: 1,       # "Chullah"
        1: 2,       # "Stove"
        
    })


    hh_df['treatment_facility_type'] = hh_df['treatment_facility_type'].replace({
        11: 0,      # "Public: Government / municipal hospital"
        12: 0,      # "Public: Government dispensary"
        13: 0,      # "Public: UHC / UHP / UFWC"
        14: 0,      # "Public: CHC / rural hospital / block PHC"
        15: 0,      # "Public: PHC / additional PHC"
        16: 0,      # "Public: Sub-centre"
        17: 0,      # "Public AYUSH: AYURVEDA"
        18: 0,      # "Public AYUSH: YOGA AND NATUROPATHY"
        19: 0,      # "Public AYUSH: UNANI"
        20: 0,      # "Public AYUSH: SIDDHA"
        21: 0,      # "Public AYUSH: HOMEOPATHY"
        22: 0,      # "Public AYUSH: SOWA RIGPA (TTM)"
        23: 0,      # "Public AYUSH: OTHER"
        24: 0,      # "Public: ANGANWADI/ICDS centre"
        25: 0,      # "Public: ASHA"
        26: 0,      # "Public: Government mobile clinic"
        27: 0,      # "Other public sector"
        31: 0,      # "NGO or trust hospital / clinic"
        41: 1,      # "Private hospital"
        42: 1,      # "Private doctor / clinic"
        43: 1,      # "Private paramedic"
        44: 1,      # "Private AYUSH: AYURVEDA"
        45: 1,      # "Private AYUSH: YOGA AND NATUROPATHY"
        46: 1,      # "Private AYUSH: UNANI"
        47: 1,      # "Private AYUSH: SIDDHA"
        48: 1,      # "Private AYUSH: HOMEOPATHY"
        49: 1,      # "Private AYUSH: SOWA RIGPA (TTM)"
        50: 1,      # "Private AYUSH: OTHER"
        51: 1,      # "Private: Traditional healer"
        52: 1,      # "Private: Pharmacy / drugstore"
        53: 1,      # "Private: DAI (TBA)"
        54: 1,      # "Other private health sector"
        61: np.nan,  #  "Shop"
        62: np.nan,  #  "Home treatment"
        96: np.nan,  #  "Other"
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



    hh_df['insurance_type'] = hh_df['insurance_type'].replace({
        4:0,  # "Rashtriya Swasthya Bima Yojana"
        5:1,  # "Community Health Insurance Programme"
        1:4,  # "Employees State Insurance Scheme"
        3:2,  # "State Health Insurance Scheme"
        2:3,  # "Central Government Health Scheme"
        6:5,  # "other health insurance through employer"
        7:6,  # "medical reimbersement from employer"
        8:7  # "other privately purchased commercial health insurance"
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


    #################################################################################
    # Create New Variables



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


    def get_num_children15_attending_school(df):
        # Get Ratio of Number of Children under 25 attending school in the Household

        df['is_child'] = df['age'] < 25  # Identify children under 25
        df['is_attending'] = df['curr_member_attending'] == 1  # Identify children attending school

        # Group by household and calculate the ratio
        ratio_df = df.groupby('hh_id').apply(
            lambda x: x['is_attending'].sum() / x['is_child'].sum() if x['is_child'].sum() > 0 else np.nan
        ).reset_index(name='ratio_children_attending')

        # Merge back to the original dataframe
        df = df.merge(ratio_df, on='hh_id', how='left')

        df = df.drop_duplicates(subset=['ind_id'])
        output =  df["ratio_children_attending"].values
        return output

        
    # Creating New Variables

    hh_df["vehicle_type"] = vehicle_type(hh_df)
            
    hh_df["television_type"] = hh_df.apply(television_type, axis=1)
    # hh_df = pd.concat([hh_df, pd.DataFrame({'television_type': hh_df.apply(television_type, axis=1)})], axis=1)


    hh_df["improved_hand_washing_agent"] = hh_df.apply(categorize_washing_agent, axis=1)

    hh_df["crowding"] = hh_df["hhsize"]/hh_df["num_room_sleeping"]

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

    hh_df["ratio_children_attending_school"] = get_num_children15_attending_school(hh_df)


    conditions = [
        (hh_df['food_cook_location'] == 2),  # Outdoors -> 0
        (hh_df['food_cook_location'] == 1),  # In separate building -> 1
        (hh_df['food_cook_location'] == 0) & (hh_df['kitchen_seproom'] == 0),  # In house & no separate room -> 2
        (hh_df['food_cook_location'] == 0) & (hh_df['kitchen_seproom'] == 1)   # In house & separate room -> 3
    ]

    values = [0, 1, 2, 3]
    # Create new column with combined values
    hh_df['new_food_cook_location'] = np.select(conditions, values, default=-1)
    hh_df['new_food_cook_location'].replace(-1, np.nan, inplace=True)


    # Assinging Variables to entire Household

    # These variables are calculated for children. Assigning these variables to all the members of household
    hh_df['stunting'] = hh_df.groupby('hh_id')['stunting'].transform(lambda x: x.max(skipna=True))
    hh_df['underweight'] = hh_df.groupby('hh_id')['underweight'].transform(lambda x: x.max(skipna=True))
    hh_df['wasting'] = hh_df.groupby('hh_id')['wasting'].transform(lambda x: x.max(skipna=True))

    hh_df['curr_member_eduyears'] = hh_df.groupby('hh_id')['curr_member_eduyears'].transform(lambda x: x.max(skipna=True))
    hh_df['curr_member_attending'] = hh_df.groupby('hh_id')['curr_member_attending'].transform(lambda x: x.max(skipna=True))
    hh_df['curr_member_eduyears'] = hh_df.groupby('hh_id')['curr_member_eduyears'].transform(lambda x: x.max(skipna=True))


    # These variable is calculated for mother. Assigning these variables to all the members of household
    hh_df['childu18_died_per_wom_5y'] = hh_df.groupby('hh_id')['childu18_died_per_wom_5y'].transform(lambda x: x.max(skipna=True))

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






#********************************************************************************
# 3: RUN
#********************************************************************************

def main():

    # ########################################################
    # # Version 1.1
    # ########################################################

    # print(f"Reading Files")
    # filename        = "FILTERED_HOUSEHOLD_RECODE_PROCESSED_DATA.csv"
    # df              = read_processed_csv_file(filename)

    # # filename        = "FILTERED_HOUSEHOLD_RECODE_DATA.dta"
    # # df              = read_raw_stata_file(filename)

    # info_sheetName  = "Filtered"
    # info_df         = read_info_file(info_sheetName)
    # print(f"Done\n\n")


    # print(f"Processing Raw Data")
    # # Process Data
    # df = process_data(df)
    # save_processed_df(df, filename)

    # # Select variables specified in the info dataframe only
    # # df = df.loc[:, info_df.VariableName]
    # df = df[info_df.VariableName]
    # print(f"Done\n\n")

    # print("Running Quality Checks\n\n")
    # print("Checking Number of Labels. Mismatched Labels:")
    # mismatched_df = validate_categorical_labels(df, info_df)
    # if len(mismatched_df)>0:
    #     print(mismatched_df)
    # else:
    #     print("No mismatched labels. QC Passed\n\n")    

    # print("Checking if all correlation types are covered and whether there are multiple conditions met by a variable pair")
    # check_correlation_types(info_df)
    # print('\n\n')

    # print("Check if there are pairs of variables in a DataFrame that have no intersecting values.")
    # non_intersecting_pairs = find_non_intersecting_pairs(df, info_df)
    # if len(non_intersecting_pairs)>0:
    #     print(non_intersecting_pairs)
    # else:
    #     print("No such pair found. QC passed")


    ########################################################
    # Version 1.2
    ########################################################

    # print(f"Reading Files")

    # filename        = "PROCESSED_FAV_1_1.csv"
    # df              = read_processed_csv_file(filename)

    # info_sheetName  = "Version1.2"
    # info_df         = read_info_file(info_sheetName)

    # df              = process_data_v1_2(df)

    # import pdb; pdb.set_trace()

    # # df       = df[info_df.VariableName]
    # filename = "PROCESSED_FAV_1_2.csv"
    # filepath = path_in + filename
    # df.to_csv(filepath, index=False)

    # # check_correlation_types(info_df)

    # print(f"Saved File at {filepath} \n\n")

    ########################################################
    # Version 1.3: Validation of FA using BPL
    ########################################################

    '''
    The only change is to remove "has_bpl". Can be done by using the
    Sheet: Version1.3 of the "Variables.xlsx" datafile.
    '''

    ########################################################
    # Version 1.3.1: Comparing States
    ########################################################

    # print(f"Reading Files")

    # filename        = "PROCESSED_FAV_1_2.csv"
    # df              = read_processed_csv_file(filename)
    # df              = process_data_v1_3_1(df)
    # print(f"Done")

    ########################################################
    # Version 1.3.2 Comparing Area Type: Rural vs Urban
    ########################################################

    # print(f"Reading Files")
    # filename        = "PROCESSED_FAV_1_2.csv"
    # df              = read_processed_csv_file(filename)
    # print(f"Done")
    # process_data_v1_3_2(df)
    

    ########################################################
    # Normalise data and store
    ########################################################

    # Folder where normalised data is stored
    # # Version 1.2, 1.3
    # normalised_data_path = path_in + "normalised/"
    # os.makedirs(normalised_data_path, exist_ok=True)
    # print(f"Reading Files...")
    # filename = "PROCESSED_FAV_1_2.csv"
    # df       = pd.read_csv(path_in + filename)
    # info_sheetName  = "Version1.2"
    # info_df         = read_info_file(info_sheetName)
    # print(f"Done")
    # print(f"Normalising...")
    # norm_df = utils.normalize_origdata(df, info_df)
    # print(f"Done")
    # savepath = normalised_data_path + filename
    # norm_df.to_csv(savepath,index=False)

    
    ########################################################
    # Version 1.4 Revised Variables
    ########################################################

    # household_ques_filename = "HOUSEHOLD_RECODE_DATA_FAV_2_0.dta"

    # print(f"Reading Files")
    # hh_df     = read_raw_stata_file(household_ques_filename)
    # print(f"Done")
    # hh_df = process_FAV_1_4(hh_df)

    # min_age = 15
    # max_age = 49

    # hh_df = hh_df[(hh_df['age'] >= min_age) & (hh_df['age'] <= max_age)]

    # filename = "PROCESSED_FAV_1_4.csv"
    # filepath = path_in + filename
    # hh_df.to_csv(filepath, index=False)
    # print("Save Data to CSV File")


    # normalised_data_path = path_in + "normalised/"
    # os.makedirs(normalised_data_path, exist_ok=True)
    # print(f"Reading Files...")
    # filename = "PROCESSED_FAV_1_4.csv"
    # df       = pd.read_csv(path_in + filename)
    # info_sheetName  = "Version1.4"
    # info_df         = read_info_file(info_sheetName)
    # print(f"Done")
    # print(f"Normalising...")
    # norm_df = utils.normalize_origdata(df, info_df)
    # print(f"Done")
    # savepath = normalised_data_path + filename
    # norm_df.to_csv(savepath,index=False)
    # print("Save Normalised File")


    ########################################################
    # Version 3.0
    ########################################################

    
    Version_Name = "FAV_3_0/"
    # household_ques_filename = "HOUSEHOLD_RECODE_DATA_FAV_3_0.dta"

    # print(f"Reading Files")
    # hh_df     = pd.read_stata(path_in + Version_Name + household_ques_filename, convert_categoricals=False)
    # print(f"Done\n")
    # hh_df = process_FAV_3(hh_df)

    # filename = "PROCESSED_FAV_3_0.csv"
    # filepath = path_in + filename
    # hh_df.to_csv(filepath, index=False)
    # print("Save Data to CSV File")


    filename = "PROCESSED_FAV_3_0.csv"
    filepath = path_in + filename
    hh_df = pd.read_csv(filepath)

    # Normalise
    min_age = 18
    max_age = 49
    filt_df = hh_df[(hh_df['age'] >= min_age) & (hh_df['age'] <= max_age)]


    normalised_data_path = path_in + Version_Name + "normalised/"
    os.makedirs(normalised_data_path, exist_ok=True)
    print(f"Reading Files...")
    filename = "PROCESSED_FAV_3_0.csv"
    df       = pd.read_csv(path_in + filename)
    info_sheetName  = "Version3.0"
    info_df         = read_info_file(info_sheetName)
    print(f"Done")
    print(f"Normalising...")
    norm_df = utils.normalize_origdata(df, info_df)
    print(f"Done")
    savepath = normalised_data_path + filename
    norm_df.to_csv(savepath,index=False)
    print("Save Normalised File")





    pass


main()






# corr_filename     = 'python_correlation_matrix_FAV_1_2.csv'
# corr_matrix_path = "OUTPUT/correlation_matrices/"
# corr_filepath = corr_matrix_path + corr_filename
# corr_df       = pd.read_csv(corr_filepath)


# corr_df_FAV_1_2_1 = save_corr_matrix_FAV_1_2_1(corr_df)
# corr_filename     = 'python_correlation_matrix_FAV_1_2_1.csv'
# corr_matrix_path = "OUTPUT/correlation_matrices/"
# corr_filepath = corr_matrix_path + corr_filename
# corr_df_FAV_1_2_1.to_csv(corr_filepath, index=False)














