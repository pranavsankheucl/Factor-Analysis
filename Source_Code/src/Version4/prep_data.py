import pandas as pd
import numpy as np
from datetime import datetime
import os
from itertools import combinations
import time
import utils

# Global paths
path_in = "../../DATA/Unit level data of TUS 2019/"   # folder path

#********************************************************************************
# 1: Functions for Importing and Processing Data
#********************************************************************************


def read_block_1_2_9():

    filename = "LEVEL - 01(Blocks 1, 2 and 9).dta"
    filepath = path_in + filename

    df = pd.read_stata(filepath, convert_categoricals=False)
    


