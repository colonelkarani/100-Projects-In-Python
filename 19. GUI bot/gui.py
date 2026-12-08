import pyautogui as gui



(max_width, max_height) = gui.size()
print(f"The maximum height of your device is {max_height}")
print(f"The maximum width of your device is {max_width}")

start = [max_width*0.7, max_height *0.5]

def calculate_movement(point_1, point_2):
    return [(point_1+100, point_2+100), (point_1, point_2+100), (point_1+100, point_2), (point_1, point_2+100)]


try:
    gui.moveTo(start[0], start[1])
    c= calculate_movement(start[0], start[1])[0]
    b =calculate_movement(start[0], start[1])[1]
    d =calculate_movement(start[0], start[1])[2]
    a = (start[0], start[1])

    for i in range(20):
        pixel = 2
        gui.dragTo(tuple(x-2 for x in b), duration=1)
        gui.dragTo(tuple(x-2 for x in c), duration=1)
        gui.dragTo(tuple(x-2 for x in d), duration=1)
        gui.dragTo(tuple(x-2 for x in a), duration=1)

    gui.alert("I have finished drawing motherfucker")

except gui.FailSafeException as E:
    print("You have moved to the corner of a screen")