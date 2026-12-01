#!/usr/bin/python3
import os,sys,json
from pathlib import Path
r=Path(os.environ['PHONELINK_FAKE_ROOT'])
a=sys.argv[1:]
def read(p,default=''):
    try:return (r/p).read_text().strip()
    except FileNotFoundError:return default
endpoint=read('endpoint','192.168.1.50:34567')
if a[:1]==['devices']:
    print('List of devices attached')
    if read('usb')=='1':print('TESTPHONE\tdevice usb:1-1 model:Example_Phone')
    if read('connected')=='1':print(endpoint+'\tdevice model:Example_Phone')
elif a[:2]==['mdns','services']:
    print('List of discovered mdns services')
    if read('available')=='1' and read('mdnsoff')!='1':print('adb-TESTPHONE-xyz\t_adb-tls-connect._tcp\t'+endpoint)
elif a[:1]==['connect']:
    if read('available')=='1' and a[1]==endpoint:
        (r/'connected').write_text('1');print('connected to '+endpoint)
    else:print('failed to connect: Connection refused')
elif a[:1]==['-s'] and len(a)>3:
    command=' '.join(a[3:])
    if 'adb_wifi_enabled 0' in command:
        (r/'wifi').write_text('0');(r/'available').write_text('0');(r/'connected').write_text('0')
    elif 'adb_wifi_enabled 1' in command:
        (r/'wifi').write_text('1')
        if read('stuck')!='1':(r/'available').write_text('1')
    elif 'dumpsys adb' in command:
        # Models Android's adb_wifi block; 'wifi' is the setting, 'available' whether a port is offered.
        enabled=read('wifi',read('available','0'))=='1'
        port=endpoint.split(':')[1] if enabled and read('available')=='1' else '0'
        print('ADB MANAGER STATE (dumpsys adb):\n  debugging_manager={\n    adb_wifi={')
        print('      enabled='+('true' if enabled else 'false'))
        print('      is_trusted_network='+read('trusted','true'))
        print('      tls_port='+port+'\n    }\n  }')
        print('__PHONELINK_IP__')
        print('30: wlan0    inet '+endpoint.split(':')[0]+'/24 brd 192.168.1.255 scope global wlan0')
    elif 'am start' in command:
        (r/'settings-opened').write_text('1')
    elif 'getprop' in command:
        print(read('identity','TESTPHONE'));print('Example');print('Example Phone');print(read('android','17'))
else:sys.exit(1)
