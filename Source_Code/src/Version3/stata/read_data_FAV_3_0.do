********************************************************************************

/*

This code is based on the stata file provided by the Oxford Poverty and Human
Development Initiative (OPHI), University of Oxford. 

Global Multidimensional Poverty Index 2023 - India DHS 2019-2021 [STATA do-file]. 
Available from OPHI website: http://ophi.org.uk/  

Pranav Sankhe, Oct 2024
For further queries, contact: pranav.sankhe.22@ucl.ac.uk
*/
********************************************************************************

clear all 
set more off
set maxvar 10000


global path_in "../../../DATA/India-DHS-2019-21" 	      // folder path
global path_out "cdta"
global path_ado "ado"


********************************************************************************
*** Step 1: Data preparation 
********************************************************************************

// Read the household data file
use "$path_in/IAPR7EDT/IAPR7EFL.DTA", clear 


	
********************************************************************************
**# Step 1.1 ID VARIABLES
********************************************************************************

/*
hvidx    "Line number"
hv000    "Country code and phase"
hv001    "Cluster number"
hv002    "Household number"
hv003    "Respondent's line number (answering Household questionnaire)"
v004     "Ultimate area unit"
hv005    "Household sample weight (6 decimals)"
*/


// gen double hh_id = v001*10000 + v002 
// format hh_id %20.0g
// label var hh_id "household id"
//
//
//
// gen double ind_id = v001*1000000 + v002*100 + v003 
// format ind_id %20.0g
// label var ind_id "individual id"


clonevar lineNo = hvidx // Line Number

gen double hh_id = hv001*10000 + hv002 
format hh_id %20.0g
label var hh_id "household id"



gen double ind_id = hv001*1000000 + hv002*100 + hvidx 
format ind_id %20.0g
label var ind_id "individual id"



sort hh_id ind_id


bys hh_id: gen id = _n
count if id==1


// Household Selected for Men Questionnaire
clonevar male_interview_hh = hv027
//             Tabulation: Freq.   Numeric  Label 
//
//                     2,417,977         0  not selected 
//
//                       425,940         1  men's survey 


// Household selected for Domestic Violence module
clonevar dv_module_hh = hv044
// Note: All HHs are selected for dv module
//             Tabulation: Freq.   Numeric  Label
//                     2,843,917         1  household selected


// Translator used for interview
clonevar translator_used = hv046

// Line number of head of household
clonevar hh_head_lineno = hv218

clonevar elig_female_interview = hv117  // "Eligibility for female interview"
clonevar elig_male_interview = hv118    // "Eligibility for male interview"


drop if hv102!=1 
	/* India DHS 2019-21: 48,023 (1.69%) individuals who were 
	non-usual residents were dropped from the sample. */


********************************************************************************
**# Step 1.1 DEMOGRAPHIC VARIABLES
********************************************************************************


//AGE
// codebook hv105, tab (999)
clonevar age = hv105
replace age = . if age>=98
lab var age "age of hh member"


//SEX
// codebook hv104 											 // sex
clonevar sex = hv104 
replace sex = . if hv104==3
	/* note: the category transgender is very small in number, to allow for
	   meaningful analysis. Hence, we recoded this category as missing gender 
	   information. */


// HOUSEHOLD SIZE	   
gen member = 1 										
bys hh_id: egen hhsize = sum(member)
lab var hhsize "household size"
// ta hhsize, m
drop member



//MARITAL STATUS
recode hv115 (0=1 "never married")(1=2 "currently married") ///
(3=3 "widowed")(4=4 "divorced")(5=5 "not living together")(8=.), gen (marital)	
lab var marital "marital status of household member"
// ta hv115 marital, m

clonevar ever_married = hv116    // "Currently, formerly, never married"


// RELIGION OF THE HOUSEHOLD HEAD
recode sh47 (1=1 "Hindu") (2=2 "Muslim") (3=3 "Christian") ///
(4/96=4 "Other"), gen (religion_hh)
lab var religion_hh "religion of hh head"



//CASTE OF THE HOUSEHOLD HEAD
// desc sh49											
// codebook sh49, tab (99)
clonevar caste_hh = sh49
replace caste_hh  = . if sh49==8
lab var caste_hh "caste of hh head"
// ta sh49 caste_hh,m
// ta caste_hh,m	
//'other' incl those who reported do not know which caste/tribe & no caste. 



// AREA: URBAN-RURAL
// codebook hv025											
recode hv025 (1=1 "urban") (2=0 "rural"), gen (area)			
lab var area "area: urban-rural"
// ta hv025 area, m



// STATE OF THE HOUSEHOLD
decode hv024, gen(temp)
replace temp =  proper(temp)
encode temp, gen(region)
drop temp
lab var region "region for subnational decomposition"
lab def lab_reg ///
1  "Andaman & Nicobar Islands" 2  "Andhra Pradesh" ///
3  "Arunachal Pradesh" 4  "Assam" 5  "Bihar" 6  "Chandigarh" ///
7  "Chhattisgarh" 8  "Dadra & Nagar Haveli and Daman & Diu" ///
9  "Goa" 10 "Gujarat" 11 "Haryana" 12 "Himachal Pradesh" ///
13 "Jammu & Kashmir" 14 "Jharkhand" 15 "Karnataka" 16 "Kerala" ///
17 "Ladakh" 18 "Lakshadweep" 19 "Madhya Pradesh" 20 "Maharashtra" ///
21 "Manipur" 22 "Meghalaya" 23 "Mizoram" 24 "Nagaland" 25 "Delhi" ///
26 "Odisha" 27 "Puducherry" 28 "Punjab" 29 "Rajasthan" 30 "Sikkim" ///
31 "Tamil Nadu" 32 "Telangana" 33 "Tripura" 34 "Uttar Pradesh" ///
35 "Uttarakhand" 36 "West Bengal"  
lab val region lab_reg



// Cluster altitude in meters
clonevar cluster_altitude = hv040
replace cluster_altitude = . if hv040==9999


/*
Changes over time:
1) Chandigarh does not exist in 2005-06 survey, but exist in the 2015-16 & 
2019-21 survey data. We merged Chandigarh into Punjab in the later survey 
years, so it is comparable to the 2005-06 survey.   

2) Telangana does not exist in 2005-06 survey, but exist in the 2015-16 & 
2019-21 survey data. We merged Telangana into Andhra Pradesh in the later 
survey years, so it is comparable to the 2005-06 survey.

3) Ladakh was established as a union territory of India on 31 October 2019, 
following the passage of the Jammu and Kashmir Reorganisation Act. Prior to 
that, it was part of the Jammu and Kashmir state. We merged Ladakh into Jammu 
and Kashmir in the 2019-21 survey data, so it is comparable to the 2005-06 
and 2015-16 surveys.

4) We also have 5 Union Territories where these areas were not sampled in 2005-06 
but sampled in 2015-16 and 2019-21. These were dropped in 2015-16 & 2019-21, 
so it is comparable to 2005-06.   
*/

  
recode region (1 8 18 27 =.) (2 32=2 "Andhra Pradesh") /// 
(3=3 "Arunachal Pradesh") (4=4 "Assam") (5=5 "Bihar") (7=7 "Chhattisgarh") ///
(9=10 "Goa") (10=11 "Gujarat") (11=12 "Haryana") (12=13 "Himachal Pradesh") ///
(13 17=14 "Jammu & Kashmir") (14=15 "Jharkhand") (15=16 "Karnataka") ///
(16=17 "Kerala") (19=19 "Madhya Pradesh") (20=20 "Maharashtra") ///
(21=21 "Manipur") (22=22 "Meghalaya") (23=23 "Mizoram") (24=24 "Nagaland") ///
(25=25 "Delhi") (26=26 "Odisha") (6 28=28 "Punjab") (29=29 "Rajasthan") ///
(30=30 "Sikkim")(31=31 "Tamil Nadu")(33=32 "Tripura")(34=33 "Uttar Pradesh") ///
(35=34 "Uttarakhand") (36=35 "West Bengal"), gen(region_01) 
lab var region_01 "COT: Region for subnational decomposition"




// DISTRICT OF THE HOUSEHOLD
clonevar district = shdist  				// 707 districts (p.2)
lab var district "district"




// RELATIONSHIP TO THE HEAD OF THE HOUSEHOLD
recode hv101 (1=1 "head")(2=2 "spouse")(3 11=3 "child") ///
(4/10 15/16=4 "extended family")(12=5 "not related")(17=6 "maid") (98=.), ///
gen (relationship_to_HH_Head)
lab var relationship_to_HH_Head "relationship to the head of hh"
 


// NUMBER OF CHILDREN UNDER FIVE
// codebook hv014
clonevar num_children_under_5 = hv014
lab var num_children_under_5 "Number of Children under Five"


// NUMBER OF CHILDREN UNDER Fifteen
// codebook hv014
gen child_age = (age>=0 & age<=15)
gen temp = 1 if child_age==1
bys hh_id: egen num_children_under_15 = sum(temp)
drop temp
lab var num_children_under_15 "Number of Children under Fifteen"


// SEX OF HOUSEHOLD HEAD
clonevar hh_head_sex = hv219 
replace hh_head_sex = . if hv219==3
lab var hh_head_sex "sex of household head"



bys	hh_id: egen missing_hhead = min(relation) 	 		// headship
ta missing_hhead,m 
gen household_head=.
replace household_head=1 if relation==1 & sex==1 
replace household_head=2 if relation==1 & sex==2
bys hh_id: egen headship = sum(household_head)
replace headship = 1 if (missing_hhead==2 & sex==1)
replace headship = 2 if (missing_hhead==2 & sex==2)
replace headship = . if missing_hhead>2
lab def head 1"male-headed" 2"female-headed"
lab val headship head
lab var headship "household headship"
ta headship, m
replace headship=. if headship==0
	/* 55 individuals living across 15 household have reported their gender
	identity as transgender. This means, these households will have missing 
	value for the headship variable. */




// AGE OF THE HOUSEHOLD HEAD
clonevar hh_head_age = hv220 
replace hh_head_age = . if hh_head_age>=98
lab var hh_head_age "age of hh head"


// Relationship Structure in the household
clonevar rel_struct = hv217


// Number of deaths in the household since 2011
clonevar num_deaths_hh = sh88

// Household structure. Nuclear vs joint
clonevar hh_structure = shstruc


clonevar mother_alive = hv111   // "Mother alive"
replace mother_alive = . if hv111 == 8
clonevar father_alive = hv113   // "Father alive"
replace father_alive = . if hv113 == 8

********************************************************************************
**# Step 1.2 INFRASTRUCTURE VARIABLES
********************************************************************************

**** ELECTRICITY ****
clonevar elct = hv206


**** SANITATION ****
clonevar toilet_location     = hv238a // Location of toilet facility

// TYPE OF TOILET
// clonevar toilet_type         = hv205  
// replace toilet_type  = . if hv205==96 // don't know
recode hv205 (11/13 15/22 41 = 1 "yes") ///
(14 23 31 42/96 = 0 "no") (99=.), gen(has_toilet)


clonevar toilet_sharing      = hv225  // Does the household share toilet facilities with others

clonevar num_hh_toilet_share = hv238  // Number of households sharing toilet
replace num_hh_toilet_share  = . if hv238==98 // don't know

// Seems like a Question asked to select households
clonevar toilet_accessibility   = sh44  // Do member of your household have access to a toilet facility?
clonevar toilet_facility_type   = sh45  // What kind of toilet facility do members of your household have access to?
clonevar drainage_facility_type = sh46  // What type of drainage facility does this household have?



**** WATER ****

// SOURCE OF WATER
// clonevar water_source          = hv201 // Source of Water
// replace water_source  = . if hv201==96 // don't know
recode hv201 (11/31 41 51/92 = 1 "yes") ///
(32 42 43 96 = 0 "no") (99=.), gen(water_source)
lab var water_source "improved main source of drinking water"



clonevar dist_water            = hv204 // Time to nearest water source
replace dist_water = . if dist_water == 998  // Don't know


clonevar water_source_location = hv235 // Location of source for water

clonevar water_fetcher         = hv236 // Who fetches the water
replace water_fetcher = . if water_fetcher == 6

clonevar water_availability    = sh37b // In the past two weeks, was the water from this source not available for at least
replace water_availability = . if sh37b == 8 // Don't know


**** HOUSING ****
// clonevar improved_floorx_source = hv213   // Main floor material
// replace improved_floor_source = . if hv213 == 96
//
// clonevar improved_wall_source  = hv214   // Main wall material
// replace improved_wall_source = . if hv214 == 96
//
// clonevar improved_roof_source  = hv215   // Main roof material
// replace improved_roof_source = . if hv215 == 96

// improved = rudimentary & finished floor 
recode hv213 (21/36 = 1 "yes") (11/13 96 = 0 "no") (99=.), gen(improved_floor_source)
// lab var improved_floor_source "hh has improved floor"
// ta hv213 improved_floor_source, m	


// improved = finished walls 
recode hv214 (31/36 = 1 "yes") (11/26 96 = 0 "no") (99=.), gen(improved_wall_source)
// lab var improved_wall_source "hh has improved wall"
// ta hv214 improved_wall_source, m	


// improved = finished roofing 
recode hv215 (31/39 = 1 "yes") (11/25 96 = 0 "no") (99=.), gen(improved_roof_source)
// lab var improved_roof_source "hh has improved roof"
// ta hv215 improved_roof_source, m	


clonevar house_type   = shnfhs2 // House type (as defined in NFHS-2 and 3)

clonevar num_room_sleeping = hv216 //"Number of rooms used for sleeping"



*** COOKING ***
// clonevar cooking_fuel       = hv226
// replace cooking_fuel = . if hv226 == 96
// replace cooking_fuel = . if hv226 == 95
recode hv226 (1/5 95 96 = 1 "yes") ///
(6/11 = 0 "no") (99=.), gen(cooking_fuel)
lab var cooking_fuel "non-deprivation in cooking fuel"

clonevar food_cook_location = hv241  // Food cooked in the house/ separate building/ outdoors
replace food_cook_location = . if hv241 == 6

clonevar kitchen_seproom    = hv242  // Household has separate room used as kitchen


clonevar stove_type         = sh52   // In this household, is food cooked on a stove, a chullah or an open fire?
replace stove_type = . if sh52 == 6

clonevar kitchen_ventalation = sh55 // Does the room used as kitchen have any ventalation?

// Create a new variable to hold kitchen disposal information
gen improved_kitchen_disposal = 0
gen nonimproved_kitchen_disposal = 0
replace nonimproved_kitchen_disposal = 1 if sh56a == 1 | sh56b == 1
replace improved_kitchen_disposal = 1 if sh56c == 1 | sh56d == 1 | sh56e == 1 | sh56f == 1


// // Assign values based on each disposal type
// replace kitchen_disposal = 0 if sh56a == 1 //let out into drain/sewer
// replace kitchen_disposal = 0 if sh56b == 1 //open drain
// replace kitchen_disposal = 1 if sh56c == 1 //closed drain
// replace kitchen_disposal = 1 if sh56f == 1 //manual collection
// replace kitchen_disposal = 1 if sh56d == 1 //reuse for garden or farming
// replace kitchen_disposal = 1 if sh56e == 1 //reuse for other domestic purposes



*** BANK ACCOUNT ***
clonevar has_bank_account = hv247
replace has_bank_account = . if hv247 == 8


*** HOSPITAL ***

clonevar treatment_facility_type = sh73 // When members of your household get sick, where do they generally go for treatment
replace treatment_facility_type = . if sh73 == 96

// Create a new variable to hold reasons for not going to government facility
gen reason_govt_hosp = .

replace reason_govt_hosp = 1 if sh74a==1  // no nearby facility
replace reason_govt_hosp = 2 if sh74b==1  // facility timing not conv
replace reason_govt_hosp = 3 if sh74c==1  // heatlh personnel often a
replace reason_govt_hosp = 4 if sh74d==1  // waiting time too long
replace reason_govt_hosp = 5 if sh74e==1  // poor quality of care


*** BELOW POVERTY LINE CARD ***
clonevar has_bpl = sh75 //Does this household have a BPL card?
replace has_bpl = . if sh75 == 8
********************************************************************************
**# Step 1.2 PRECATIONARY HEALTH MEASURES
********************************************************************************


*** MOSQUITO NET ***
clonevar mosq_net        = hv227 // Has mosquito bed net for sleeping
clonevar mosq_net_use    = hv228 // Children under 5 slept under mosquito bed net last night

clonevar num_mosq_net    =  hml1 // Number of mosquito bed nets
replace num_mosq_net = . if hml1 == 98

clonevar num_ch_mosq_net =  hml2 // Number of children under mosquito bed net previous night
replace num_ch_mosq_net = . if hml2 == 99

*** WASHING HANDS ***
clonevar water_present = hv230b // "Presence of water at hand washing place"
clonevar soap_washH    = hv232  // "Items present: Soap or detergent"
clonevar ash_washH     = hv232b // "Items present: Ash, mud, sand"
clonevar none_items     = hv232y // "Items present: None"



*** IODINE ***
// Create a ordinal  variable 
clonevar salt_iodine_test = hv234a
replace salt_iodine_test = . if hv234a==6 //Salt not tested


*** TREATING WATER ***
clonevar water_treated = hv237 // Anything done to water to make safe to drink
replace water_treated = . if hv237==8 //Don't know


/*NOTE: TREATMENT METHODS HAVE OVERLAP AMONG THEM. FOR NOW, I HAVE ASSIGNED THE
MOST AFFLUENT WATER TREATMENT METHOD USED */

// Create a new variable to hold combined water treatment information
gen water_treatment = .

// Assign values based on each treatment type
replace water_treatment = 1 if hv237f == 1 // Let it stand and settle
replace water_treatment = 2 if hv237c == 1 // Strain through a cloth
replace water_treatment = 3 if hv237g == 1 // Use alum
replace water_treatment = 7 if hv237e == 1 // Solar disinfection
replace water_treatment = 4 if hv237b == 1 // Add bleach/chlorine
replace water_treatment = 5 if hv237a == 1 // Boil
replace water_treatment = 6 if hv237d == 1 // Use water filter
replace water_treatment = 8 if hv237h == 1 // Electronic purifier
// if water is not being treated at all, replace treatment type to missing value 
replace water_treatment = 0 if water_treated == 0 




// Generate a new variable to count the number of treatment methods
gen water_treatment_count = 0

// Increment the count for each treatment method that is "yes" (coded as 1)
replace water_treatment_count = water_treatment_count + (hv237a == 1)
replace water_treatment_count = water_treatment_count + (hv237b == 1)
replace water_treatment_count = water_treatment_count + (hv237c == 1)
replace water_treatment_count = water_treatment_count + (hv237d == 1)
replace water_treatment_count = water_treatment_count + (hv237e == 1)
replace water_treatment_count = water_treatment_count + (hv237f == 1)
replace water_treatment_count = water_treatment_count + (hv237g == 1)
replace water_treatment_count = water_treatment_count + (hv237h == 1)
replace water_treatment_count = . if water_treated==.
label variable water_treatment_count "Number of Water Treatment Methods Used"


// SMOKING
gen smoking_freq = .
replace smoking_freq = 0 if hv252 == 0 // Never
replace smoking_freq = 1 if hv252 == 1 // Less than once a month 
replace smoking_freq = 2 if hv252 == 2 // Monthly 
replace smoking_freq = 3 if hv252 == 3 // Weekly
replace smoking_freq = 4 if hv252 == 4 // Daily



// INSURANCE
clonevar has_insurance = sh71 // Is any usual member of this household covered by a health scheme or health insurance?
replace has_insurance = . if sh71 == 8 // Replace to missing value if "don't know"

// Create a new variable to hold combined type of insurance
gen insurance_type = .
replace insurance_type = 1 if sh72a == 1 // Employees State Insurance Scheme
replace insurance_type = 2 if sh72b == 1 // Central Government Health Scheme
replace insurance_type = 3 if sh72c == 1 // State Health Insurance Scheme
replace insurance_type = 4 if sh72d == 1 // Rashtriya Swasthya Bima Yojana
replace insurance_type = 5 if sh72e == 1 // Community Health Insurance Programme
replace insurance_type = 6 if sh72f == 1 // other health insurance through employer
replace insurance_type = 7 if sh72g == 1 // medical reimbersement from employer
replace insurance_type = 8 if sh72h == 1 // other privately purchased commercial health insurance
// if no insurance, replace insurance type to missing value 
replace insurance_type = . if has_insurance == 0 


// SMOKING
clonevar has_smoking = sh25   // Smokes or uses tobacco
replace has_smoking = . if sh25 == 8

clonevar has_alcohol = sh26   // Smokes or uses tobacco
replace has_alcohol = . if sh26 == 8

// HEALTH TEST


clonevar test_cerv_cancer   =  shb79    // Ever undergone a screening test for cervical cancer
clonevar test_breast_cancer =  shb80    // Ever undergone a breast examination for breast cancer
clonevar test_oral_cancer   =  shb81    // Ever undergone an oral cavity examination for oral cancer



********************************************************************************
**# Step 1.4 ASSET VARIABLES
********************************************************************************

clonevar radio        = hv207     // hh has radio
clonevar television   = hv208     // hh has television
clonevar refrigerator = hv209     // hh has refrigerator
clonevar bicycle      = hv210     // hh has bicycle	
clonevar motorbike    = hv211     // hh has motorbike
clonevar car          = hv212     // hh has car
clonevar animal_cart  = hv243c    // hh has animal cart	
clonevar computer     = hv243e    // hh has computer
clonevar telephone    = hv221     // hh has telephone or mobile
replace telephone=1 if telephone!=1 & hv243a==1 

clonevar watch          = hv243b    // hh has a watch
clonevar owns_agri_land = hv243e    // Owns land usable for agriculture
clonevar land_area      = hv245     // Hectares of agricultural land (1 decimal)
clonevar livestock      = hv246     // Owns livestock, herds or farm animals

clonevar mattress        = sh50b    //Mattress
clonevar pressure_cooker = sh50c    //Pressure cooker
clonevar Chair           = sh50d    //Chair
clonevar Cot             = sh50e    //Cot or bed
clonevar Table           = sh50f    //Table
clonevar electric_fan    = sh50g    //Electric fan
clonevar BW_tv           = sh50i    //Black and white television
clonevar colour_tv       = sh50j    //Colour television
clonevar sewing_machine  = sh50k    //Sewing machine
clonevar internet        = sh50n    //Internet
clonevar AC_cooler       = sh50q    //Air conditioner/cooler
clonevar washing_machine = sh50r    //Washing machine
clonevar water_pump      = sh50x    //Water pump
clonevar thresher        = sh50y    //Thresher
clonevar tractor         = sh50z    //Tractor


*** HOUSING ASSET ***

clonevar hh_house_ownership  = sh61 // Does this household own this house or any other house?
clonevar house_ownership_sex = sh62 // Who owns the house?
replace house_ownership_sex = . if house_ownership_sex == 8 // don't know
clonevar land_ownership_sex  = sh64 // Who owns this agricultural land?
replace land_ownership_sex = . if land_ownership_sex == 8 // don't know

clonevar irrigated_land      = sh66 // Out of this land, how much is irrigated?
replace irrigated_land = . if sh66 == 9998 // Don't know
replace irrigated_land = 0 if sh66 == 9995 // None
replace irrigated_land = 10000 if sh66 == 9950 // 995 or more

clonevar cattle   = sh67a  // Cows / bulls / buffaloes / yaks
clonevar camels   = sh67b  // Camels
clonevar horses   = sh67c  // Horses / donkeys / mules
clonevar goat     = sh67d  // Goats or Sheep
clonevar pigs     = sh67e  // Pigs
clonevar chickens = sh67f // Chicken, Ducks


//Does this household share any sleeping room with this(these) animal(s)
clonevar sleepingRoom_shared_animals = sh69



********************************************************************************
**# Step 1.5 WEALTH INDEX
********************************************************************************

clonevar wealth_index = hv270 // Wealth index combined
clonevar wealth_index_fc = hv271  // Wealth index factor score combined (5 decimals)

clonevar wealth_index_ur = hv270a // Wealth index for urban/rural
clonevar wealth_index_fc_ur = hv271a  // Wealth index factor score for urban/rural (5 decimals)

clonevar wealth_index_state = sv270s //Wealth index within state
clonevar wealth_index_state_fc = sv271s   //Wealth index factor score within state (5 decimals)

clonevar wealth_index_state_u = sv270us //Wealth index within state - Urban
clonevar wealth_index_state_u_fc = sv271us   //Wealth index factor score within state - Urban (5 decimals)

clonevar wealth_index_state_r = sv270rs //Wealth index within state - Rural
clonevar wealth_index_state_r_fc = sv271rs   //Wealth index factor score within state - Rural (5 decimals)

********************************************************************************
**# Step 1.6 HEALTH VARIABLES
********************************************************************************

**********************************
*** TUBERCULOSIS ***
**********************************
clonevar tuberculosis_hh = sh28 //Does any usual resident of your household suffer from tuberculosis?

clonevar tb_P1_lineNo = sh29a
clonevar tb_P2_lineNo = sh29b
clonevar tb_P3_lineNo = sh29c
clonevar tb_P4_lineNo = sh29d



**********************************
*** DISABILITY ***
**********************************

clonevar disability_hh = sh31 //Does any member of this household including you have any disability

clonevar disability_P1_lineNo = sh33a
clonevar disability_P2_lineNo = sh33b
clonevar disability_P3_lineNo = sh33c
clonevar disability_P4_lineNo = sh33d


								
********************************************************************************
**# Step 1.7 EDUCATION VARIABLES
********************************************************************************

clonevar edu_years         = hv108  // years of education
replace edu_years = . if edu_years>30	// missing value
replace edu_years = . if edu_years>=age & age>0	// qc: eduyears not exceed age 

clonevar edu_level         = hv109  // Educational attainment. More detailed.
replace edu_level = . if edu_years == .
// clonevar edu_level = hv106 // Highest educational level attained. Less detailed.
clonevar edu_highest_year  = hv107  // Highest year of education completed
replace edu_highest_year = . if edu_years == .

// gen curr_member_attending = .  // Member attended school during current school year
// replace curr_member_attending = 0 if hv121 == 0 // "No"
// replace curr_member_attending = 1 if hv121 == 2 // "Attended at some time"
// replace curr_member_attending = 2 if hv121 == 1 // "Currently attending"

recode hv121 (2=1 "attending") (0=0 "not attending") (8=.), gen (attendance)
lab var attendance "current school year"	

clonevar curr_member_edulevel  = hv122 // Educational level during current school year
replace curr_member_edulevel = . if hv122 == 8 //Replacing don't know

clonevar curr_member_eduyears  = hv124 // Education in single years - current school year
replace curr_member_eduyears = . if hv124 == 98 //Replacing don't know

// ****************************************************************
// Primary School Attendance
// ****************************************************************

gen	child_schoolage = (age>=6 & age<=14)
lab var child_schoolage "eligible for school attendance"		
	// qc: official school entrance age to primary school: 6 years
	// qc: age range 6-14 (=6+8) 


	/* control variable: school attendance data is 
	missing for at least 2/3 of the school-aged children */
count if child_schoolage==1 & attendance==.			// qc: missing satt
gen temp = 1 if child_schoolage==1 & attendance!=. 	// elig children for school and who have non-missing value of attendance
bys hh_id: egen no_missing_atten = sum(temp)
gen temp2 = 1 if child_schoolage==1					//elig children
bys hh_id: egen hhs = sum(temp2)					// Number of eligible children for school in a HH
replace no_missing_atten = no_missing_atten/hhs     // Percentage of missing data of school attendance in HH
replace no_missing_atten = (no_missing_atten>=2/3)	// If more than 2/3rds of children in a HH have missing data then remove them
ta no_missing_atten, m							     // qc: missing < 0.5% (passed as this is 0.01%)
lab var no_missing_atten "no. of missing school attendance according to above condition"		
drop temp temp2 hhs


gen temp = 1 if child_schoolage==1 & attendance==1 	// elig children who are attending school 
bys hh_id: egen num_ch_attending = sum(temp)        // number of children who are attending school per household
gen temp2 = 1 if child_schoolage==1					// elig children for school
bys hh_id: egen hhs = sum(temp2)					// Number of eligible children for school in a HH
replace num_ch_attending = num_ch_attending/hhs     // Ratio of no. of children attending school to total eligible children in a HH
replace num_ch_attending = . if no_missing_atten == 0 // replace the ratio to missing value if school attendance data is missing for at least 2/3 of the school-aged children in the HH
ta num_ch_attending, m							     // qc: missing < 0.5% 
lab var num_ch_attending "ratio of no. of children attending school to total elig children in the HH"		
drop temp temp2 hhs


bys hh_id: egen hh_children_schoolage = sum(child_schoolage)
replace hh_children_schoolage = (hh_children_schoolage>0) 
lab var hh_children_schoolage "hh has elig child"

clonevar num_ch_attending_mpi     =  num_ch_attending
clonevar num_ch_attending_missing =  num_ch_attending

replace num_ch_attending_mpi = 1 if hh_children_schoolage==0 // if the HH has no eligible children, the HH is not deprieved in terms of school attendance
gen d_primary_attendance = 1 - num_ch_attending_mpi


replace num_ch_attending_missing = . if hh_children_schoolage==0 // if the HH has no eligible children, exclude the HH by assigning it a missing value


replace curr_member_edulevel = . if no_missing_atten == 0 // replace to missing value if school attendance data is missing for at least 2/3 of the school-aged children in the HH 	
replace curr_member_eduyears = . if no_missing_atten == 0 // replace  to missing value if school attendance data is missing for at least 2/3 of the school-aged children in the HH 		

// ****************************************************************
// Secondary School Attendance
// ****************************************************************
gen	child_secondary_schoolage = (age>=15 & age<=18)
lab var child_secondary_schoolage "eligible for secondary school attendance"

gen temp = 1 if child_secondary_schoolage==1 & attendance==1 	// elig children who are attending school 
bys hh_id: egen num_sec_ch_attending = sum(temp)   // number of children who are attending school per household
gen temp2 = 1 if child_secondary_schoolage==1					// elig children for school
bys hh_id: egen hhs = sum(temp2)					// Number of eligible children for school in a HH
replace num_sec_ch_attending = num_sec_ch_attending/hhs     // Ratio of no. of children attending school to total eligible children in a HH
ta num_sec_ch_attending, m							     // qc: missing < 0.5% 
lab var num_sec_ch_attending "ratio of no. of children attending school to total elig children in the HH"		
drop temp temp2 hhs


bys hh_id: egen hh_children_sec_schoolage = sum(child_secondary_schoolage)
replace hh_children_sec_schoolage = (hh_children_sec_schoolage>0) 
lab var hh_children_sec_schoolage "hh has elig child for secondary school"

replace num_sec_ch_attending = 1 if hh_children_sec_schoolage==0 // if the HH has no eligible children, the HH is not deprieved in terms of school attendance
gen d_secondary_attendance = 1 - num_sec_ch_attending


// ****************************************************************
// Preschool School Attendance
// ****************************************************************

gen child_preschool_age = (age>=2 & age<=4)
bys hh_id: egen hh_children_pre_schoolage = sum(child_preschool_age)
replace hh_children_pre_schoolage = (hh_children_pre_schoolage>0) 
lab var hh_children_pre_schoolage "hh has elig child under 5"

gen d_preschool_attendance = 0
replace d_preschool_attendance = 1 if sh17 == 0
replace d_preschool_attendance = . if sh17 == 8
replace d_preschool_attendance = . if hh_children_pre_schoolage == 1 & sh17 == .

clonevar preschool_attendance = sh17
replace preschool_attendance = . if sh17 == 8 //Replacing don't know

clonevar preschool_type      = sh18 // Type of preschool
replace preschool_type = . if sh18 == 8 //Replacing don't know

clonevar reasons_not_attending = sh23  //   Main reason is not attending school
replace reasons_not_attending = . if sh23 == 96 //Replacing don't know
replace reasons_not_attending = . if sh23 == 98 //Replacing Other



********************************************************************************
**# Step 1.8 NUTRITION VARIABLES
********************************************************************************

clonevar arm_circum   = shb15   // Arm Circumference
clonevar bp_cuff_size = shb16   // Blood pressure monitor cuff size
clonevar waist_circum = sh305   // Waist curcumference
clonevar hip_circum   = sh306   // Hip curcumference


clonevar systolic_reading  = shb18s  // First SYSTOLIC reading
clonevar diastolic_reading = shb18d   // First DIASTOLIC reading

clonevar high_bp = shb20 // Told had high BP on two or more occasions by doctor or other health professional
clonevar bp_meds = shb21 // Currently taking a prescribed medicine to lower BP

clonevar gluc_level     = shb74 // Glucose level
replace gluc_level = . if shb74 == 995 // Refused
replace gluc_level = . if shb74 == 996 // Other 
replace gluc_level = . if shb74 == 998 // Not tested

clonevar high_gluc      = shb56 // Told high blood glucose on two or more occations by doctor or other health profe
clonevar high_gluc_meds = shb57 // Currently taking a prescribed medicine to lower blood glucose


// Combine weight of men, women and children into one variable
replace ha2 = . if ha2 > 9990 // not present, refused, other
replace hb2 = . if hb2 > 9990 // not present, refused, other
replace hc2 = . if hc2 > 9990 // not present, refused, other

gen non_missing_both = !missing(ha2) & !missing(hb2)
replace ha2 = . if non_missing_both == 1
replace hb2 = . if non_missing_both == 1
drop non_missing_both

gen weight_combined = . // Initialize to missing
replace weight_combined = ha2 if !missing(ha2) //Set weight_combined to women's weight where women's weight is non-missing
replace weight_combined = hb2 if !missing(hb2) // Set weight_combined to men's weight where men's weight is non-missing
replace weight_combined = . if weight_combined == 9994 //Not present
replace weight_combined = . if weight_combined == 9995 //Refused 
replace weight_combined = . if weight_combined == 9996 //Other 
replace weight_combined = hc2 if !missing(hc2) // Set weight_combined to child's weight where child's weight is non-missing

// Combine height of men, women and children into one variable
replace ha3 = . if ha3 > 9990 // not present, refused, other
replace hb3 = . if hb3 > 9990 // not present, refused, other
replace hc3 = . if hc3 > 9990 // not present, refused, other

gen non_missing_both = !missing(ha3) & !missing(hb3)
replace ha3 = . if non_missing_both == 1
replace hb3 = . if non_missing_both == 1
drop non_missing_both

gen height_combined = . // Initialize to missing
replace height_combined = ha3 if !missing(ha3) //Set height_combined to women's height where women's height is non-missing
replace height_combined = hb3 if !missing(hb3) // Set height_combined to men's height where men's height is non-missing
replace height_combined = hc3 if !missing(hc3) // Set height_combined to child's height where child's height is non-missing


// Combine BMI of men and women
gen f_bmi  = ha40/100
gen m_bmi  = hb40/100
gen bmi_combined = . // Initialize to missing
replace bmi_combined = f_bmi if !missing(f_bmi) //Set bmi_combined to women's bmi where women's bmi is non-missing
replace bmi_combined = m_bmi if !missing(m_bmi) // Set bmi_combined to men's bmi where men's bmi is non-missing


// Combine Rohrer's index of men and women

gen f_rohr  = ha41/100
gen m_rohr  = hb41/100
gen rohr_combined = . // Initialize to missing
replace rohr_combined = f_rohr if !missing(f_rohr) //Set rohr_combined to women's Rohrer's Index where women's Rohrer's Index is non-missing
replace rohr_combined = m_rohr if !missing(m_rohr) // Set rohr_combined to men's Rohrer's Index where men's Rohrer's Index is non-missing

// Combine Anemia Level
gen f_anemia  = ha57  // Women Anemia level 
gen m_anemia  = hb57  // Men Anemia level 
gen ch_anemia = hc57 // Child Anemia level 
gen anemia_combined = . // Initialize to missing
replace anemia_combined = f_anemia if !missing(f_anemia)   //Set anemia_combined to women's Anemia where women's Anemia is non-missing
replace anemia_combined = m_anemia if !missing(m_anemia)   // Set anemia_combined to men's Anemia where men's Anemia is non-missing
replace anemia_combined = ch_anemia if !missing(ch_anemia) // Set anemia_combined to child's Anemia where men's Anemia is non-missing



keep hh_id            		/// // Index Variables
ind_id                		/// 
lineNo  					///
male_interview_hh			///
dv_module_hh				///
translator_used				///
hh_head_lineno				///
elig_female_interview       ///
elig_male_interview         /// 
age                   		/// // Demographic Variables
sex                   		///
hhsize                		///
marital               		///
ever_married				///
religion_hh           		///
caste_hh              		///
area                  		///
region                		///
region_01                	///
cluster_altitude            ///
district              		///
relationship_to_HH_Head		///
num_children_under_5     	///
num_children_under_15       ///
hh_head_sex           		///
hh_head_age           		///
rel_struct            		///
num_deaths_hh         		///
hh_structure          		///
mother_alive				///
father_alive				///
elct                  		/// //Infrastructure Variables
toilet_location       		///
has_toilet           		///
toilet_sharing        		///
num_hh_toilet_share   		///
toilet_accessibility  		///
toilet_facility_type  		///
drainage_facility_type		///
water_source   				///
dist_water					///
water_source_location   	///
water_fetcher				///
water_availability   		///
improved_floor_source		///
improved_wall_source		///
improved_roof_source		///
house_type    				///
num_room_sleeping			///
cooking_fuel   				///
food_cook_location   		///
kitchen_seproom   			///
stove_type					///
kitchen_ventalation   		///
improved_kitchen_disposal   ///
nonimproved_kitchen_disposal ///
has_bank_account   			///
reason_govt_hosp   			///
treatment_facility_type   	///
has_bpl   					///
mosq_net   					///  // Health Precaution Variables
mosq_net_use   				///
num_mosq_net   				///
num_ch_mosq_net   			///
water_present   			///
soap_washH   				///
ash_washH					///
none_items					///
salt_iodine_test   			///
water_treated				///
water_treatment   			///
water_treatment_count   	///
smoking_freq				///
has_insurance   			///
insurance_type   			///
has_smoking					///
has_alcohol   				///
test_cerv_cancer   			///
test_breast_cancer   		///
test_oral_cancer   			///
radio   					/// // Asset Variables
television   				///
refrigerator   				///
bicycle						///
motorbike   				///
car							///
animal_cart   				///
computer					///
telephone   				///
watch						///
owns_agri_land   			///
land_area					///
livestock   				///
mattress					///
pressure_cooker   			///
Chair   					///
Cot							///
Table   					///
electric_fan   				///
BW_tv						///
colour_tv   				///
sewing_machine   			///
internet					///
AC_cooler   				///
washing_machine   			///
water_pump   				///
thresher   					///
tractor						///
hh_house_ownership   		///
house_ownership_sex   		///
land_ownership_sex   		///
irrigated_land   			///
cattle						///
camels   					///
horses   					///
goat						///
pigs   						///
chickens   					///
sleepingRoom_shared_animals ///
tuberculosis_hh   			/// // Health Variables
tb_P1_lineNo				///
tb_P2_lineNo				///
tb_P3_lineNo				///
tb_P4_lineNo				///
disability_hh				///
disability_P1_lineNo		///
disability_P2_lineNo		///
disability_P3_lineNo		///
disability_P4_lineNo		///
edu_years   				/// // Education Variables
edu_level   				///
edu_highest_year   			///
attendance                  ///
hh_children_schoolage       ///
num_ch_attending_mpi        ///
num_ch_attending_missing    ///
d_primary_attendance        ///
d_secondary_attendance      ///
d_preschool_attendance      ///
curr_member_edulevel		///
curr_member_eduyears   		///
preschool_attendance   		///
preschool_type				///
reasons_not_attending   	///
weight_combined   			/// // Nutrition Variables
height_combined   			///
bmi_combined				///
rohr_combined   			///
anemia_combined   			///
arm_circum					///
bp_cuff_size   				///
waist_circum   				///
hip_circum					///
systolic_reading   			///
diastolic_reading   		///
high_bp						///
bp_meds   					///
gluc_level   				///
high_gluc					///
high_gluc_meds  		    ///
wealth_index   				/// // DHS Wealth Index Variables
wealth_index_fc   			///
wealth_index_ur				///
wealth_index_fc_ur 			///
wealth_index_state			///
wealth_index_state_fc   	///
wealth_index_state_u		///
wealth_index_state_u_fc   	///
wealth_index_state_r		///
wealth_index_state_r_fc   	
save "$path_in/processed_data/FAV_3_0/HOUSEHOLD_RECODE_DATA_FAV_3_0.dta", replace










// ********************************************************************************
// ********************************************************************************
// ********************************************************************************
// *** Women's Questionnaire
// ********************************************************************************
// ********************************************************************************
// ********************************************************************************

// clear all 
// set more off
// set maxvar 10000


// global path_in "../../../DATA/India-DHS-2019-21" 	      // folder path
// global path_out "cdta"
// global path_ado "ado"


// ********************************************************************************
// *** Step 1: Data preparation 
// ********************************************************************************

// // Read the Individual(Women) data file
// use "$path_in/IAIR7EDT/IAIR7EFL.DTA", clear 



// ********************************************************************************
// **# Step 1.1 ID VARIABLES
// ********************************************************************************

// /*
// label variable caseid   "Case Identification"
// label variable v000     "Country code and phase"
// label variable v001     "Cluster number"
// label variable v002     "Household number"
// label variable v003     "Respondent's line number"
// label variable v004     "Ultimate area unit"
// */


// clonevar lineNo = v003 // Line Number

// gen double hh_id = v001*10000 + v002 
// format hh_id %20.0g
// label var hh_id "household id"


// gen double ind_id = v001*1000000 + v002*100 + v003 
// format ind_id %20.0g
// label var ind_id "individual id"


// sort hh_id ind_id


// bys hh_id: gen id = _n
// count if id==1


// ********************************************************************************
// **# Step 1.1 DEMOGRAPHIC VARIABLES
// ********************************************************************************


// clonevar respondent_age   = v012  // Range: [15,49]

// clonevar interview_result = v015  //"Result of individual interview"

// clonevar partner_lineNo   = v034  //"Line number of husband"

// clonevar years_residence  = v104  // "Years lived in place of residence"


// clonevar literacy     = v155   // "Literacy"
// clonevar freq_reading = v157   // "Frequency of reading newspaper or magazine"
// clonevar freq_radio   = v158   // "Frequency of listening to radio"
// clonevar freq_tele    = v159   // "Frequency of watching television"

// clonevar away_month = v168  // "Away for more than one month in last 12 months"

// // clonevar mobile_use_finTx    = v169b // "Use mobile telephone for financial transactions"

// clonevar cinema_attendance    = s113 //"Usually go to a cinema hall or theatre to see a movie at least once a month"


// clonevar has_own_mobile   = s932   // "Do you have any mobile phone that you yourself use"
// clonevar mobile_use_finTx   = s933   // "Do you use your mobile phone for any financial transaction?"
// clonevar ever_used_internet = s934  // "Have you ever used the internet?"


// clonevar num_children_ever_born = v201     //"Total children ever born"
// clonevar num_sons_home 			= v202     //"Sons at home"
// clonevar num_daughters_home 	= v203     //"Daughters at home" 
// clonevar num_sons_nothome 		= v204     //"Sons elsewhere"
// clonevar num_daughters_nothome  = v205     //"Daughters elsewhere"
// clonevar num_sons_dead          = v206     //"Sons who have died" 
// clonevar num_daugters_dead      = v207     //"Sons who have died" 
// clonevar num_births_last5       = v208     //"Births in last five years"
// clonevar num_births_last1       = v209     //"Births in last one years"
// clonevar abortion               = v228     //"Ever had a terminated pregnancy" 
// clonevar used_contraception     = v302a    //"Ever used anything or tried to delay or avoid getting pregnant" 



// // label variable v409     "Gave child plain water"
// // label variable v410     "Gave child juice"
// // label variable v411     "Gave child tinned, powdered or fresh milk"
// // label variable v411a    "Gave child baby formula"
// // label variable v412a    "Gave child fortified baby food (cerelac, etc)"
// // label variable v412c    "Gave child soup/clear broth"
// // label variable v413     "Gave child other liquid"
// // label variable v414a    "Gave child any chicken, duck or other birds"
// // label variable v414e    "Gave child bread, noodles, other made from grains"
// // label variable v414f    "Gave child potatoes, cassava, or other tubers"
// // label variable v414g    "Gave child eggs"
// // label variable v414i    "Gave child pumpkin, carrots, squash (yellow or orange inside)"
// // label variable v414j    "Gave child any dark green leafy vegetables"
// // label variable v414k    "Gave child mangoes, papayas, other vitamin A fruits"
// // label variable v414l    "Gave child any other fruits"
// // label variable v414m    "Gave child liver, heart, other organs"
// // label variable v414n    "Gave child fish or shellfish"
// // label variable v414o    "Gave child food made from beans, peas, lentils, nuts"
// // label variable v414p    "Gave child cheese, yogurt, other milk products"
// // label variable v414s    "Gave child other solid-semisolid food"
// // label variable v414t    "Gave child other meat"
// // label variable v414v    "Gave child yogurt"
// //
// //
// // v461     "Respondent slept under mosquito bed net"



// // label variable v467b    "Getting medical help for self: getting permission to go"
// // label variable v467c    "Getting medical help for self: getting money needed for treatment"
// // label variable v467d    "Getting medical help for self: distance to health facility"
// // label variable v467e    "Getting medical help for self: having to take transport"
// // label variable v467f    "Getting medical help for self: not wanting to go alone"
// // label variable v467g    "Getting medical help for self: concern no female health provider"
// // label variable v467h    "Getting medical help for self: concern no provider"
// // label variable v467i    "Getting medical help for self: concern no drugs available



// clonevar num_unions = v503     // "Number of unions"
// clonevar residing_with_partner = v504 // "Currently residing with husband/partner"

// clonevar ideal_num_child = v613 // "Ideal number of children"
// replace ideal_num_child = . if v613 == 96

// clonevar ideal_num_boys = v627 // "Ideal number of boys"
// replace ideal_num_boys = . if v627 == 96

// clonevar ideal_num_girls = v628 // "Ideal number of girls"
// replace ideal_num_girls = . if v628 == 96


// clonevar respondent_curr_working   = v714 // "Respondent currently working"
// clonevar respondent_occupuation    = v717 // "Respondent's occupation (grouped)"
// clonevar respondent_work_type      = v732 // "Respondent employed all year/seasonal"
// clonevar respondent_earnings_type  = v741 // "Type of earnings from respondent's work"

// clonevar husband_occupation = v705 // "Husband/partner's occupation (grouped)"
// clonevar husband_worked_last7_12months = v704a //  "Husband/partner worked in last 7 days/12 months"

// clonevar HH_state_module = ssmod //"Household selected for the state module"



// clonevar freq_milk_curd 	 = s731a    // "Frequency takes milk or curd"
// clonevar freq_pulses 		 = s731b    // "Frequency eats pulses or beans"
// clonevar freq_green_veggies  = s731c    // "Frequency eats dark green leafy vegetable"
// clonevar freq_fruits 		 = s731d    // "Frequency eats fruits"
// clonevar freq_eggs 			 = s731e    // "Frequency eats eggs"
// clonevar freq_fish 			 = s731f    // "Frequency eats fish"
// clonevar freq_chicken_meat   = s731g    // "Frequency eats chicken or meat"
// clonevar freq_fried_food 	 = s731h    // "Frequency eats fried food"
// clonevar freq_aerated_drinks = s731i    // "Frequency takes aerated drinks"



// keep hh_id            		/// Index Variables
// ind_id                		///
// lineNo						///
// respondent_age              ///
// interview_result            /// 
// partner_lineNo				///
// years_residence				///
// literacy					///
// freq_reading 				///
// freq_radio 					///
// freq_tele 					///
// away_month					///
// cinema_attendance			///
// has_own_mobile				///
// mobile_use_finTx			///
// ever_used_internet			///
// num_children_ever_born		///
// num_sons_home				///
// num_daughters_home			///
// num_sons_nothome			///
// num_daughters_nothome		///	
// num_sons_dead				///
// num_daugters_dead			///
// num_births_last5			///	
// num_births_last1			///
// abortion					///
// used_contraception			///
// num_unions					///
// residing_with_partner		///
// ideal_num_child				///
// ideal_num_boys   			///
// ideal_num_girls				///
// respondent_curr_working		///	
// respondent_occupuation		///	
// respondent_work_type		///
// respondent_earnings_type	///	
// husband_occupation			///
// husband_worked_last7_12months ///
// HH_state_module				///
// freq_milk_curd 	 			///
// freq_pulses 		 		///
// freq_green_veggies  		///
// freq_fruits 		 		///
// freq_eggs 			 		///
// freq_fish 			 		///
// freq_chicken_meat   		///
// freq_fried_food 	 		///
// freq_aerated_drinks 		



// save "$path_in/processed_data/WOMEN_RECODE_DATA_FAV_2_0.dta", replace




// ********************************************************************************
// ********************************************************************************
// ********************************************************************************
// *** Men's Questionnaire
// ********************************************************************************
// ********************************************************************************
// ********************************************************************************

// clear all 
// set more off
// set maxvar 10000


// global path_in "../../../DATA/India-DHS-2019-21" 	      // folder path
// global path_out "cdta"
// global path_ado "ado"


// ********************************************************************************
// *** Step 1: Data preparation 
// ********************************************************************************

// // Read the household data file
// use "$path_in/IAMR7EDT/IAMR7EFL.DTA", clear 



// ********************************************************************************
// **# Step 1.1 ID VARIABLES
// ********************************************************************************

// /*
// label variable mcaseid  "Case Identification"
// label variable mv000    "Country code and phase"
// label variable mv001    "Cluster number"
// label variable mv002    "Household number"
// label variable mv003    "Respondent's line number"
// label variable mv004    "Ultimate area unit"
// */

// clonevar lineNo = mv003 // Line Number

// gen double hh_id = mv001*10000 + mv002 
// format hh_id %20.0g
// label var hh_id "household id"


// gen double ind_id = mv001*1000000 + mv002*100 + mv003
// format ind_id %20.0g
// label var ind_id "individual id"


// sort hh_id ind_id


// bys hh_id: gen id = _n
// count if id==1


// ********************************************************************************
// **# Step 1.1 DEMOGRAPHIC VARIABLES
// ********************************************************************************



// clonevar respondent_age   = mv012  // Range: [15,55]

// clonevar interview_result = mv015  //"Result of individual interview"

// clonevar partner_lineNo   = mv034_1  //"Result of individual interview"


// // label variable mv034_1  "Line number of wife/partner"
// // label variable mv034_2  "Line number of wife/partner"
// // label variable mv034_3  "Line number of wife/partner"
// // label variable mv034_4  "Line number of wife/partner"
// // label variable mv034_5  "Line number of wife/partner"
// // label variable mv034_6  "Line number of wife/partner"
// // label variable mv034_7  "Line number of wife/partner"
// // label variable mv034_8  "Line number of wife/partner"


// clonevar years_residence  = mv104  // "Years lived in place of residence"


// clonevar literacy     = mv155    // "Literacy"
// clonevar freq_reading = mv157   // "Frequency of reading newspaper or magazine"
// clonevar freq_radio   = mv158   // "Frequency of listening to radio"
// clonevar freq_tele    = mv159   // "Frequency of watching television"

// clonevar num_unions = mv503     // "Number of unions"
// clonevar residing_with_partner = mv504 // "Currently residing with husband/partner"

// clonevar away_month = mv168  // "Away for more than one month in last 12 months"

// clonevar cinema_attendance    = sm115 //"Usually go to a cinema hall or theatre to see a movie at least once a month"


// clonevar has_own_mobile     = sm126   // "Owns a mobile telephone"
// clonevar mobile_use_finTx   = sm127   // "Use mobile telephone for financial transactions"
// clonevar ever_used_internet = sm129  // "Have you ever used the internet?"


// clonevar num_children_ever_born = mv201     //"Total children ever born"
// clonevar num_sons_home 			= mv202     //"Sons at home"
// clonevar num_daughters_home 	= mv203     //"Daughters at home" 
// clonevar num_sons_nothome 		= mv204     //"Sons elsewhere"
// clonevar num_daughters_nothome  = mv205     //"Daughters elsewhere"
// clonevar num_sons_dead          = mv206     //"Sons who have died" 
// clonevar num_daugters_dead      = mv207     //"Sons who have died" 

// clonevar ideal_num_child = mv613 // "Ideal number of children"
// replace ideal_num_child=. if mv613 == 96

// clonevar ideal_num_boys = mv627 // "Ideal number of boys"
// replace ideal_num_boys = . if mv627 == 96

// clonevar ideal_num_girls = mv628 // "Ideal number of girls"
// replace ideal_num_girls = . if mv628 == 96


// clonevar respondent_curr_working   = mv714 // "Respondent currently working"
// clonevar respondent_occupuation    = mv717 // "Respondent's occupation (grouped)"
// clonevar respondent_work_type      = mv732 // "Respondent employed all year/seasonal"
// clonevar respondent_earnings_type  = mv741 // "Type of earnings from respondent's work"

// clonevar HH_state_module = smsmod //"Household selected for the state module"

// // label variable mv714    "Currently working"
// // label variable mv714a   "Have a job, but currently absent"
// // label variable mv716    "Occupation"
// // label variable mv717    "Occupation (grouped)"
// // label variable mv719    "NA - Works for family, others, self"
// // label variable mv721    "NA - Works at home or away"
// // label variable mv731    "Worked in last 12 months"
// // label variable mv732    "Employment all year/seasonal"
// // label variable mv741    "Type of earnings from respondent's work"
// //
// //
// // label variable mv739    "Person who usually decides how to spend respondent's earnings"
// // label variable mv743a   "Person who should have greater say: respondent's health care"
// // label variable mv743b   "Person who should have greater say: large household purchases"

// clonevar freq_milk_curd 	 = sm630a    // "Frequency takes milk or curd"
// clonevar freq_pulses 		 = sm630b    // "Frequency eats pulses or beans"
// clonevar freq_green_veggies  = sm630c    // "Frequency eats dark green leafy vegetable"
// clonevar freq_fruits 		 = sm630c    // "Frequency eats fruits"
// clonevar freq_eggs 			 = sm630e    // "Frequency eats eggs"
// clonevar freq_fish 			 = sm630f    // "Frequency eats fish"
// clonevar freq_chicken_meat   = sm630g    // "Frequency eats chicken or meat"
// clonevar freq_fried_food 	 = sm630h    // "Frequency eats fried food"
// clonevar freq_aerated_drinks = sm630i    // "Frequency takes aerated drinks"



// keep hh_id            		/// Index Variables
// ind_id                		///	
// lineNo						///
// respondent_age              ///
// interview_result            /// 
// partner_lineNo				///
// years_residence				///
// literacy					///
// freq_reading 				///
// freq_radio 					///
// freq_tele 					///
// away_month					///
// num_unions					///
// residing_with_partner       ///
// cinema_attendance			///
// has_own_mobile				///
// mobile_use_finTx			///
// ever_used_internet			///
// num_children_ever_born		///
// num_sons_home				///
// num_daughters_home			///
// num_sons_nothome			///
// num_daughters_nothome		///	
// num_sons_dead				///
// num_daugters_dead			///
// ideal_num_child				///
// ideal_num_boys   			///
// ideal_num_girls				///
// respondent_curr_working		///
// respondent_occupuation		///
// respondent_work_type		///
// respondent_earnings_type	///
// HH_state_module				///
// freq_milk_curd 	 			///
// freq_pulses 		 		///
// freq_green_veggies  		///
// freq_fruits 		 		///
// freq_eggs 			 		///
// freq_fish 			 		///
// freq_chicken_meat   		///
// freq_fried_food 	 		///
// freq_aerated_drinks 		

// save "$path_in/processed_data/MEN_RECODE_DATA_FAV_2_0.dta", replace







