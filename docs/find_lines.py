from PIL import Image
import numpy as np

img = Image.open('blank-paper-log.png').convert('L')
data = np.array(img)

# Find horizontal lines
row_sums = np.sum(data < 128, axis=1) # count black pixels in each row
horizontal_lines = np.where(row_sums > data.shape[1] * 0.5)[0]

print("Y coordinates with many black pixels:")
groups = []
current_group = []
for y in horizontal_lines:
    if not current_group:
        current_group.append(y)
    else:
        if y == current_group[-1] + 1:
            current_group.append(y)
        else:
            groups.append(int(np.mean(current_group)))
            current_group = [y]
if current_group:
    groups.append(int(np.mean(current_group)))

print("Horizontal lines:", groups)

# Find vertical lines
col_sums = np.sum(data < 128, axis=0) # count black pixels in each col
vertical_lines = np.where(col_sums > data.shape[0] * 0.2)[0]

v_groups = []
current_group = []
for x in vertical_lines:
    if not current_group:
        current_group.append(x)
    else:
        if x == current_group[-1] + 1:
            current_group.append(x)
        else:
            v_groups.append(int(np.mean(current_group)))
            current_group = [x]
if current_group:
    v_groups.append(int(np.mean(current_group)))

print("Vertical lines:", v_groups)
