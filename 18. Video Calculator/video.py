def video_progress_percentage():
    print("Enter the current time into the video:")
    hours = int(input("Hours: "))
    minutes = int(input("Minutes: "))
    seconds = int(input("Seconds: "))

    print("Enter the total length of the video:")
    total_hours = int(input("Total Hours: "))
    total_minutes = int(input("Total Minutes: "))
    total_seconds = int(input("Total Seconds: "))

    current_time_seconds = hours * 3600 + minutes * 60 + seconds
    total_time_seconds = total_hours * 3600 + total_minutes * 60 + total_seconds

    if total_time_seconds == 0:
        print("Total video length cannot be zero.")
        return

    percentage_done = (current_time_seconds / total_time_seconds) * 100

    print(f"You are {percentage_done:.2f}% through the video.")

video_progress_percentage()
