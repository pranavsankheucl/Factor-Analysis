import pandas as pd
import numpy as np
from datetime import datetime
import os
from itertools import combinations
import time


# Global paths
path_in = "../../DATA/India-DHS-2019-21/processed_data/"   # folder path



# def process_FAV_2_0(hh_df, women_df, men_df):
#     print(f"Processing Data According to protocol of Factor Analysis Version: 2.0")

#     ####################################################################################################
#     ####################################################################################################
#     # Household Questionnaire
#     ####################################################################################################
#     ####################################################################################################
#     # Recoding Variables

def read_raw_stata_file(filename):
    df = pd.read_stata(path_in + filename,convert_categoricals=False)
    return df


def read_info_file(sheetName): 
    filepath      = path_in + "VariablesUsed.xlsx"
    df            = pd.read_excel(filepath, sheet_name=sheetName, engine='openpyxl')
    return df


household_ques_filename = "HOUSEHOLD_RECODE_DATA_FAV_2_0.dta"
women_ques_filename     = "WOMEN_RECODE_DATA_FAV_2_0.dta"
men_ques_filename       = "MEN_RECODE_DATA_FAV_2_0.dta"

print(f"Reading Files")
hh_df     = read_raw_stata_file(household_ques_filename)
women_df  = read_raw_stata_file(women_ques_filename)
men_df    = read_raw_stata_file(men_ques_filename)
print(f"Done")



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


hh_df['toilet_location'] = hh_df['toilet_location'].replace({
    1: 0,       # "In own dwelling"
    2: 1,       # "In own yard/plot"
    3: 2,       # "Elsewhere"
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
    2:1,         # "Open drainage"
    3:2,         # "Drain to soak pit"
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


hh_df['food_cook_location'] = hh_df['food_cook_location'].replace({
    1: 0,       # "In the house"
    2: 1,       # "In a separate building"
    3: 2,       # "Outdoors""
})


hh_df['stove_type'] = hh_df['stove_type'].replace({
    3: 0,       # "Open fire"
    2: 1,       # "Chullah"
    1: 2,       # "Stove"
    
})



hh_df['kitchen_disposal'] = hh_df['kitchen_disposal'].replace({
    1: 0,  # "let out into drain/sewer"
    2: 1,  # "open drain"
    3: 4,  # "closed drain"
    4: 2,  # "reuse for garden or farming"
    5: 3,  # "reuse for other domestic purposes"
    6: 5,  # "manual collection"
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


hh_df['water_treatment'] = hh_df['water_treatment'].replace({
    1:0,  # "Let it stand and settle"
    2:1,  # "Strain through a cloth"
    3:2,  # "Use alum"
    7:3,  # "Solar disinfection"
    4:4,  # "Add bleach/chlorine"
    5:5,  # "Boil"
    6:6,  # "Use water filter"
    8:7   # "Electronic purifier"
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


hh_df["hand_washing_agent"] = hh_df.apply(categorize_washing_agent, axis=1)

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






####################################################################################################
####################################################################################################
# Women Questionnaire
####################################################################################################
####################################################################################################



women_df['years_residence'] = women_df['years_residence'].replace({
     95:60,   #"Always resided"
     96:0,   #"Always visitor"
})


women_df['literacy'] = women_df['literacy'].replace({
     3:np.nan,  # "No card with required language"
     4:np.nan   # "Blind/visually impaired"
})

test_df = women_df['literacy'].replace({
     3:np.nan,  # "No card with required language"
     4:np.nan   # "Blind/visually impaired"
})



women_df['used_contraception'] = women_df['used_contraception'].replace({
    2:1 # "Yes, used in calendar"
})
 

women_df['residing_with_partner'] = women_df['residing_with_partner'].replace({
    1:1, # "Living with her"
    2:0  # "Staying elsewhere"
})

women_df['num_unions'] = women_df['num_unions'].replace({
     1:0,  # "Once"
     2:1   # "More than once"
})


women_df['ideal_num_child'] = women_df['ideal_num_child'].replace({
     96:np.nan,  # "Non-numeric response"
     98:np.nan   # "Don't know"
})


women_df['ideal_num_boys'] = women_df['ideal_num_boys'].replace({
     96:np.nan,  # "Non-numeric response"
     98:np.nan   # "Don't know"
})

women_df['ideal_num_girls'] = women_df['ideal_num_girls'].replace({
     96:np.nan,  # "Non-numeric response"
     98:np.nan   # "Don't know"
})

women_df["ratio_ideal_num_boysgirls"] = women_df['ideal_num_boys']/women_df['ideal_num_girls']
women_df["ratio_ideal_num_boysgirls"] = women_df["ratio_ideal_num_boysgirls"].replace({ np.inf:10})


women_df["num_ch_dead"]          = women_df["num_sons_dead"] + women_df["num_daugters_dead"]
women_df["ratio_num_ch_dead"]    =  women_df["num_ch_dead"]/women_df["num_children_ever_born"]
women_df["ratio_num_ch_home"]    =  (women_df["num_sons_home"] + women_df["num_daughters_home"])/(women_df["num_children_ever_born"] - women_df["num_ch_dead"])
women_df["ratio_num_ch_nothome"] =  (women_df["num_sons_nothome"] + women_df["num_daughters_nothome"])/(women_df["num_children_ever_born"] - women_df["num_ch_dead"])


women_df['respondent_occupuation'] = women_df['respondent_occupuation'].replace({
     0:0,       # "Not working"
     1:7,       # "Professional / technical / managerial"
     3:6,       # "Clerical"
     4:5,       # "Sales"
     5:3,       # "Services / household and domestic"
     6:2,       # "Agricultural"
     7:4,       # "Skilled and unskilled manual"
     9:1,       # "Other"
    98:np.nan   # "Don't know"
})

women_df = women_df.rename(columns={'respondent_occupuation': 'occupation'})

women_df['respondent_work_type'] = women_df['respondent_work_type'].replace({
    3:0,  # "Occasional"
    2:1,  # "Seasonal"
    1:2   # "All year"
})


women_df['respondent_earnings_type'] = women_df['respondent_earnings_type'].replace({
    0:0, # "Not paid"
    3:1, # "In-kind only"
    2:2, # "Cash and in-kind"
    1:3  # "Cash only"
})


women_df['freq_milk_curd'] = women_df['freq_milk_curd'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_pulses'] = women_df['freq_pulses'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_green_veggies'] = women_df['freq_green_veggies'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_fruits'] = women_df['freq_fruits'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_fish'] = women_df['freq_fish'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_eggs'] = women_df['freq_eggs'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_chicken_meat'] = women_df['freq_chicken_meat'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_fried_food'] = women_df['freq_fried_food'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df['freq_aerated_drinks'] = women_df['freq_aerated_drinks'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

women_df["freq_non_veg"] = women_df[["freq_eggs", "freq_fish", "freq_chicken_meat"]].max(axis=1)
women_df["freq_veggies"] = women_df[["freq_pulses", "freq_green_veggies"]].max(axis=1)
####################################################################################################
####################################################################################################
# Women Questionnaire
####################################################################################################
####################################################################################################





men_df['years_residence'] = men_df['years_residence'].replace({
     95:60,   # "Always resided"
     96:0,    # "Always visitor"
})


men_df['literacy'] = men_df['literacy'].replace({
     3:np.nan,  # "No card with required language"
     4:np.nan   # "Blind/visually impaired"
})


men_df['residing_with_partner'] = men_df['residing_with_partner'].replace({
    1:1, # "Living with her"
    2:0  # "Staying elsewhere"
})

men_df['num_unions'] = men_df['num_unions'].replace({
     1:0,  # "Once"
     2:1   # "More than once"
})

men_df['ideal_num_child'] = men_df['ideal_num_child'].replace({
     96:np.nan,  # "Non-numeric response"
     98:np.nan   # "Don't know"
})


men_df['ideal_num_boys'] = men_df['ideal_num_boys'].replace({
     96:np.nan,  # "Non-numeric response"
     98:np.nan   # "Don't know"
})

men_df['ideal_num_girls'] = men_df['ideal_num_girls'].replace({
     96:np.nan,  # "Non-numeric response"
     98:np.nan   # "Don't know"
})

men_df["ratio_ideal_num_boysgirls"] = men_df['ideal_num_boys']/men_df['ideal_num_girls']
men_df["ratio_ideal_num_boysgirls"] = men_df["ratio_ideal_num_boysgirls"].replace({ np.inf:10})


men_df["num_ch_dead"]          =  men_df["num_sons_dead"] + men_df["num_daugters_dead"]
men_df["ratio_num_ch_dead"]    =  men_df["num_ch_dead"]/men_df["num_children_ever_born"]
men_df["ratio_num_ch_home"]    =  (men_df["num_sons_home"] + men_df["num_daughters_home"])/(men_df["num_children_ever_born"] - men_df["num_ch_dead"])
men_df["ratio_num_ch_nothome"] =  (men_df["num_sons_nothome"] + men_df["num_daughters_nothome"])/(men_df["num_children_ever_born"] - men_df["num_ch_dead"])


men_df['respondent_occupuation'] = men_df['respondent_occupuation'].replace({
     0:0,       # "Not working"
     1:7,       # "Professional / technical / managerial"
     3:6,       # "Clerical"
     4:5,       # "Sales"
     5:3,       # "Services / household and domestic"
     6:2,       # "Agricultural"
     7:4,       # "Skilled and unskilled manual"
     9:1,       # "Other"
    98:np.nan   # "Don't know"
})

men_df = men_df.rename(columns={'respondent_occupuation': 'occupation'})

men_df['respondent_work_type'] = men_df['respondent_work_type'].replace({
    3:0,  # "Occasional"
    2:1,  # "Seasonal"
    1:2   # "All year"
})


men_df['respondent_earnings_type'] = men_df['respondent_earnings_type'].replace({
    0:0, # "Not paid"
    3:1, # "In-kind only"
    2:2, # "Cash and in-kind"
    1:3  # "Cash only"
})


men_df['freq_milk_curd'] = men_df['freq_milk_curd'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_pulses'] = men_df['freq_pulses'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_green_veggies'] = men_df['freq_green_veggies'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_fruits'] = men_df['freq_fruits'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_eggs'] = men_df['freq_eggs'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_fish'] = men_df['freq_fish'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})


men_df['freq_chicken_meat'] = men_df['freq_chicken_meat'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_fried_food'] = men_df['freq_fried_food'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df['freq_aerated_drinks'] = men_df['freq_aerated_drinks'].replace({
     0:0, # "Never"
     1:3, # "Daily"
     2:2, # "Weekly"
     3:1  # "Occasionally"
})

men_df["freq_non_veg"] = men_df[["freq_eggs", "freq_fish", "freq_chicken_meat"]].max(axis=1)
men_df["freq_veggies"] = men_df[["freq_pulses", "freq_green_veggies"]].max(axis=1)


def merge_women_df(hh_df, women_df):

    # Create columns of variables of women_df to use to create data for men. Converting these from individual variables to partner variables (variables shared between partners)
    shared_columns = ["num_children_ever_born",
                      "num_ch_dead",
                      "ratio_num_ch_dead",
                      "ratio_num_ch_home",
                      "ratio_num_ch_nothome",
                      "ideal_num_child",
                      "ideal_num_boys",
                      "ideal_num_girls",
                      "ratio_ideal_num_boysgirls",
                      "freq_milk_curd",
                      "freq_pulses",
                      "freq_green_veggies",
                      "freq_fruits",
                      "freq_eggs",
                      "freq_fish",
                      "freq_chicken_meat",
                      "freq_fried_food",
                      "freq_aerated_drinks",
                      "freq_non_veg",
                      "freq_veggies"]


    duplicate_women_df = women_df[['hh_id', 'partner_lineNo'] + shared_columns]
    duplicate_women_df = duplicate_women_df.rename(columns={'partner_lineNo': 'lineNo'})
    updated_hh = hh_df.merge(duplicate_women_df[['hh_id', 'lineNo'] + shared_columns], on=["hh_id", "lineNo"], how="left")

    updated_hh = updated_hh.merge(women_df[['hh_id', 'lineNo'] + shared_columns], on=["hh_id", "lineNo"], how="left", suffixes=("", "_df2"))
    # Replace NaN values in 'num_sons_home' from df1 with values from df2
    for column in shared_columns:
        updated_hh[column] = updated_hh[column].fillna(updated_hh[column + "_df2"])
        updated_hh.drop(columns=column + "_df2", inplace=True)

            
    return updated_hh

def drop_shared_columns(df):

    shared_columns = ["num_children_ever_born",
                      "num_ch_dead",
                      "ratio_num_ch_dead",
                      "ratio_num_ch_home",
                      "ratio_num_ch_nothome",
                      "ideal_num_child",
                      "ideal_num_boys",
                      "ideal_num_girls",
                      "ratio_ideal_num_boysgirls",
                      "freq_milk_curd",
                      "freq_pulses",
                      "freq_green_veggies",
                      "freq_fruits",
                      "freq_eggs",
                      "freq_fish",
                      "freq_chicken_meat",
                      "freq_fried_food",
                      "freq_aerated_drinks",
                      "freq_non_veg",
                      "freq_veggies"]

    for column in shared_columns:
        df.drop(columns=column + "_df2", inplace=True)            


################################################
# FAV Version 2
################################################

# Select individuals with age 15 to 49
# Women questionnaire has the above age range by design
min_age = 15
max_age = 49

hh_df_fav_2 = hh_df[(hh_df['age'] >= min_age) & (hh_df['age'] <= max_age)]
men_df = men_df[(men_df['respondent_age'] >= min_age) & (men_df['respondent_age'] <= max_age)]

# Merge dataframes of Household Dataframe with Women Dataframe
hh_df_fav_2 = merge_women_df(hh_df_fav_2, women_df)

# Select variables specified for Version 2.1
# info_sheetName  = "Version2.1"
# info_df         = read_info_file(info_sheetName)
# hh_df_fav_2_1 = hh_df_fav_2_1[info_df.VariableName.to_list()]



columns_for_FAV_2_2 = [ "ind_id",
                        "years_residence",
                        "literacy",
                        "freq_reading",
                        "freq_radio",
                        "freq_tele",
                        "away_month",
                        "cinema_attendance",
                        "has_own_mobile",
                        "mobile_use_finTx",
                        "ever_used_internet",
                        "num_unions",
                        "residing_with_partner",
                        "respondent_curr_working",
                        "occupation",
                        "respondent_work_type",
                        "respondent_earnings_type",
                        "HH_state_module",
                        ]

combined_women_men_df = pd.concat([women_df[columns_for_FAV_2_2], men_df[columns_for_FAV_2_2]], ignore_index=True)

hh_df_fav_2 = hh_df_fav_2.merge(combined_women_men_df, on=['ind_id'], how='left')
test_df = hh_df_fav_2.merge(combined_women_men_df, on=['ind_id'], how='left')
# Save Processed DF
filename = "PROCESSED_FAV_2.csv"
hh_df_fav_2.to_csv(path_in + filename, index=False)











# test_df = pd.DataFrame()
# test_df["columns"] = df.columns.values
# test_df["no-null"] = df.count().values
# test_df["num_uniq"] = df.nunique().values
# test_df["max"] = df.max().values
# test_df["min"] = df.min().values





################################################
# FAV Version 2.2
################################################


# Select individuals with age 15 to 49
# min_age = 15
# max_age = 49
# hh_df_fav_2_2 = hh_df[(hh_df['age'] >= min_age) & (hh_df['age'] <= max_age)]

# # Select HHs with selected for state module
# women_df = women_df[women_df["HH_state_module"] == 1]



# women_df = drop_shared_columns(women_df)
# men_df   = drop_shared_columns(men_df)

# hh_df = hh_df.merge(women_df, on=["ind_id"], how="left", suffixes=("", "_df2"))
# hh_df = hh_df.merge(men_df, on=["ind_id"], how="left", suffixes=("", "_df2"))























