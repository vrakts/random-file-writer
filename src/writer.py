import random
import time
from pathlib import Path
from logger import log, log_queue


class FileWriter:

    def __init__(self, base_path, max_files):

        self.base_path = Path(base_path)
        self.max_files = int(max_files)

        self.cancel = False

        self.output_dir = self.base_path / "testfiles"
        self.output_dir.mkdir(exist_ok=True)

        self.total_bytes = 0
        self.file_count = 0
        self.start_time = None

    def stop(self):
        self.cancel = True

    def delete_test_files(self):

        if not self.output_dir.exists():
            return 0

        count = 0

        for file in self.output_dir.glob("test_*.txt"):
            try:
                file.unlink()
                count += 1
            except Exception as e:
                log(f"Error deleting {file.name}: {e}")

        log(f"Deleted {count} test files")

        return count

    def find_start_index(self):

        existing = list(self.output_dir.glob("test_*.txt"))

        if not existing:
            return 1

        indexes = []

        for file in existing:
            try:
                idx = int(file.stem.split("_")[1])
                indexes.append(idx)
            except:
                pass

        return max(indexes) + 1

    def run(self):

        self.start_time = time.time()

        index = self.find_start_index()

        while not self.cancel and index <= self.max_files:

            filename = self.output_dir / f"test_{index}.txt"

            lines = random.randint(1, 100000)

            with open(filename, "w", encoding="utf-8") as f:

                for i in range(lines):
                    f.write(f"test {i}\n")

            file_size = filename.stat().st_size

            self.total_bytes += file_size
            self.file_count += 1

            elapsed = time.time() - self.start_time

            speed = self.total_bytes / elapsed if elapsed > 0 else 0

            log(f"Writing {filename.name} ({lines} lines)")

            log_queue.put({
                "type": "stats",
                "speed": speed,
                "files": self.file_count,
                "bytes": self.total_bytes
            })

            index += 1

        if self.cancel:
            log("Process canceled")
        else:
            log("Finished writing files")