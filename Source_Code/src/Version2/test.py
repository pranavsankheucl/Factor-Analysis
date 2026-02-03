
test_df = df[["high_bp", "bp_meds", "gluc_level", "high_gluc", "high_gluc_meds", "freq_milk_curd", "freq_pulses", "freq_green_veggies", "freq_fruits", "freq_fried_food", "freq_aerated_drinks", "freq_non_veg"]]



test_df = df[["num_children_ever_born", "num_sons_home", "num_daughters_home", "num_sons_nothome", "num_daughters_nothome", "num_sons_dead", "num_daugters_dead", "ideal_num_child", "ratio_ideal_num_boysgirls"]]
test_df.corr()

df["kitchen_seproom"].value_counts()
df["food_cook_location"].value_counts()
df["has_bpl"]


test_df = df[["curr_member_attending", "curr_member_edulevel"]]

test_df = df[df['area']==0]

test_df = df[df['has_bpl'] == 1]
test_df['water_treatment'].value_counts()/df['water_treatment'].value_counts()

test_df_1 = df[df['has_bpl'] == 1]
test_df_2 = df[df['has_bpl'] == 0]


test_df_1['food_cook_location'].value_counts()/test_df['food_cook_location'].value_counts()

test_df = df[["high_bp", "bp_meds", "high_gluc", "high_gluc_meds"]]

corr_df.loc[["mosq_net", "mosq_net_use", "num_mosq_net", "num_ch_mosq_net"], ["mosq_net", "mosq_net_use", "num_mosq_net", "num_ch_mosq_net"]]
test_df['food_cook_location'].value_counts()

df["has_bpl"]

 





