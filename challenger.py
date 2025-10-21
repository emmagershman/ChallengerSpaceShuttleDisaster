'''
    Emma Gershman
    Spring 2025
    HW 4
'''

# import necessary libraries and functions
import pandas as pd
from lab2 import haversine
import warnings
import matplotlib.pyplot as plt
import numpy as np

# declare constants
FILENAME_STATIONS = "stations.csv"
FILENAME_TEMP = "temp.csv"

def clean_data(filename):
    '''
        Parameters: filename (string)
        Does: reads in file into a dataframe
        Returns: dataframe
    '''
    temp = pd.read_csv(filename, header = None)
    return temp

def filter_data(df, lat_col_name, long_col_name):
    '''
        Parameters: dataframe,
                    name of latitude column (string),
                    name of longitude column (string),
        Does: remove rows with any null/missing data and any lat-long values
              that are 0
        Returns: cleaned dataframe
    '''
    # remove rows with null values
    df = df.dropna(how = "any")
    # remove rows were value in latitude or longitude column is 0
    df = df[(df[lat_col_name] != 0) & (df[long_col_name] != 0)]
    return df

def identify_stations(df, distance_col_name, target_dist):
    '''
        Parameters: dataframe,
                    name of distance column (string),
                    distance value (int)
        Does: filter data to only contain rows with values in the distance
              column that do not exceed the target value
        Returns: filtered dataframe
    '''
    filtered_df = df[df[distance_col_name] <= target_dist]
    return filtered_df

def calculate_distance(df, lat, long, lat_index, long_index, distance_index):
    '''
        Parameters: dataframe,
                    latitude of given location,
                    longitude of given location,
                    index of latitude column,
                    index of longitude column,
                    index of distance column
        Does: calculates distance from given location to each location in the
              dataframe and populates distance column
        Returns: dataframe with distances from given location
    '''
    for i in range(len(df)):
        # call haversine function to determine distance to given location
        temp = haversine(lat, long, df.iloc[i][lat_index],
                         df.iloc[i][long_index])
        # convert from meters to kilometers
        temp /= 1000
        # set value in distance column in dataframe
        df.iloc[i, distance_index] = temp
    return df

def min_temp(df, target_station, target_month, station_col_name,
             month_col_name, temp_col_name):
    '''
        Parameters: dataframe,
                    given station (int),
                    given month (int),
                    name of station column,
                    name of month column,
                    name of temperature column
        Does: filter dataframe to contain only values of
              given station and month
        Returns: minimum temperature at given weather station
                 through given month
    '''
    filtered_df = df[(round(df[station_col_name]) == round(target_station)) &
                     (df[month_col_name] == round(target_month))]
    minimum_temp = filtered_df[temp_col_name].min()
    return minimum_temp

def avg_temp(df, temp_col_name):
    '''
        Parameters: dataframe,
                    name of temperature column (string)
        Does: calculates mean temperature of given dataframe column
    '''
    mean_temp = df[temp_col_name].mean()
    return mean_temp

def plot_mean_temp(df, day_col_name, temp_col_name):
    '''
        Parameters: dataframe,
                    name of day column (string),
                    name of temperature column (string)
        Does: plots the mean temperature at all weather stations in the
              dataframe in the given month
        Returns: nothing
    '''
    dct = {}
    for i in range(31):
        # filter dataframe by day
        curr_df = df[df[day_col_name] == i]
        # determine average temperature on that day and add it to dictionary
        # with day of month as the key
        dct[i] = avg_temp(curr_df, temp_col_name)
    plt.plot(list(dct.keys()), list(dct.values()))
    plt.xlabel("Day")
    plt.ylabel("Temp (in F)")
    plt.title("Mean Temperature Within 100KM of Cape Canaveral "
              "in January 1986")
    plt.show()

def plot_us_temp(df, temp_col_name, lat_col_name, long_col_name):
    '''
        Parameters: dataframe,
                    name of temperature column (string),
                    name of latitude column (string),
                    name of longitude column (string)
        Does: creates a heatmap of all temperatures in the dataframe
        Returns: nothing
    '''
    # initialize constants
    MIN_LAT = 25.0
    MAX_LAT = 50.0
    MIN_LONG = -125.0
    MAX_LONG = -65.0

    WIDTH = 150
    HEIGHT = 100

    MAX_TEMP = df[temp_col_name].max()
    MIN_TEMP = df[temp_col_name].min()

    # create 3-dimensional grid
    grid = np.full((HEIGHT, WIDTH, 3), 245, dtype = int)

    # iterate over the dataframe, pull out lat/long from each row
    # compute its correct position in the grid
    # change the color at that position
    for i in range(len(df)):
        long = df.iloc[i][long_col_name]
        lat = df.iloc[i][lat_col_name]
        col = (long - MIN_LONG) / (MAX_LONG - MIN_LONG) * WIDTH
        row = (lat - MIN_LAT) / (MAX_LAT - MIN_LAT) * HEIGHT
        row = HEIGHT - row
        temp = df.iloc[i][temp_col_name]
        red_val = (255 * temp) / (MAX_TEMP - MIN_TEMP)
        grid[round(row), round(col)] = [red_val, 0, 0]
    plt.imshow(grid)
    plt.title("Heatmap of All Temperatures in the US on January 28, 1986")
    plt.show()

def main():
    warnings.simplefilter(action='ignore', category=FutureWarning)
    # read csv file into dataframe
    df_stations = clean_data(FILENAME_STATIONS)
    print(f"1. {df_stations.shape}")
    # create column headers for station data
    df_stations.columns = ["Station ID", "Weather ID", "Latitude", "Longitude"]
    # filter station data
    df_stations = filter_data(df_stations, "Latitude", "Longitude")
    print(f"2. {df_stations.shape}")
    # create new distance column
    df_stations["Distance"] = 0
    cape_canaveral = {"lat" : 28.396837, "long" : -80.605659}
    # populate distance column in station dataframe with distance from Cape Canaveral
    df_stations = calculate_distance(df_stations, cape_canaveral["lat"],
                                     cape_canaveral["long"], 2, 3, 4)
    # create dataframe that contains only rows with distance under 100KM
    stations_100km = identify_stations(df_stations,"Distance", 100)
    # read temperature csv into dataframe
    df_temp = clean_data(FILENAME_TEMP)
    # create column headers for temperature data
    df_temp.columns = ["Station ID", "Weather ID", "Month", "Day", "Temp (in F)"]
    # find lowest temperature in january at station 722040
    min_jan_temp_722040 = min_temp(df_temp, 722040, 1, "Station ID",
                                   "Month", "Temp (in F)")
    print(f"3. Minimum temperature at Weather Station 722040 "
          f"throughout January: {min_jan_temp_722040}")
    # create dataframe to only contain data from January 28
    jan_28_df = df_temp[(df_temp["Month"] == 1) & (df_temp["Day"] == 28)]
    # find mean temperature on January 28 among all stations
    mean_jan_28_temp = avg_temp(jan_28_df,"Temp (in F)")
    print(f"4. Mean temperature at all weather stations on January 28: "
          f"{mean_jan_28_temp}")
    print(f"5. There are {stations_100km.shape[0]} "
          f"within 100KM of Cape Canaveral")
    # create dataframe by merging dataframe of rows with distance under
    # 100KM with temperature dataframe
    plot1_df = stations_100km.merge(df_temp, on = "Station ID")
    # filter dataframe to only contain January data
    plot1_df = plot1_df[(plot1_df["Month"] == 1)]
    # plot mean temperature at all weather stations within 100KM of
    # Cape Canaveral for every day in January 1986
    plot_mean_temp(plot1_df, "Day", "Temp (in F)")
    # create dataframe that merges stations and temperature dataframes
    plot2_df = df_stations.merge(df_temp, on = "Station ID")
    # filter dataframe to only include stations in the US on January 28
    plot2_df = plot2_df[(plot2_df["Month"] == 1) & (plot2_df["Day"] == 28) &
                        (plot2_df["Latitude"] <= 50.0) &
                        (plot2_df["Latitude"] >= 25.0) &
                        (plot2_df["Longitude"] <= -65.0) &
                        (plot2_df["Longitude"] >= -125.0)]
    # create heatmap by temperature of weather stations on January 28
    plot_us_temp(plot2_df, "Temp (in F)", "Latitude", "Longitude")
main()