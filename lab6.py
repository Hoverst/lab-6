import os
import logging

class CustomFileNotFoundError(Exception):
    """Raised when the file is not found during initialization."""
    pass

class FileCorruptedError(Exception):
    """Raised during read/write issues (file corrupted)."""
    pass

def logged(exception_cls, mode):
    """
    Decorator that logs an exception if it occurs.
    exception_cls: the exception class to catch.
    mode: 'console' or 'file'.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except exception_cls as e:
                logger = logging.getLogger()
                if logger.hasHandlers():
                    logger.handlers.clear()

                if mode == "console":
                    logging.basicConfig(level=logging.ERROR, format='LOG (Console): %(message)s', force=True)
                    logging.error(f"Error occurred: {e}")
                elif mode == "file":
                    logging.basicConfig(filename='operations.log', level=logging.ERROR, format='LOG (File): %(asctime)s - %(message)s', force=True)
                    logging.error(f"Error occurred: {e}")
                
                raise e
        return wrapper
    return decorator

class FileManager:
    """Class for working with CSV-like files without csv module."""

    def __init__(self, filename):
        """
        Constructor. Accepts the filename.
        Checks if the file exists. Raises CustomFileNotFoundError if not.
        """
        self.filename = filename
        
        if not os.path.exists(self.filename):
            raise CustomFileNotFoundError(f"File '{self.filename}' not found!")

    @logged(FileCorruptedError, mode="console")
    def read_file(self):
        """Reads data from the file, splitting by comma."""
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                data = []
                for line in lines:
                    stripped_line = line.strip()
                    if stripped_line:
                        data.append(stripped_line.split(','))
                return data
        except Exception:
            raise FileCorruptedError("Failed to read file (possibly corrupted)")

    @logged(FileCorruptedError, mode="file")
    def write_file(self, data):
        """
        Overwrites the file with new data.
        data: list of lists e.g. [['Name', 'Age'], ['John', '20']]
        """
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                for row in data:
                    line = ','.join(map(str, row)) + '\n'
                    f.write(line)
        except Exception:
            raise FileCorruptedError("Failed to write to file")

    @logged(FileCorruptedError, mode="file")
    def append_file(self, data):
        """
        Appends data to the end of the file.
        """
        try:
            with open(self.filename, 'a', encoding='utf-8') as f:
                for row in data:
                    line = ','.join(map(str, row)) + '\n'
                    f.write(line)
        except Exception:
            raise FileCorruptedError("Failed to append to file")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    target_folder = os.path.join(script_dir, "file")
    
    if not os.path.exists(target_folder):
        os.makedirs(target_folder)
        
    csv_path = os.path.join(target_folder, "data.csv")
    
    with open(csv_path, "w", encoding='utf-8') as f:
        f.write("Name,Age\nAndrew,18\n")

    try:
        manager = FileManager(csv_path)
        print(f"File found successfully at: {csv_path}")

        print("File content before update:", manager.read_file())

        new_data = [["Oleg", "19"], ["Anastasia", "18"]]
        manager.append_file(new_data)
        print("Data appended.")
        
        print("\n--- Data Analysis ---")
        
        all_data = manager.read_file()
        
        header = all_data[0]
        rows = all_data[1:]
        
        sorted_rows = sorted(rows, key=lambda x: x[0])
        
        print("Sorted names (English):")
        for row in sorted_rows:
            print(f" - {row[0]}")
            
        ages = [int(row[1]) for row in rows]
        
        if len(ages) > 0:
            avg_age = sum(ages) / len(ages)
            print(f"Average age: {avg_age:.2f}")
        else:
            print("No data for average age.")

        print("Updating file with sorted data...")
        manager.write_file([header] + sorted_rows)
        print("File updated successfully.")

        print("\n--- Character Frequency Analysis ---")
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            file_content = f.read()
            
        char_counts = {}
        for char in file_content:
            if char == '\n':
                key_name = "\\n (newline)"
            else:
                key_name = char
                
            if key_name in char_counts:
                char_counts[key_name] += 1
            else:
                char_counts[key_name] = 1
                
        for char_key, count in char_counts.items():
            print(f"'{char_key}': {count} times")

        print("\n--- File not found error test ---")
        bad_manager = FileManager("ghost.csv")

    except CustomFileNotFoundError as e:
        print(f"Caught exception in main: {e}")
    except FileCorruptedError as e:
        print(f"Caught exception in main: {e}")