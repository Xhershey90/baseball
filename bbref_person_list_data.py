#This compiles the raw .csv files on Chadwick Bureau's GitHub repository

import pandas as pd

i = 0
people = []
for i in range(10):
    chunk = pd.read_csv(f"https://raw.githubusercontent.com/chadwickbureau/register/refs/heads/master/data/people-{i}.csv")
    people.append(chunk)  
    print(f"done with {i}")

for i in ["a", "b", "c", "d", "e", "f"]:
    chunk = pd.read_csv(f"https://raw.githubusercontent.com/chadwickbureau/register/refs/heads/master/data/people-{i}.csv")
    people.append(chunk)  
    print(f"done with {i}")

people_ref = pd.concat(people) #baseball reference demographic info
people_ref['key_fangraphs'].isna().value_counts()

modern_people_ref = people_ref[people_ref['birth_year'] > 1980]