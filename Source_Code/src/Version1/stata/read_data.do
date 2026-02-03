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


global path_in "../../DATA/India-DHS-2019-21" 	      // folder path
global path_out "cdta"
global path_ado "ado"


********************************************************************************
*** Step 1: Data preparation 
********************************************************************************

// Read the household data file
use "$path_in/IAPR7EDT/IAPR7EFL.DTA", clear 



use "$path_in/IAIR7EDT/IAIR7EFL.DTA", clear 
// use "$path_in/IAHR7EDT/IAHR7EFL.DTA", clear 


	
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




gen double hh_id = hv001*10000 + hv002 
format hh_id %20.0g
label var hh_id "household id"



gen double ind_id = hv001*1000000 + hv002*100 + hvidx 
format ind_id %20.0g
label var ind_id "individual id"



sort hh_id ind_id


bys hh_id: gen id = _n
count if id==1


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
gen (relationship)
lab var relationship "relationship to the head of hh"
 


// NUMBER OF CHILDREN UNDER FIVE
// codebook hv014
clonevar num_children = hv014
lab var num_children "Number of Children under Five"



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


// Resident status: Usual or not-usual
clonevar resd_status = hv102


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
replace dist_water = 0 if dist_water == 996 // on premises. value should be zero
replace dist_water = . if dist_water == 998


clonevar water_source_location = hv235 // Location of source for water

clonevar water_fetcher         = hv236 // Who fetches the water
replace water_fetcher = . if water_fetcher == 6

clonevar water_availability    = sh37b // In the past two weeks, was the water from this source not available for at least
replace water_availability = . if sh37b == 8


**** HOUSING ****
// clonevar floor_source = hv213   // Main floor material
// replace floor_source = . if hv213 == 96
//
// clonevar wall_source  = hv214   // Main wall material
// replace wall_source = . if hv214 == 96
//
// clonevar roof_source  = hv215   // Main roof material
// replace roof_source = . if hv215 == 96

// improved = rudimentary & finished floor 
recode hv213 (21/36 = 1 "yes") (11/13 96 = 0 "no") (99=.), gen(floor_source)
lab var floor "hh has improved floor"
ta hv213 floor, m	


// improved = finished walls 
recode hv214 (31/36 = 1 "yes") (11/26 96 = 0 "no") (99=.), gen(wall_source)
lab var wall "hh has improved wall"
ta hv214 wall, m	


// improved = finished roofing 
recode hv215 (31/39 = 1 "yes") (11/25 96 = 0 "no") (99=.), gen(roof_source)
lab var roof "hh has improved roof"
ta hv215 roof, m	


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
gen kitchen_disposal = .
// Assign values based on each disposal type
replace kitchen_disposal = 1 if sh56a == 1 //let out into drain/sewer
replace kitchen_disposal = 2 if sh56b == 1 //open drain
replace kitchen_disposal = 3 if sh56c == 1 //closed drain
replace kitchen_disposal = 4 if sh56d == 1 //reuse for garden or farming
replace kitchen_disposal = 5 if sh56e == 1 //reuse for other domestic purposes
replace kitchen_disposal = 6 if sh56f == 1 //manual collection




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

*** IODINE ***
// Create a ordinal  variable 
gen salt_iodine_test = .
replace salt_iodine_test = 0 if hv234a==3 //No salt in household
replace salt_iodine_test = 1 if hv234a==0 //No iodine
replace salt_iodine_test = 2 if hv234a==1 //Iodine present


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
replace water_treatment = 4 if hv237b == 1 // Add bleach/chlorine
replace water_treatment = 5 if hv237a == 1 // Boil
replace water_treatment = 6 if hv237d == 1 // Use water filter
replace water_treatment = 7 if hv237e == 1 // Solar disinfection
replace water_treatment = 8 if hv237h == 1 // Electronic purifier
// if water is not being treated at all, replace treatment type to missing value 
replace water_treatment = . if water_treated == 0 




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

label variable water_treatment_count "Number of Water Treatment Methods Used"


// SMOKING
gen smoking_freq = .
replace smoking_freq = 0 if hv252 == 0 // Never
replace smoking_freq = 1 if hv252 == 4 // Less than once a month 
replace smoking_freq = 2 if hv252 == 3 // Monthly 
replace smoking_freq = 3 if hv252 == 2 // Weekly
replace smoking_freq = 4 if hv252 == 1 // Daily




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
clonevar telephone    = hv221    // hh has telephone or mobile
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

clonevar cattle   = sh67a  // Cows / bulls / buffaloes / yaks
clonevar camels   = sh67b  // Camels
clonevar horses   = sh67c  // Horses / donkeys / mules
clonevar goat     = sh67d  // Goats or Sheep
clonevar pigs     = sh67e  // Pigs
clonevar chickens = sh67f // Chicken, Ducks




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

// Generate a new variable to indicate if the individual has tuberculosis
gen has_tuberculosis = 0

// For each individual, check if their line number appears in the tuberculosis cases
// Check for each person (hvidx contains the line numbers)
replace has_tuberculosis = 1 if (hvidx == sh29a & sh29a != .) | (hvidx == sh29b & sh29b != .) | (hvidx == sh29c & sh29c != .) | (hvidx == sh29d & sh29d != .)


// Generate a new numeric variable to indicate treatment location
gen tb_treatment_location = .  // Create a numeric variable and initialize to missing

// If no one has TB, set tb_treatment_location to missing value
replace tb_treatment_location = . if has_tuberculosis == 0

// Check treatment locations based on individuals' line numbers
replace tb_treatment_location = 1 if hvidx == sh29a & sh29a != . & sh29a1 == 0  // Person 01, No Treatment
replace tb_treatment_location = 2 if hvidx == sh29a & sh29a != . & sh29a1 == 1  // Person 01, public sector only
replace tb_treatment_location = 3 if hvidx == sh29a & sh29a != . & sh29a1 == 2  // Person 01, private sector only
replace tb_treatment_location = 4 if hvidx == sh29a & sh29a != . & sh29a1 == 3  // Person 01, both sectors

replace tb_treatment_location = 1 if hvidx == sh29a & sh29a != . & sh29b1 == 0  // Person 04, No Treatment
replace tb_treatment_location = 2 if hvidx == sh29b & sh29b != . & sh29b1 == 1  // Person 02, public sector only
replace tb_treatment_location = 3 if hvidx == sh29b & sh29b != . & sh29b1 == 2  // Person 02, private sector only
replace tb_treatment_location = 4 if hvidx == sh29b & sh29b != . & sh29b1 == 3  // Person 02, both sectors

replace tb_treatment_location = 1 if hvidx == sh29a & sh29a != . & sh29c1 == 0  // Person 04, No Treatment
replace tb_treatment_location = 2 if hvidx == sh29c & sh29c != . & sh29c1 == 1  // Person 03, public sector only
replace tb_treatment_location = 3 if hvidx == sh29c & sh29c != . & sh29c1 == 2  // Person 03, private sector only
replace tb_treatment_location = 4 if hvidx == sh29c & sh29c != . & sh29c1 == 3  // Person 03, both sectors

replace tb_treatment_location = 1 if hvidx == sh29a & sh29a != . & sh29d1 == 0  // Person 04, No Treatment
replace tb_treatment_location = 2 if hvidx == sh29d & sh29d != . & sh29d1 == 1  // Person 04, public sector only
replace tb_treatment_location = 3 if hvidx == sh29d & sh29d != . & sh29d1 == 2  // Person 04, private sector only
replace tb_treatment_location = 4 if hvidx == sh29d & sh29d != . & sh29d1 == 3  // Person 04, both sectors


// Set tb_treatment_location to 8 if the response is "don't know"
replace tb_treatment_location = . if sh28 == 1 & (sh29a1 == 8 | sh29b1 == 8 | sh29c1 == 8 | sh29d1 == 8)





**********************************
*** DISABILITY ***
**********************************

clonevar disability_hh = sh31 //Does any member of this household including you have any disability

// Generate a new variable to indicate if the individual has disability
gen has_disability = 0
// For each individual, check if their line number appears in the disability cases
// Check for each person ( hvidx contains the line numbers)
replace has_disability = 1 if (hvidx == sh33a & sh33a != .) | (hvidx == sh33b & sh33b != .) ///
                                | (hvidx == sh33c & sh33c != .) | (hvidx == sh33d & sh33d != .)


								
// Generate a new numeric variable to indicate disability type
gen disability_type = .  // Create a numeric variable and initialize to missing

// If no one has TB, set treatment_location to missing value
replace disability_type = . if has_disability == 0

// Check treatment locations based on individuals' line numbers
replace disability_type = 1 if hvidx == sh33a & sh33a != . & sh33a1a == 1   // Person 01, Hearing Disability
replace disability_type = 2 if hvidx == sh33a & sh33a != . & sh33a1b == 1   // Person 01, Speech
replace disability_type = 3 if hvidx == sh33a & sh33a != . & sh33a1c == 1   // Person 01, Visual
replace disability_type = 4 if hvidx == sh33a & sh33a != . & sh33a1d == 1   // Person 01, Mental
replace disability_type = 5 if hvidx == sh33a & sh33a != . & sh33a1e == 1   // Person 01, Locomotor
replace disability_type = 6 if hvidx == sh33a & sh33a != . & sh33a1x == 1   // Person 01, Other


replace disability_type = 1 if hvidx == sh33b & sh33b != . & sh33b1a == 1   // Person 02, Hearing Disability
replace disability_type = 2 if hvidx == sh33b & sh33b != . & sh33b1b == 1   // Person 02, Speech
replace disability_type = 3 if hvidx == sh33b & sh33b != . & sh33b1c == 1   // Person 02, Visual
replace disability_type = 4 if hvidx == sh33b & sh33b != . & sh33b1d == 1   // Person 02, Mental
replace disability_type = 5 if hvidx == sh33b & sh33b != . & sh33b1e == 1   // Person 02, Locomotor
replace disability_type = 6 if hvidx == sh33b & sh33b != . & sh33b1x == 1   // Person 02, Other


replace disability_type = 1 if hvidx == sh33c & sh33c != . & sh33c1a == 1   // Person 03, Hearing Disability
replace disability_type = 2 if hvidx == sh33c & sh33c != . & sh33c1b == 1   // Person 03, Speech
replace disability_type = 3 if hvidx == sh33c & sh33c != . & sh33c1c == 1   // Person 03, Visual
replace disability_type = 4 if hvidx == sh33c & sh33c != . & sh33c1d == 1   // Person 03, Mental
replace disability_type = 5 if hvidx == sh33c & sh33c != . & sh33c1e == 1   // Person 03, Locomotor
replace disability_type = 6 if hvidx == sh33c & sh33c != . & sh33c1x == 1   // Person 03, Other


replace disability_type = 1 if hvidx == sh33d & sh33d != . & sh33d1a == 1   // Person 04, Hearing Disability
replace disability_type = 2 if hvidx == sh33d & sh33d != . & sh33d1b == 1   // Person 04, Speech
replace disability_type = 3 if hvidx == sh33d & sh33d != . & sh33d1c == 1   // Person 04, Visual
replace disability_type = 4 if hvidx == sh33d & sh33d != . & sh33d1d == 1   // Person 04, Mental
replace disability_type = 5 if hvidx == sh33d & sh33d != . & sh33d1e == 1   // Person 04, Locomotor
replace disability_type = 6 if hvidx == sh33d & sh33d != . & sh33d1x == 1   // Person 04, Other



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

gen curr_member_attending = .  // Member attended school during current school year
replace curr_member_attending = 0 if hv121 == 0 // "No"
replace curr_member_attending = 1 if hv121 == 2 // "Attended at some time"
replace curr_member_attending = 2 if hv121 == 1 // "Currently attending"


clonevar curr_member_edulevel  = hv122 // Educational level during current school year
replace curr_member_edulevel = . if hv122 == 8 //Replacing don't know

clonevar curr_member_eduyears  = hv124 // Education in single years - current school year
replace curr_member_eduyears = . if hv124 == 98 //Replacing don't know

clonevar preschool_attendace = sh17 // Currently attending preschool
replace preschool_attendace = . if sh17 == 8 //Replacing don't know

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


// Merge Child Nutrition Data prepared by OPHI
/*
Variables:
underweight: MPI criteria
stunting: MPI criteria
wasting: MPI criteria

underweight_u: Destitution criteria
stunting_u: Destitution criteria
wasting_u: Destitution criteria

*/
merge 1:1 ind_id using "$path_in/cdta/IND19-21_PR_child.dta"   // child under 5
drop _merge



********************************************************************************
**# Step 1.9 CHILD MORTALITY VARIABLES
********************************************************************************

// Merge Child Mortality data prepared by OPHI

/*
Variables
1. women_bh "female with birth history" 
2. childu18_died_per_wom_5y "total under 18 death for each women in the last 5 years"
3. age_death "Age of child when they died"
4. child_died "//1=child dead; 0=child alive"
*/
merge 1:1 ind_id using "$path_in/cdta/IND19-21_BR.dta"  	 // bh recode
drop _merge



keep hh_id            		/// Index Variables
ind_id                		/// // 
age                   		/// // Demographic Variables
sex                   		///
hhsize                		///
marital               		///
religion_hh           		///
caste_hh              		///
area                  		///
region                		///
region_01                	///
district              		///
relationship          		///
num_children          		///
hh_head_sex           		///
hh_head_age           		///
headship					///
rel_struct            		///
num_deaths_hh         		///
hh_structure          		///
resd_status           		///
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
floor_source   				///
wall_source 				///
roof_source   				///
house_type    				///
cooking_fuel   				///
food_cook_location   		///
kitchen_seproom   			///
stove_type					///
kitchen_ventalation   		///
kitchen_disposal			///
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
tuberculosis_hh   			/// // Health Variables
has_tuberculosis   			///
tb_treatment_location  	    ///
disability_hh				///
has_disability   			///
disability_type   			///
edu_years   				/// // Education Variables
edu_level   				///
edu_level   				///
edu_highest_year   			///
curr_member_attending   	///
curr_member_edulevel		///
curr_member_eduyears   		///
preschool_attendace   		///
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
underweight   				///
stunting   					///
wasting   					///
women_bh   					/// // Nutrition Variables
childu18_died_per_wom_5y   	///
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
save "$path_in/processed_data/FILTERED_HOUSEHOLD_RECODE_DATA.dta", replace
export delimited using "$path_in/processed_data/FILTERED_HOUSEHOLD_RECODE_DATA.csv", replace





// save "test.dta", replace








