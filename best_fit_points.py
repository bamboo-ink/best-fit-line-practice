import matplotlib.pyplot as plt
from matplotlib.widgets import CheckButtons
from matplotlib.ticker import AutoMinorLocator, MultipleLocator, FormatStrFormatter
import numpy as np
import random
from math import log10, floor, ceil
from copy import deepcopy

def round_to_multiple(x, base, is_floor = True):
    if is_floor:
        return floor(x / base) * base
    else: 
        return ceil(x / base) * base

def generate_y(x, m, c, y_error = 0.05, min_error = 0.02):
    return (m*x + c) * (1 + random.choice((-1, 1)) * random.random() * (y_error - min_error) + min_error)     

def sf_round(num, sf = 3):
    return round(num, -floor(log10(abs(num))) + (sf - 1))

def plot_best_fit():
    global start_x
    global x_range
    global ax
    global point_count
    est_m, est_c = np.polyfit(points[0], points[1], 1)
    best_fit_points = [[start_x - x_range/(point_count - 1), start_x + x_range * 1.2], [0, 0]] #Arbitrary start and end points
    for i in range(2):
        best_fit_points[1][i] = best_fit_points[0][i] * est_m + est_c
    line = ax.plot(*best_fit_points)[0]
    line.set_visible(False) #Hide line
    return (best_fit_points, est_m, est_c, line)

def get_y_interval(min_y, max_y):   
    for num in (1.0, 2.0, 5.0, 10.0, 20.0):
        min_interval = (max_y - min_y) / 12
        num = num * (10 ** floor(log10(min_interval)))       
        if min_interval <= num:
            #Check if possible on grid
            y_range = round_to_multiple(max_y, num, is_floor = False)  - round_to_multiple(min_y, num, is_floor = True) 
            min_interval = y_range / 12
            if min_interval <= num:
                return num
        
def get_x_interval(min_x, max_x):   
    for num in (1.0, 2.0, 5.0, 10.0, 20.0):
        min_interval = (max_x - min_x) / 8
        num = num * (10 ** floor(log10(min_interval)))       
        if min_interval <= num:
            #Check if possible on grid
            x_range = round_to_multiple(max_x, num, is_floor = False)  - round_to_multiple(min_x, num, is_floor = True) 
            min_interval = x_range / 8
            if min_interval <= num:
                return num
            
def get_axis_dp(interval):
    #Get non-zero digit
    digit = int(interval * (10 ** (-floor(log10(interval)))))

    if digit == 5: # 5 --> 0.25, account for the 0.2
        x = 1
    else:
        x = 0
    if (interval / 20) < 1.0:
        return (-floor(log10(interval/20)) + x)
    else:
        return 0

def initialise_scatter_plot():
    global points
    global ax
    global original_points
    #Limit graph to arbitrary range containing all points
    min_y, min_x = min(original_points[1]), min(original_points[0])
    max_y, max_x = max(original_points[1]), max(original_points[0])

    y_interval = get_y_interval(min_y, max_y)
    x_interval = get_x_interval(min_x, max_x)

    ax.set_xlim(left = min_x - x_interval, right = max_x + x_interval)
    ax.set_ylim(bottom = min_y - y_interval, top = max_y + y_interval)
    ax.xaxis.set_major_locator(MultipleLocator(x_interval))
    ax.yaxis.set_major_locator(MultipleLocator(y_interval))
    ax.xaxis.set_minor_locator(AutoMinorLocator(10))
    ax.yaxis.set_minor_locator(AutoMinorLocator(10))

    ax.xaxis.set_major_formatter(FormatStrFormatter(f"%.{get_axis_dp(x_interval)}f"))
    ax.yaxis.set_major_formatter(FormatStrFormatter(f"%.{get_axis_dp(y_interval)}f"))

    ax.scatter(points[0], points[1])
    ax.grid(visible = True, which = "major", color="#000000")
    ax.grid(visible = True, which = "minor")
    for x, y in zip(*points):
        ax.annotate(text = f"({x:.{get_axis_dp(x_interval)}f}, {y:.{get_axis_dp(y_interval)}f})", xy = (x, y), xytext = (6, 6), textcoords="offset points")

#Parameters
max_m_range = 20
max_c_range = 100
max_x_range = 10
y_error = 0.25 #Set maximum y_error
min_y_error = 0.05 #Set minimum y_error
x_error_range = 0.6 #Set x_error percentage range ( e.g. 0.6 will be -0.3 to 0.3)
point_count = 8

m = random.random() * max_m_range - 0.5 * max_m_range #Gradient for line
c = random.random() * max_c_range - 0.5 * max_c_range #y-intercept
x_range = random.random() * max_x_range #Length of range
start_x = random.random() * max_x_range - 0.5 * max_x_range

#Generate points
points = [[start_x], [generate_y(start_x, m, c, y_error, min_y_error)]]
x = start_x
for _ in range(point_count - 1):
    x = min(x + (x_range / (point_count - 1)) * (random.random() * x_error_range - x_error_range / 2 + 1), start_x + x_range)
    points[0].append(x)
    points[1].append(generate_y(x, m, c, y_error, min_y_error))

#Round points
sf = random.randint(3, 4)
for i in range(len(points)):
    for j in range(len(points[i])):
        points[i][j] = sf_round(points[i][j], sf)

original_points = deepcopy(points)

#Output points
print("Points:")
for i in range(len(points[0])):
    print(f"{points[0][i]:.{sf}g}, {points[1][i]:.{sf}g}")

#Plot scatter
fig, ax = plt.subplots()
initialise_scatter_plot()
#Plot best fit line
best_fit_points, est_m, est_c, line = plot_best_fit()

#Widgets
rax = plt.axes([0, 0.85, 0.9, 0.15]) # Position of the buttons
check = CheckButtons(rax, ["Show line", *[f"Exclude point {i}" for i in range(1, point_count + 1)]])

def func(label):
    global line
    global best_fit_points
    global est_m
    global est_c
    global points
    if label == "Show line":
        line.set_visible(check.get_status()[0])    
    else:
        idx = int(label[-1]) - 1
        statuses = check.get_status()
        is_checked = statuses[idx + 1]
        
        #Get index of point in point array
        point_idx = 0
        for i in range(idx):
            if not statuses[i + 1]: #Point is in array
                point_idx += 1

        if is_checked: #Remove point
            points[0].pop(point_idx)
            points[1].pop(point_idx) 
        else: #Add point
            points[0].insert(point_idx, original_points[0][idx])
            points[1].insert(point_idx, original_points[1][idx])
        #Refresh      
        ax.clear()
        best_fit_points, est_m, est_c, line = plot_best_fit()
        line.set_visible(check.get_status()[0]) #Retain visible setting
        initialise_scatter_plot()

    plt.draw() # Redraw
check.on_clicked(func)

plt.show()