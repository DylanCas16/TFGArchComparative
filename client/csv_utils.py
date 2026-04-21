import csv
import os


def save_to_csv(filename, rows):
    filepath = os.path.join(os.path.dirname(
        os.path.abspath(__file__)), "..", "results/" + filename)
    
    file_exists = os.path.isfile(filepath)

    with open(filepath, "a", newline="") as f:
        writer = csv.writer(f)
        
        if not file_exists:
            writer.writerow(["timestamp", "protocol", "test", "value"])
        
        writer.writerows(rows)
    
    print("Datos guardados en: " + os.path.abspath(filepath))