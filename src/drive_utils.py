import psutil
import win32api


def get_available_drives():

    drives = []

    for partition in psutil.disk_partitions():

        if 'cdrom' in partition.opts:
            continue

        drive = partition.device

        try:
            label = win32api.GetVolumeInformation(drive)[0].strip()
        except Exception:
            label = "Unknown"

        drives.append((drive, label))

    return drives