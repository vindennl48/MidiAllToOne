'''
Notes:
    - Have an option to not connect if another device is present
    - Have an option to ignore a list of devices completely
'''

import mido
import rtmidi # MAKE SURE TO pip install "python-rtmidi==1.5.7", nothing else!!!

from GUIApplication import GUIApplication

## SETTINGS ####################################################################
################################################################################
VIRTUAL_PORT_NAME = "MidiAllToOne"

# Do not connect to these devices
IGNORE_DEVICES = []

# if both devices are present, do not connect second device
# [["Persistent Device", "Ignored Device"],["Persistent Device", "Ignored Device"]]
IF_THAN_DEVICES = [ ["Morningstar MC6 Pro Port 1", "WIDI Bud Pro"] ]
################################################################################
## SETTINGS ####################################################################

RTMIDI_LIMIT   = 10240
DEVICES        = []
VIRTUAL_DEVICE = {}

def send_message(device, message):
    if device is None: return
    if "port_out" not in device: return
    if device["port_out"] is None: return
    if not device["port_out"].is_port_open(): return
    device["port_out"].send_message(message)
    #  print(f"--> Sent message from device '{}': {message}")

def close_device(device):
    global DEVICES
    if device is None: return
    if "port_out" in device and \
            device["port_out"] is not None and \
            device["port_out"].is_port_open():
        device["port_out"].close_port()
    if "port_in" in device and \
            device["port_in"] is not None and \
            device["port_in"].is_port_open():
        device["port_in"].close_port()

    if "name" in device and device["name"] in [d["name"] for d in DEVICES]:
        DEVICES.remove(device)

    print(f"--> Closed device: {device['name']}")

# device = {"name": <string>, "port_id", <int>}
def open_device(device):
    global DEVICES
    if device is None: return
    if "name" not in device or device["name"] is None: return
    if "port_id" not in device or device["port_id"] is None: return

    # do not open devices in ignore list
    if device["name"] in IGNORE_DEVICES or device["name"] == VIRTUAL_PORT_NAME:
        print(f"--> Ignoring device: {device["name"]}")
        return

    # do not open device if IF_THAN_DEVICES[0] is present
    for itd in IF_THAN_DEVICES:
        if device["name"] == itd[1] and itd[0] in [d["name"] for d in DEVICES]:
            print(f"--> Ignoring device from IF_THAN_DEVICES: {device['name']}")
            return

        elif device["name"] == itd[0] and itd[1] in [d["name"] for d in DEVICES]:
            print(f"--> Removing device from IF_THAN_DEVICES: {itd[1]}")
            for d in DEVICES:
                if d["name"] == itd[1]:
                    close_device(d)

    # do not open device if already opened
    if device["name"] in [d["name"] for d in DEVICES]:
        #  print(f"--> Already opened device: {device['name']}")
        return

    # open the device
    device["port_in"] = rtmidi.MidiIn(queue_size_limit=RTMIDI_LIMIT)
    device["port_in"].open_port(device["port_id"])
    if not device["port_in"].is_port_open():
        print(f"--> Failed to open 'in' port: {device['name']}")
        close_device(device)
        return
    device["port_in"].set_callback(callback, {})

    device["port_out"] = rtmidi.MidiOut()
    device["port_out"].open_port(device["port_id"])
    if not device["port_out"].is_port_open():
        print(f"--> Failed to open 'out' port: {device['name']}")
        close_device(device)
        return

    DEVICES.append(device)
    print(f"--> Opened port: {device['name']}")

def callback(message, data):
    midi_message, timestamp = message
    #  print(f"--> Received message: {midi_message}")
    send_message(VIRTUAL_DEVICE, midi_message)

def virtual_callback(message, data):
    midi_message, timestamp = message

    for device in DEVICES:
        send_message(device, midi_message)

def setup():
    global DEVICES
    global VIRTUAL_DEVICE

    # setup virtual port
    device = {}
    device["name"] = VIRTUAL_PORT_NAME
    print(f"--> Creating virtual port: {VIRTUAL_PORT_NAME}")

    device["port_in"] = rtmidi.MidiIn(queue_size_limit=RTMIDI_LIMIT)
    device["port_in"].open_virtual_port(VIRTUAL_PORT_NAME)
    if not device["port_in"].is_port_open():
        print(f"--> Failed to open virtual 'in' port: {device['name']}")
        close_device(device)
        return
    device["port_in"].set_callback(virtual_callback, {})
    print(f"--> Opened virtual in port: {VIRTUAL_PORT_NAME}")

    device["port_out"] = rtmidi.MidiOut()
    device["port_out"].open_virtual_port(VIRTUAL_PORT_NAME)
    if not device["port_out"].is_port_open():
        print(f"--> Failed to open virtual 'out' port: {device['name']}")
        close_device(device)
        return
    print(f"--> Opened virtual out port: {VIRTUAL_PORT_NAME}")

    VIRTUAL_DEVICE = device

def find_new_devices():
    global DEVICES

    # setup available ports
    available_ports = rtmidi.MidiIn(queue_size_limit = RTMIDI_LIMIT)
    midi_in_ports   = available_ports.get_ports()

    # add port to DEVICES if it doesnt exist
    for port_id, port_name in enumerate(midi_in_ports):
        if port_name == VIRTUAL_PORT_NAME: continue

        open_device({"name": port_name, "port_id": port_id})

    # close ports if device no longer exists
    for device in DEVICES:
        if device["name"] not in midi_in_ports:
            close_device(device)

def safe_close():
    global DEVICES

    print("--> Closing all ports...")

    for device in DEVICES:
        close_device(device)

    close_device(VIRTUAL_DEVICE)

    print("--> All cleaned up; Goodbye!")

def main(exit_event):
    setup()

    while not exit_event.is_set():
        #  print("--> Checking for new devices...")
        try:
            find_new_devices()
            exit_event.wait(5) # Sleep with exit check
        except:
            print("--> Error finding new devices..")

    safe_close()


if __name__ == "__main__":
    app = GUIApplication(title="MidiAllToOne", width=600, height=400)
    app.add_threaded_task(main)
    app.start()
