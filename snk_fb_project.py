import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np

#loading custom leaderboard data, all pitchers who have thrown an MLB pitch since statcast started in 2015
#individual seasons separated
main_df = pd.read_csv('data/statcast_snk_fb.csv') 

#dropping columns with too much null data (bat tracking metrics which started in 2024)
main_df.drop(columns=['avg_swing_speed', 'fast_swing_rate',
       'blasts_contact', 'blasts_swing', 'squared_up_contact',
       'squared_up_swing', 'swords', 'attack_angle', 'attack_direction'], inplace=True)

#cutting rows with >1000 pitches in a season, which qualifies pitchers for metrics leaderboards
qual_df = main_df[main_df['n'] > 1000]
qual_df['n'].describe() #testing to make sure code runs properly


#removing nulls from pitch frequency. In this dataframe null is equivalent to zero
# qual_df['n_ff_formatted'].fillna(0)
# qual_df['n_si_formatted'].fillna(0, inplace=True)
# qual_df['n_fc_formatted'].fillna(0, inplace=True)
cols = ['n_si_formatted', 'n_fc_formatted', 'n_ff_formatted']
qual_df[cols] = qual_df[cols].fillna(0)
#building a fxn to sort pitchers into categories of fastball types
def classify_pitcher(row):
    ff = row['n_ff_formatted']
    si = row['n_si_formatted']
    fc = row['n_fc_formatted']
    
    if ff > (si + fc) + 10: #10 used as an arbitrary buffer for 2 fastball guys
        return 'fourseam'   #ie, pitcher who throws 40% ff and 30% si is a 2 fastball pitcher, even without a cutter
    elif si > (ff + fc) + 10:
        return 'sinker'
    elif fc > (si + ff) + 10:
        return 'cutter'
    else:
        return 'multifastball'

# Apply the function across every row (axis=1)
qual_df['pitcher_type'] = qual_df.apply(classify_pitcher, axis=1)


#Building plots of how these groups pitchers differ in varying metrics
#counts of pitcher types
sns.countplot(data = qual_df, 
              x = 'pitcher_type', 
              palette = 'viridis') #value counts of pitcher type
plt.title('Barrel% By Individual Pitcher Seasons By Primary Fastball Type\n(MLB 2015-2026, min 1000 pitches)')
plt.xlabel('Fastball Type')
plt.show()

#xwoba
sns.boxplot(data=qual_df,x='pitcher_type',y='xwoba', palette = 'viridis')
plt.title('Individual Pitcher Seasons by Primary Fastball Type\n(MLB 2015-2026, min 1000 pitches)')
plt.axhline(y=.320, linestyle='--',color = 'darkorange',label='League Wide xwOBA')
plt.xlabel('Fastball Type')
plt.ylabel('xWoba Allowed')
plt.legend()
plt.show()

#Barrel Rate
sns.boxplot(data=qual_df,x='pitcher_type',y='barrel_batted_rate', palette = 'viridis')
plt.title('Individual Pitcher Seasons by Primary Fastball Type\n(MLB 2015-2026, min 1000 pitches)')
plt.axhline(y=7.9, linestyle='--',color = 'darkorange',label='League Wide Barrel%')
plt.xlabel('Fastball Type')
plt.ylabel('Barrel% Allowed')
plt.legend()
plt.show()

#Ground Ball, line drive, and fly ball rate
#Creating new datapoints with new data fram
median_gb_df = (qual_df.groupby(['year', 'pitcher_type'])['groundballs_percent'].median().reset_index())
median_fb_df = (qual_df.groupby(['year', 'pitcher_type'])['flyballs_percent'].median().reset_index())
median_ld_df = (qual_df.groupby(['year', 'pitcher_type'])['linedrives_percent'].median().reset_index())
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 12), sharex=True)
plt.suptitle('Median Batted Ball Rate Data grouped by Pitcher Type\n(MLB 2015-2026, min 1000 pitches)')
#Ground Ball
sns.lineplot(
    data=median_gb_df, 
    x='year', 
    y='groundballs_percent', 
    hue='pitcher_type',   
    marker='o',          
    ax=ax1
)
#Line Drive
sns.lineplot(
    data=median_ld_df, 
    x='year', 
    y='linedrives_percent', 
    hue='pitcher_type',   
    marker='o',          
    ax=ax2,
    legend=False
)
#Fly Ball
sns.lineplot(
    data=median_fb_df, 
    x='year', 
    y='flyballs_percent', 
    hue='pitcher_type',   
    marker='o',          
    ax=ax3,
    legend = False
)
ax1.grid(True)
ax2.grid(True)
ax3.grid(True)
ax1.set_ylabel('Ground Ball Rate')
ax2.set_ylabel('Line Drive Rate')
ax3.set_ylabel('Fly Ball Rate')
ax1.set_ylim(15,55)
ax2.set_ylim(15,55)
ax3.set_ylim(15,55)
plt.xlabel('Season')
plt.show()
#Zone Whiff Percentage/Whiff Percentage by pitcher type and velocity

#Adding row for avg fastball velocity
def fastball_velo(row):
    ff = row['ff_avg_speed']
    si = row['si_avg_speed']
    fc = row['fc_avg_speed']
    
    return max(ff,si,fc)

# Apply the function across every row (axis=1)
qual_df['fastball_velo'] = qual_df.apply(fastball_velo, axis=1)
#scale average fastball velocity with whiff metrics (total/in zone)
sns.boxplot(data=qual_df,x='pitcher_type',y='whiff_percent', palette = 'viridis')
plt.title('Boxplot of Whiff Rates by Primary Fastball Type\n(MLB 2015-2026, min 1000 pitches)')
plt.axhline(y=25, linestyle='--',color = 'darkorange',label='Avg League Whiff% During Years Included')
plt.xlabel('Fastball Type')
plt.ylabel('Whiff Rate Against')
plt.legend()
plt.show()

#scatterplot of velos vs whiff rates colored by pitcher type
sns.scatterplot(data = qual_df,
                x='fastball_velo',
                y='whiff_percent',
                hue = 'pitcher_type')
plt.xlabel('Avg Fastball Velocity (mph)')
plt.ylabel('Whiff% Against')
plt.title('Whiff Percentage by Fastball Type and Velocity')
plt.legend()
plt.show()

#too cluttered, creating a heatmap with velo bins and pitcher types
qual_df['velo_bin'] = np.floor(qual_df['fastball_velo'])
plt.figure(figsize=(20,6))
whiff_pivot = qual_df.pivot_table(
    index='pitcher_type',
    columns='velo_bin',
    values='whiff_percent',
    aggfunc='mean'  #average whiff rate per bucket
)
league_avg_whiff = 25.0
sns.heatmap(
    whiff_pivot,
    annot=True,  
    fmt = '.1f',
    cmap='coolwarm', 
    center = league_avg_whiff 
)
plt.title('Mean Whiff Rate By Avg Fastball Velocity and Preferred Fastball Type')
plt.xlabel('Preferred Fastball Type')
plt.ylabel('Avg Fastball Velocity')
plt.show()