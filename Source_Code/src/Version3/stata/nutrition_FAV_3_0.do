********************************************************************************
/*
Citation:
Oxford Poverty and Human Development Initiative (OPHI), University of Oxford. 
Global Multidimensional Poverty Index 2023 - India DHS 2019-2021 [STATA do-file]. 
Available from OPHI website: http://ophi.org.uk/  

For further queries, contact: ophi@qeh.ox.ac.uk
*/
********************************************************************************

clear all 
set more off
set maxvar 10000


global path_in "../../../DATA/India-DHS-2019-21" 	      // folder path
global path_out "cdta"
global path_ado "ado"


********************************************************************************
*** Data preparation 
********************************************************************************
		
/* NOTE: India DHS (NFHS) 2019-21: Height and weight were measured for all 
children age 0-59 months, women age 15-49, and a subsample of men age 15-54 who
were selected in the state module (p.4). */ 


********************************************************************************
**# Step 1.1 CHILD UNDER 5
********************************************************************************

use "$path_in/IAPR7EDT/IAPR7EFL.DTA", clear 

gen double ind_id = hv001*1000000 + hv002*100 + hvidx 
format ind_id %20.0g



*** Eligible children ***
tab hv120,miss	
	//224,349 children are eligible for measurement. 	
count if hc1!=.
	//224,349 children have information on age in months
tab hv105 if hc1!=.
	//All are within the 5 year age group.
tab hc13 if hv120==1, miss
	//213,902 (95.34%) of the 224,349 children have been measured.
tab hc13 if hc3<=9990, miss
tab hc13 if hc2<=9990, miss

gen child_nutr = (hv120==1)
keep if child_nutr==1
count	
	// 224,349 children under 5		
	
	
*** Variable: SEX (1=male; 2=female) ***
desc hc27 hv104
compare hc27 hv104
clonevar gender = hc27
tab gender


*** Variable: AGE ***
tab hc1, miss 
clonevar age_months = hc1  
sum age_months

gen mdate = mdy(hc18, hc17, hc19)
gen bdate = mdy(hc30, hc16, hc31) if hc16 <= 31
	//Calculate birth date in days from date of interview
replace bdate = mdy(hc30, 15, hc31) if hc16 > 31 
	//If date of birth of child has been expressed as more than 31, we use 15
gen age = (mdate-bdate)/30.4375 
	//Calculate age in months with days expressed as decimals
sum age
replace age = age_months if age<0 | age==.

gen  str6 ageunit = "months" 
lab var ageunit "months"

	
*** Variable: BODY WEIGHT (KILOGRAMS) ***
codebook hc2, tab (9999)
gen	weight = hc2/10 
tab hc2 if hc2>9990, miss nol   
replace weight = . if hc2>=9990 
tab	hc13 if hc2>=9990 | hc2==., miss 
sum weight


*** Variable: HEIGHT (CENTIMETERS)
codebook hc3, tab (9999)
gen	height = hc3/10 
tab hc3 if hc3>9990, miss nol   
replace height = . if hc3>=9990 
tab	hc13 if hc3>=9990 | hc3==., miss 
sum height


*** Variable: MEASURED STANDING/LYING DOWN ***	
codebook hc15
gen measure = "l" if hc15==1 
replace measure = "h" if hc15==2 
replace measure = " " if hc15==9 | hc15==0 | hc15==. 
tab measure

*** Variable: OEDEMA ***
gen  oedema = "n"  

*** Variable: SAMPLING WEIGHT ***
gen  sw = 1	


*** z-score ***
adopath + "$path_ado/igrowup_update"
gen str100 reflib = "$path_ado/igrowup_update"
lab var reflib "Directory of reference tables"
gen str100 datalib = "$path_out" 
lab var datalib "Directory for datafiles"
gen str30 datalab = "children_nutri_ind" 
lab var datalab "Working file"
	
igrowup_restricted reflib datalib datalab gender age ageunit weight height ///
measure oedema sw

use "$path_out/children_nutri_ind_z_rc.dta", clear 

	
gen weight_for_age_z_score = _zwei
gen height_for_age_z_score = _zlen
gen bmi_for_age_z_score    = _zwfl


count if _fwei==1 | _flen==1 	
	//Extreme z-scores which are biologically implausible replaced: 5,757 obs. 
 

// keep ind_id child_nutr underweight* stunting* wasting* 
// order ind_id child_nutr underweight* stunting* wasting* 

keep ind_id child_nutr weight_for_age_z_score height_for_age_z_score bmi_for_age_z_score
order ind_id child_nutr weight_for_age_z_score height_for_age_z_score bmi_for_age_z_score


sort ind_id
save "$path_out/IND19-21_PR_child.dta", replace

	
// 	//Erase files from folder:
// erase "$path_out/children_nutri_ind_z_rc.xls"
// erase "$path_out/children_nutri_ind_prev_rc.xls"
// erase "$path_out/children_nutri_ind_z_rc.dta"




********************************************************************************
**# BMI-FOR-AGE
*** (girls 5-19 years)
********************************************************************************

use "$path_in/IAPR7EDT/IAPR7EFL.DTA", clear
		
gen double ind_id = hv001*1000000 + hv002*100 + hvidx 
format ind_id %20.0g


*** Identify anthropometric sample for girls
count if hv105>=5 & hv105<=19 & hv104==2 
tab shbsel if hv105>=5 & hv105<=19 & hv104==2, m
keep if hv105>=5 & hv105<=19 & hv104==2 
count
	//Total girls 5-19 years: 383,784


*** Variable: SEX ***
codebook hv104, tab (9)
clonevar gender = hv104
	//2:female 


*** Variable: AGE ***
lookfor hv807c hv008 ha32
gen age_month = hv807c - ha32
lab var age_month "Age in months, girls 5-19 years"
sum age_month
count if age_month > 228
	/* For 23,353 girls, we find that the age in months is 
	beyond 228 months. In this secton, while calculating the 
	z-scores, these cases will be excluded. However, in section 2.3, 
	we will take the BMI information of these girls. */

	
*** Variable: AGE UNIT ***
gen str6 ageunit = "months" 
lab var ageunit "Months"

			
*** Variable: BODY WEIGHT (KILOGRAMS) ***
codebook ha2, tab (9999)
count if ha2>9990 
tab ha13 if ha2>9990, miss
gen weight = ha2/10 if ha2<9990
sum weight


*** Variable: HEIGHT (CENTIMETERS)	
codebook ha3, tab (9999)
count if ha3>9990 
tab ha13 if ha3>9990, miss
gen height = ha3/10 if ha3<9990
sum height


*** Variable: OEDEMA
gen oedema = "n"  


*** Variable: SAMPLING WEIGHT ***
gen sw = 1


*** z-score ***
adopath + "$path_ado/who2007_stata"		
gen str100 reflib = "$path_ado/who2007_stata"
lab var reflib "Directory of reference tables"
gen str100 datalib = "$path_out" 
lab var datalib "Directory for datafiles"
gen str30 datalab = "girl_nutri_ind" 
lab var datalab "Working file"
	
who2007 reflib datalib datalab gender age_month ageunit weight height oedema sw

use "$path_out/girl_nutri_ind_z.dta", clear 
	
gen	z_bmi = _zbfa
replace z_bmi = . if _fbfa==1 
lab var z_bmi "z-score bmi-for-age"

	//Retain relevant variables:
gen girl_PR=1 	
keep ind_id girl_PR age_month z_bmi
order ind_id girl_PR age_month z_bmi
sort ind_id
save "$path_out/IND19-21_PR_girls.dta", replace
 	

	//Erase files from folder:
// erase "$path_out/girl_nutri_ind_z.xls"
// erase "$path_out/girl_nutri_ind_prev.xls"
// erase "$path_out/girl_nutri_ind_z.dta"




********************************************************************************
**# BMI-FOR-AGE 
*** (boys 5-19 years)
********************************************************************************

use "$path_in/IAPR7EDT/IAPR7EFL.DTA", clear

gen double ind_id = hv001*1000000 + hv002*100 + hvidx 
format ind_id %20.0g
label var ind_id "Individual ID"


*** Identify anthropometric sample for boys
count if hv105>=5 & hv105<=19 & hv104==1 
count if hv105>=5 & hv105<=19 & hv104==1 & hv027==1 
tab shbsel hv027 if hv105>=5 & hv105<=19 & hv104==1, miss
keep if hv105>=5 & hv105<=19 & hv104==1 & hv027==1 
count
	//Total boys 5-19 years:  60,197

	
*** Variable: SEX ***
codebook hv104, tab (9)
clonevar gender = hv104
	//1: male; 2:female 


*** Variable: AGE ***
gen age_month_b = hv807c - hb32
lab var age_month_b "Age in months, boys 5-19 years"
sum age_month_b
count if age_month_b > 228	
	/* For 3,101 boys, we find that the age in months is beyond 
	228 months. In this secton, while calculating the z-scores, 
	these cases will be excluded. However, in section 2.3, we 
	will take the BMI information of these boys. */

	
*** Variable: AGE UNIT ***
gen str6 ageunit = "months" 
lab var ageunit "Months"

			
*** Variable: BODY WEIGHT (KILOGRAMS) ***
codebook hb2, tab (9999)
count if hb2>9990 
tab hb13 if hb2>9990, miss
gen weight = hb2/10 if hb2<9990	
sum weight


*** Variable: HEIGHT (CENTIMETERS)	
codebook hb3, tab (9999)
count if hb3>9990 
tab hb13 if hb3>9990, miss
gen height = hb3/10 if hb3<9990
sum height


*** Variable: OEDEMA
gen oedema = "n"  


*** Variable: SAMPLING WEIGHT ***
gen sw = 1


*** z-score ***	
adopath + "$path_ado/who2007_stata"		
gen str100 reflib = "$path_ado/who2007_stata"
lab var reflib "Directory of reference tables"
gen str100 datalib = "$path_out" 
lab var datalib "Directory for datafiles"
gen str30 datalab = "boy_nutri_ind" 
lab var datalab "Working file"
	

who2007 reflib datalib datalab gender age_month_b ageunit weight height oedema sw


use "$path_out/boy_nutri_ind_z.dta", clear 
	
gen	z_bmi_b = _zbfa
replace z_bmi_b = . if _fbfa==1 
lab var z_bmi_b "z-score bmi-for-age"


gen boy_PR=1 
	//Identification variable for boys 5-19 years in PR recode: 20,087 


	//Retain relevant variables:	
keep ind_id boy_PR age_month_b z_bmi_b
order ind_id boy_PR age_month_b z_bmi_b
sort ind_id
save "$path_out/IND19-21_PR_boys.dta", replace
 	

	//Erase files from folder:
// erase "$path_out/boy_nutri_ind_z.xls"
// erase "$path_out/boy_nutri_ind_prev.xls"
// erase "$path_out/boy_nutri_ind_z.dta"




********************************************************************************
**# PR - HOUSEHOLD MEMBER'S RECODE 
********************************************************************************

use "$path_in/IAPR7EDT/IAPR7EFL.DTA", clear


gen double hh_id = hv001*10000 + hv002 
format hh_id %20.0g
label var hh_id "household id"



gen double ind_id = hv001*1000000 + hv002*100 + hvidx 
format ind_id %20.0g
label var ind_id "individual id"



sort hh_id ind_id


bys hh_id: gen id = _n
count if id==1			// 636,189 hh - matches report





********************************************************************************
**# DATA MERGING 
******************************************************************************** 
 

merge 1:1 ind_id using "$path_out/IND19-21_PR_girls.dta"   	// girls 5-19 y
ta girl_PR shbsel if hv105>=5 & hv105<=19 & hv104==2, m col
drop _merge
erase "$path_out/IND19-21_PR_girls.dta"	
	

merge 1:1 ind_id using "$path_out/IND19-21_PR_boys.dta"		// boys 5-19 y
ta boy_PR hv027 if hv105>=5 & hv105<=19 & hv104==1, m col
drop _merge
erase "$path_out/IND19-21_PR_boys.dta"	


merge 1:1 ind_id using "$path_out/IND19-21_PR_child.dta"   // child under 5
ta hv120, m
ta hc13 if hv120==1, m
drop _merge
erase "$path_out/IND19-21_PR_child.dta"


sort ind_id


keep 					///
ind_id    				///
hh_id    				///
child_nutr    			///
weight_for_age_z_score  ///
height_for_age_z_score  ///
bmi_for_age_z_score     ///
girl_PR    				///
age_month    			///
z_bmi    				///
boy_PR    				///
age_month_b    			///
z_bmi_b    				///



save "$path_in/processed_data/nutrition_FAV_3_0.dta", replace






