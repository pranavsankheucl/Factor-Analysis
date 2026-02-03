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
**#  BIRTH RECODE 
*** (female 15-49 years who ever gave birth)  
********************************************************************************

use "$path_in/IABR7EDT/IABR7EFL.DTA", clear
	
gen double ind_id = v001*1000000 + v002*100 + v003 
format ind_id %20.0g
label var ind_id "individual id"


gen women_bh = 1 
lab var women_bh "female with birth history" 


desc b3 b7 v008	
gen date_death = b3 + b7
	//Date of death = date of birth (b3) + age at death (b7)
gen mdead_svy = v008 - date_death
	//Months dead from survey = Date of interview (v008) - date of death
gen ydead_svy = mdead_svy/12
lab var ydead_svy "total years dead from svy year"	

	
gen age_death = b7	
label var age_death "age at death (months)"
tab age_death, miss

	
codebook b5, tab (9)	
gen child_died = 1 if b5==0
	//1=child dead; 0=child alive
replace child_died = 0 if b5==1
replace child_died = . if b5==.
lab define lab_died 1 "child has died" 0 "child is alive"
lab values child_died lab_died
tab b5 child_died, miss


	/* For each woman, sum the number of children who died and compare to 
	the number of sons/daughters whom they reported have died. */
bysort ind_id: egen tot_child_died = sum(child_died) 
egen tot_child_died_2 = rsum(v206 v207)
	//v206: sons who have died; v207: daughters who have died	
compare tot_child_died tot_child_died_2
	//India DHS 2019-21: the figures are identical. 

			
	//Identify child under 18 mortality in the last 5 years
gen child18_died = child_died 
replace child18_died=0 if age_death>=216 & age_death!=.
label define lab_u18died 1 "child u18 has died" 0 "child is alive/died but older"
label values child18_died lab_u18died
ta child18_died, m	
			
bysort ind_id: egen tot_child18_died_5y=sum(child18_died) if ydead_svy<=5
	/*Total number of children under 18 who died in the past 5 years 
	prior to the interview date */	
	
replace tot_child18_died_5y=0 if tot_child18_died_5y==. & tot_child_died>=0 & tot_child_died!=.
	/*All children who are alive or who died longer than 5 years from the 
	interview date are replaced as '0'*/
	
replace tot_child18_died_5y=. if child18_died==1 & ydead_svy==.
	//Replace as '.' if there is no information on when the child died  

tab tot_child_died tot_child18_died_5y, miss

bysort ind_id: egen childu18_died_per_wom_5y = max(tot_child18_died_5y)
lab var childu18_died_per_wom_5y "total under 18 death for each women in the last 5 years"
	

	//Keep one observation per women
bysort ind_id: gen id=1 if _n==1
keep if id==1
drop id
duplicates report ind_id 

	
	//Retain relevant variables
keep ind_id women_bh childu18_died_per_wom_5y 
order ind_id women_bh childu18_died_per_wom_5y
sort ind_id
save "$path_out/IND19-21_BR.dta", replace	




********************************************************************************
**# WOMEN's RECODE  
*** (eligible female 15-49 years)
********************************************************************************

use "$path_in/IAIR7EDT/IAIR7EFL.DTA", clear


gen double ind_id = v001*1000000 + v002*100 + v003 
format ind_id %20.0g
label var ind_id "Individual ID"

duplicates report ind_id

tab v012, miss
codebook v201 v206 v207,tab (999)
	//Mortality question was collected from women 15-49 years.

gen women_IR=1 
	//Id variable for eligible women 15-49 years: 724,115 
	

keep ind_id women_IR v003 v005 v012 v201 v206 v207  
order ind_id women_IR v003 v005 v012 v201 v206 v207 
sort ind_id
save "$path_out/IND19-21_IR.dta", replace	


********************************************************************************
**# MEN'S RECODE  
***(eligible man 15-54 years) 
********************************************************************************

use "$path_in/IAMR7EDT/IAMR7EFL.DTA", clear 
	
gen double ind_id = mv001*1000000 + mv002*100 + mv003 	
format ind_id %20.0g
label var ind_id "Individual ID"

duplicates report ind_id

tab mv012, miss
codebook mv201 mv206 mv207,tab (999)
	/* India DHS 2019-21: Fertility and mortality question 
	was collected from men 15-54 years. */

gen men_MR=1 	
	//Identification variable for observations in MR recode: 101,839 

	
keep ind_id men_MR mv003 mv005 mv012 mv201 mv206 mv207  
order ind_id men_MR mv003 mv005 mv012 mv201 mv206 mv207 
sort ind_id
save "$path_out/IND19-21_MR.dta", replace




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
 

merge 1:1 ind_id using "$path_out/IND19-21_BR.dta"  	 // bh recode
drop _merge
// erase "$path_out/IND19-21_BR.dta"



merge 1:1 ind_id using "$path_out/IND19-21_IR.dta"  	// wom recode
ta women_IR hv117, m col
ta ha65 if hv117==1 & women_IR ==., m
drop _merge
// erase "$path_out/IND19-21_IR.dta"

count if women_bh==1   
count if v201!=0 & v201!=. & women_IR==1
/* note: qc - check if the number of women in BR recode matches the 
number of those who provided birth history information in IR recode. */

count if hv117==1
count if women_bh==1 | v201==0
count if (women_bh==1 | v201==0) & hv117==1
ta v201 if hv117==1, m
ta v201 ha65 if hv117==1, m
/* note: qc - check if the number of women in BR and IR recode who 
provided birth history information matches with the number of eligible 
women identified by hv117. */

/* note: some 3.1% eligible women did not provide information on their birth 
history as they were not interviewed. This will result in missing value 
for the child mortality indicator that we will construct later. */


merge 1:1 ind_id using "$path_out/IND19-21_MR.dta"  	// male recode
ta men_MR hv118 if hv027==1, m col
ta hb65 if hv118==1 & men_MR ==., m
drop _merge
// erase "$path_out/IND19-21_MR.dta"



********************************************************************************
**# CONTROL VARIABLES
********************************************************************************

gen	fem_eligible = (hv117==1) 						// fem eligible for cm
bys	hh_id: egen hh_n_fem_eligible = sum(fem_eligible) 	
gen	no_fem_eligible = (hh_n_fem_eligible==0) 									
lab var no_fem_eligible "hh has no eligible woman"
drop hh_n_fem_eligible 
ta no_fem_eligible, m


gen	male_eligible = (hv118==1)					 // male eligible for cm
bys	hh_id: egen hh_n_male_eligible = sum(male_eligible)  
gen	no_male_eligible = (hh_n_male_eligible==0) 	
lab var no_male_eligible "hh has no eligible man"
drop hh_n_male_eligible
ta no_male_eligible, m

sort hh_id ind_id

********************************************************************************
*** Child Mortality ***
********************************************************************************

codebook v206 v207 mv206 mv207
	/*v206 or mv206: number of sons who have died 
	  v207 or mv207: number of daughters who have died*/
	

egen temp_f = rowtotal(v206 v207), missing
replace temp_f = 0 if v201==0 	 // have never given birth
bys	hh_id: egen child_mortality_f = sum(temp_f), m
lab var child_mortality_f "child mortality reported by woman"
ta child_mortality_f, m
drop temp_f

	
egen temp_m = rowtotal(mv206 mv207), missing
replace temp_m = 0 if mv201==0
bys	hh_id: egen child_mortality_m = sum(temp_m), m
lab var child_mortality_m "child mortality reported by man"
ta child_mortality_m, m
drop temp_m


egen child_mortality = rowmax(child_mortality_f child_mortality_m)
lab var child_mortality "child mortality in a hh"
ta child_mortality, m


*** MPI *** 
/* Householders are not deprived if all eligible women 
in the household reported zero mortality among children 
under 18 in the last 5 years from the survey year. */
************************************************************************
ta childu18_died_per_wom_5y, m	

replace childu18_died_per_wom_5y = 0 if v201==0 
	// elig woman who never ever gave birth 
	
replace childu18_died_per_wom_5y = 0 if no_fem_eligible==1	
	// no elig woman
	
bys hh_id: egen childu18_mortality_5y = sum(childu18_died_per_wom_5y), m
replace childu18_mortality_5y = 0 if childu18_mortality_5y==. & child_mortality==0
	// women has missing value and men reported no death 
lab var childu18_mortality_5y "total u18 child mortality last 5 years"
ta childu18_mortality_5y, m
	



keep 					///
ind_id    				///
hh_id    				///
child_mortality         ///
women_bh				///
childu18_mortality_5y   ///


save "$path_in/processed_data/FAV_3_0/CM_FAV_3_0.dta", replace




