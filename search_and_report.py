from datetime import datetime
import os
import csv
import argparse

# --------------------
# Args
parser = argparse.ArgumentParser(
    prog='Photo Dumps Scanner',
    description='This program scans a directory and its subdirectories for non-hidden files. '
                'Duplicates are identified based on file names and sizes. '
                'A CSV file detailing the objects found in the scan is produced. '
                'This CSV is used as input for copy-and-sort program, which makes copies of the non-dupe files '
                'and sorts into folders named with the year & month of last modification.')

parser.add_argument('-i', '--input',
                    default="")
parser.add_argument('-o', '--output',
                    default="./output")
parser.add_argument('-v', '--verbose',
                    default=False,
                    action='store_true')
args = parser.parse_args()


# --------------------
# Custom object to store files and certain info from os.stat
class FileObj:
    def __init__(self,
                 id,
                 root,
                 name,
                 st_size,
                 st_atime,
                 st_ctime,
                 st_mtime,
                 m_datetime):
        self.id = id
        self.root = root
        self.name = name
        self.st_size = st_size
        self.st_atime = st_atime
        self.st_ctime = st_ctime
        self.st_mtime = st_mtime

        # Processed init values
        self.duplicate = None
        self.sort_id = id
        self.m_datetime = m_datetime

    def __eq__(self, other):
        if not isinstance(other, FileObj):
            return NotImplemented
        return (
                self.name == other.name and
                self.st_size == other.st_size)

    def __hash__(self):
        return hash((self.name, self.st_size))

    def set_duplicate_of(self, dupe_id):
        self.duplicate = dupe_id
        self.sort_id = dupe_id

    def get_date_sidecar(self):
        return dict(
            c_year=self.m_datetime.year,
            c_month=str(self.m_datetime.month).zfill(2),
            c_day=str(self.m_datetime.day).zfill(2))


# --------------------
# Globals
processed_files = []
id_counter = 0
hr = ("-" * 40) + "\n"
output_datetime = datetime.now().isoformat().replace('/', '-')
output_file = f"{args.output}/{output_datetime}_processed_files.csv"
output_fieldnames = []


# --------------------
# Main
def main():
    global id_counter
    print(f"PROCESSING INPUT: {args.input}")
    for root, dirs, files in os.walk(args.input):
        # Skip hidden files
        files = [f for f in files if f[0] != '.']

        print(f"{hr}DIR: {root}")
        if args.verbose:
            print(f"Subdirectories: {dirs}")
            print(f"Files: {files}")

        get_file_stats(root, files)


def get_file_stats(root, files):
    global id_counter
    for name in files:
        print(name)
        abs_path = os.path.join(root, name)
        stats = os.stat(abs_path)

        processed_file = FileObj(
            id=id_counter,
            root=root,
            name=name,
            st_size=stats.st_size,
            st_atime=stats.st_atime,
            st_ctime=stats.st_ctime,
            st_mtime=stats.st_mtime,
            m_datetime=datetime.fromtimestamp(stats.st_mtime))

        # Check for duplicates
        try:
            index = processed_files.index(processed_file)
            processed_file.set_duplicate_of(index)
            if args.verbose:
                print(f"Found duplicate of {index}.")

        except ValueError:
            if args.verbose:
                print("No duplicate found.")

        if args.verbose:
            print(processed_file.__dict__)

        processed_files.append(processed_file)
        append_to_output_csv(processed_file)
        id_counter += 1


def append_to_output_csv(photo_obj):
    global id_counter
    global output_file
    global output_fieldnames

    if id_counter == 0:
        output_fieldnames = list(photo_obj.__dict__.keys())
        output_fieldnames += list(photo_obj.get_date_sidecar().keys())
        with open(output_file, 'w') as f:
            writer = csv.DictWriter(f=f, fieldnames=output_fieldnames)
            writer.writeheader()

    output_dict = photo_obj.__dict__.copy()
    output_dict.update(photo_obj.get_date_sidecar())

    with open(output_file, 'a') as f:
        writer = csv.DictWriter(f=f, fieldnames=output_fieldnames)
        writer.writerow(output_dict)

    del output_dict  # GC Just in case


if __name__ == "__main__":
    main()
