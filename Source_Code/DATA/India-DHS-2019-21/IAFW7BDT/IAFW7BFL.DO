infile using "C:\USERS\21429\ICF\DATA ARCHIVE - DOCUMENTS\EXPORT MENU\IA7B\IAFW7BFL.dct"

label variable phase    "Phase"
label variable fw101    "Fieldworker code"
label variable fw000    "Country code and phase"
label variable fw102    "Fieldworker state of residence"
label variable fw103    "Fieldworker type of place of residence"
label variable fw104    "Fieldworker age"
label variable fw105    "Fieldworker sex"
label variable fw106    "Fieldworker marital status"
label variable fw107    "Fieldworker number of living children"
label variable fw108    "Fieldworker ever had a child who died"
label variable fw109    "Level of education attended"
label variable fw110    "Grade completed"
label variable fw111    "Fieldworker religion"
label variable fw112    "Fieldworker caste or tribe"
label variable fw112a   "Fieldworker caste/tribe name"
label variable fw112b   "Do you belong to a scheduled caste, a scheduled tribe, other backward class, or "
label variable fw113a   "Assamese"
label variable fw113b   "Bengali"
label variable fw113c   "Gujarati"
label variable fw113d   "Hindi"
label variable fw113e   "Kannada"
label variable fw113f   "Kashmiri"
label variable fw113g   "Konkani"
label variable fw113h   "Malayalam"
label variable fw113i   "Manipuri"
label variable fw113j   "Marathi"
label variable fw113k   "Nepali"
label variable fw113l   "Oriya"
label variable fw113m   "Punjabi"
label variable fw113n   "Sindhi"
label variable fw113o   "Tamil"
label variable fw113p   "Telugu"
label variable fw113q   "Urdu"
label variable fw113r   "English"
label variable fw113s   "Garo"
label variable fw113t   "Khasi"
label variable fw113u   "Mizo"
label variable fw113x   "Other"
label variable fw113y   "No other language"
label variable fw113xo  "Other language spoken by fieldworker (specify)"
label variable fw114    "Fieldworker's mother tongue/native language"
label variable fw114o   "Fieldworker mother tongue Other (Specify)"
label variable fw115    "Has fieldworker ever worked on a NFHS"
label variable fw116    "Has fieldworker ever worked on any other survey"
label variable fw117    "Was fieldworker working for agency at the time employed for NFHS"
label variable fw118    "Is fieldworker a permanent or temporary employee of agency"

#delimit ;
label define FW102   
     1 "[AS] Assam"
     2 "[BN] Bihar (North)"
     3 "[BS] Bihar (South)"
     4 "[NL] Nagaland"
     5 "[MN] Manipur"
     6 "[ML] Meghalaya"
     7 "[MZ] Mizoram"
     8 "[SK] Sikkim"
     9 "[TR] Tripura"
    10 "[TG] Telangana"
    11 "[AP] Andhra Pradesh & AN"
    12 "[GE] Gujarat (East)"
    13 "[GW] Gujarat (West) Daman Diu & Dadra Nagar Haweli"
    14 "[HP] Himachal Pradesh"
    15 "[JK] Jammu & Kashmir"
    16 "[KA] Karnataka"
    17 "[GA] Goa"
    18 "[KL] Kerala & Lakshadweep"
    19 "[ME] Maharashtra (East)"
    20 "[MW] Maharashtra (West)"
    21 "[WB] West Bengal"
    22 "[AR] Arunachal Pradesh"
    23 "[CT] Chattishgarh"
    24 "[JH] Jharkhand"
    25 "[YE] Madhya Pradesh (East)"
    26 "[YW] Madhya Pradesh (West)"
    27 "[OR] Odisha"
    28 "[RJ] Rajasthan (East)"
    29 "[UE] Uttar Pradesh (Eastern)"
    30 "[UW] Uttar Pradesh (Western)"
    31 "[UC] Uttar Pradesh (Central)"
    32 "[UT] Uttrakhand"
    33 "[HR] Haryana"
    34 "[DL] NCT of Delhi"
    35 "[PB] Punjab & Chandigarh"
    36 "[TN] Tamil Nadu and Puducherry"
    37 "[RW] Rajasthan (West)"
;
label define FW103   
     1 "City"
     2 "Town"
     3 "Rural"
;
label define FW105   
     1 "Male"
     2 "Female"
     9 "Sex not given"
;
label define FW106   
     1 "Currently married"
     2 "Living with a man/woman"
     3 "Widowed"
     4 "Divorced"
     5 "Separated"
     6 "Never married or lived with a man/woman"
;
label define FW108   
     1 "Yes"
     2 "No"
;
label define FW109   
     1 "Primary"
     2 "Secondary"
     3 "Higher"
;
label define FW111   
     1 "Hindu"
     2 "Muslim"
     3 "Christian"
     4 "Sikh"
     5 "Buddhist / Neo-Buddhist"
     6 "Jain"
     7 "Jewish"
     8 "Parsi / Zoroastrian"
     9 "No religion"
    96 "Other"
;
label define FW112   
   991 "Caste"
   992 "Tribe"
   993 "No caste / tribe"
   998 "Don't know"
;
label define FW112B  
     1 "Scheduled caste"
     2 "Scheduled tribe"
     3 "OBC"
     4 "None of them"
     8 "Don't know"
;
label define FW114   
     1 "Assamese"
     2 "Bengali"
     3 "Gujarati"
     4 "Hindi"
     5 "Kannada"
     6 "Kashmiri"
     7 "Konkani"
     8 "Malayalam"
     9 "Manipuri"
    10 "Marathi"
    11 "Nepali"
    12 "Oriya"
    13 "Punjabi"
    14 "Sindhi"
    15 "Tamil"
    16 "Telugu"
    17 "Urdu"
    18 "English"
    19 "Garo"
    20 "Khasi"
    21 "Mizo"
    96 "Other"
;
label define FW115   
     1 "Yes"
     2 "No"
;
label define FW116   
     1 "Yes"
     2 "No"
;
label define FW117   
     1 "Yes"
     2 "No"
;
label define FW118   
     1 "Permanent"
     2 "Temporary"
;

#delimit cr
label values fw102    FW102   
label values fw103    FW103   
label values fw105    FW105   
label values fw106    FW106   
label values fw108    FW108   
label values fw109    FW109   
label values fw111    FW111   
label values fw112    FW112   
label values fw112b   FW112B  
label values fw114    FW114   
label values fw115    FW115   
label values fw116    FW116   
label values fw117    FW117   
label values fw118    FW118   
