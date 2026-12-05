import logging
import time
import threading
import decimal
import hid

logging.basicConfig(level=logging.WARNING)
log = logging.getLogger(__name__)

WCH_VID = 0x1A86
WCH_PID = 0xE429
CP2110_VID = 0x10C4
CP2110_PID = 0xEA80

CMD_GET_DATA = [0xAB, 0xCD, 0x03, 0x5E, 0x01, 0xD9]

class Measurement:
    _MODE = ['ACV', 'ACmV', 'DCV', 'DCmV', 'Hz', '%', 'OHM', 'CONT', 'DIDOE', 'CAP', 'C', 'F', 'DCuA', 'ACuA', 'DCmA', 'ACmA',
             'DCA', 'ACA', 'HFE', 'Live', 'NCV', 'LozV', 'ACA', 'DCA', 'LPF', 'AC/DC', 'LPF', 'AC+DC', 'LPF', 'AC+DC2', 'INRUSH']

    _UNITS = {'%': {'0': '%'}, 'AC+DC': {'1': 'A'}, 'AC+DC2': {'1': 'A'}, 'AC/DC': {'0': 'V', '1': 'V', '2': 'V', '3': 'V'},
              'ACA': {'1': 'A'}, 'ACV': {'0': 'V', '1': 'V', '2': 'V', '3': 'V'}, 'ACmA': {'0': 'mA', '1': 'mA'},
              'ACmV': {'0': 'mV'}, 'ACuA': {'0': 'uA', '1': 'uA'}, 'CAP': {'0': 'nF', '1': 'nF', '2': 'uF', '3': 'uF', '4': 'uF', '5': 'mF', '6': 'mF', '7': 'mF'},
              'CONT': {'0': chr(937)}, 'DCA': {'1': 'A'}, 'DCV': {'0': 'V', '1': 'V', '2': 'V', '3': 'V'}, 'DCmA': {'0': 'mA', '1': 'mA'},
              'DCmV': {'0': 'mV'}, 'DCuA': {'0': 'uA', '1': 'uA'}, 'DIDOE': {'0': 'V'}, 'Hz': {'0': 'Hz', '1': 'Hz', '2': 'kHz', '3': 'kHz', '4': 'kHz', '5': 'MHz', '6': 'MHz', '7': 'MHz'},
              'LPF': {'0': 'V', '1': 'V', '2': 'V', '3': 'V'}, 'LozV': {'0': 'V', '1': 'V', '2': 'V', '3': 'V'},
              'OHM': {'0': chr(937), '1': ('k'+chr(937)), '2': ('k'+chr(937)), '3': ('k'+chr(937)), '4': ('M'+chr(937)), '5': ('M'+chr(937)), '6': ('M'+chr(937))},
              'C': {'0': chr(176)+'C', '1': chr(176)+'C'}, 'F': {'0': chr(176)+'F', '1': chr(176)+'F'}, 'HFE': {'0': 'B'}, 'NCV': {'0': 'NCV'}}

    _OVERLOAD = set(['.OL', 'O.L', 'OL.', 'OL', '-.OL', '-O.L', '-OL.', '-OL'])
    _NCV = set(['EF','-','--','---','----','-----'])
    _EXPONENTS = {'M': 6, 'k': 3, 'm': -3, 'u': -6, 'n': -9}

    def __init__(self, b: bytes):
        self._data = {}
        self._data['binary'] = b
        if len(b) < 14: raise ValueError(f'Invalid packet length: {len(b)}')
        try: self._data['mode'] = self._MODE[b[0]]
        except IndexError: raise
        self._data['range'] = chr(b[1])
        display_bytes = b[2:9]
        self._data['display'] = ''.join(chr(x) for x in display_bytes).replace(' ', '')
        self._data['overload'] = self._data['display'] in self._OVERLOAD
        self._data['ncv'] = self._data['display'] in self._NCV
        if self._data['overload']: self._data['display_decimal'] = decimal.Overflow()
        elif self._data['ncv']:
            switch = {'EF': 0, '-': 1, '--': 2, '---': 3, '----': 4, '-----': 5}
            self._data['display_decimal'] = switch.get(self._data['display'], -1)
        else:
            try: self._data['display_decimal'] = decimal.Decimal(self._data['display'])
            except:
                self._data['display_decimal'] = decimal.Overflow()
                self._data['overload'] = True
        unit_key = self._data['mode']
        range_key = self._data['range']
        units_map = self._UNITS.get(unit_key, {})
        self._data['display_unit'] = units_map.get(range_key, '?')
        self._data['unit'] = self._data['display_unit']
        self._data['decimal'] = self._data['display_decimal']
        if len(self._data['unit']) > 0 and self._data['unit'][0] in self._EXPONENTS and not self._data['overload']:
            try:
                exp = self._EXPONENTS[self._data['unit'][0]]
                self._data['decimal'] = self._data['decimal'].scaleb(exp)
                self._data['unit'] = self._data['unit'][1:]
            except Exception as e: log.error(f'Scale error: {e}')
        self._data['progres'] = b[9] * 10 + b[10]
        self._data['max'] = b[11] & 8 > 0
        self._data['min'] = b[11] & 4 > 0
        self._data['hold'] = b[11] & 2 > 0
        self._data['rel'] = b[11] & 1 > 0
        self._data['auto'] = b[12] & 4 == 0
        self._data['battery'] = b[12] & 2 > 0
        self._data['hvwarning'] = b[12] & 1 > 0
        self._data['dc'] = b[13] & 8 > 0
        self._data['peak_max'] = b[13] & 4 > 0
        self._data['peak_min'] = b[13] & 2 > 0
        self._data['bar_pol'] = b[13] & 1 > 0

    @property
    def display(self): return self._data['display']
    @property
    def display_decimal(self): return self._data['display_decimal']
    @property
    def display_unit(self): return self._data['display_unit']
    @property
    def value(self): return self._data['decimal']
    @property
    def is_overload(self): return self._data['overload']
    @property
    def is_hold(self): return self._data['hold']
    @property
    def is_rel(self): return self._data['rel']
    @property
    def has_battery_warning(self): return self._data['battery']
    @property
    def has_hv_warning(self): return self._data['hvwarning']
    @property
    def mode_str(self): return self._data['mode']

class BaseDriver:
    protocol_name = 'unknown'
    def __init__(self):
        self.dev = None
        self.running = False
        self.thread = None
        self.callback = None
    def connect(self) -> bool: raise NotImplementedError
    def disconnect(self):
        self.running = False
        if self.thread and self.thread.is_alive(): self.thread.join(timeout=1.0)
        if self.dev:
            try: self.dev.close()
            except: pass
            self.dev = None
    def start_reading(self, callback):
        self.callback = callback
        self.running = True
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()
    def _read_loop(self): raise NotImplementedError

class WCHDriver(BaseDriver):
    protocol_name = 'WCH HID'
    def connect(self) -> bool:
        try:
            devices = hid.enumerate(WCH_VID, WCH_PID)
            if not devices: return False
            self.dev = hid.device()
            self.dev.open_path(devices[0]['path'])
            self.dev.set_nonblocking(True)
            try:
                self.dev.send_feature_report([0x41, 0x01])
                self.dev.send_feature_report([0x50, 0x00, 0x00, 0x25, 0x80, 0x00, 0x00, 0x03, 0x00, 0x00])
                self.dev.send_feature_report([0x43, 0x02])
            except: pass
            return True
        except Exception as e:
            log.error(f'WCH connection failed: {e}')
            return False
    def _write_command(self, cmd_list):
        if not self.dev: return
        payload = [0x00, len(cmd_list)] + cmd_list
        while len(payload) < 64: payload.append(0x00)
        try: self.dev.write(payload)
        except: pass
    def _read_response(self):
        if not self.dev: return None
        buffer = bytearray()
        timeout_start = time.time()
        while time.time() - timeout_start < 2.0:
            data = self.dev.read(64)
            if not data:
                time.sleep(0.01)
                continue
            length = data[0]
            if length > 0: buffer.extend(data[1:1+length])
            while len(buffer) >= 2:
                if buffer[0] == 0xAB and buffer[1] == 0xCD:
                    if len(buffer) < 3: break
                    packet_length = buffer[2]
                    expected_total = 3 + packet_length
                    if len(buffer) >= expected_total:
                        packet = buffer[:expected_total]
                        buffer = buffer[expected_total:]
                        calc_sum = sum(packet[:-2]) & 0xFFFF
                        recv_sum = (packet[-2] << 8) + packet[-1]
                        if calc_sum == recv_sum:
                            return packet[3:-2]
                        else: continue
                    else: break
                else: buffer.pop(0)
        return None
    def _read_loop(self):
        while self.running and self.dev:
            try:
                self._write_command(CMD_GET_DATA)
                response = self._read_response()
                if response and self.running:
                    try:
                        m = Measurement(response)
                        if self.callback: self.callback(m)
                    except Exception as e: log.warning(f'Parse error: {e}')
                time.sleep(0.3)
            except Exception as e:
                if self.running: log.error(f'Loop error: {e}')
                time.sleep(1.0)

class CP2110Driver(BaseDriver):
    protocol_name = 'CP2110'
    def connect(self) -> bool:
        try:
            devices = hid.enumerate(CP2110_VID, CP2110_PID)
            if not devices: return False
            self.dev = hid.device()
            for dev_info in devices:
                try:
                    self.dev.open_path(dev_info['path'])
                    self.dev.send_feature_report([0x41, 0x01])
                    self.dev.send_feature_report([0x50, 0x00, 0x00, 0x25, 0x80, 0x00, 0x00, 0x03, 0x00, 0x00])
                    self.dev.send_feature_report([0x43, 0x02])
                    self.dev.write([len(CMD_GET_DATA)] + CMD_GET_DATA)
                    resp = self.dev.read(64, timeout_ms=1000)
                    if resp and len(resp) > 0:
                        self.dev.set_nonblocking(True)
                        return True
                    else:
                        self.dev.close()
                        self.dev = hid.device()
                except:
                    try: self.dev.close()
                    except: pass
                    self.dev = hid.device()
            return False
        except Exception as e:
            log.error(f'CP2110 connection failed: {e}')
            return False
    def _write_command(self, cmd_list):
        if not self.dev: return
        try: self.dev.write([len(cmd_list)] + cmd_list)
        except: pass
    def _read_response(self):
        if not self.dev: return None
        state = 0
        buf = bytearray()
        index = 0
        checksum_calc = 0
        while self.running:
            try:
                x = self.dev.read(64, timeout_ms=500)
                if not x: continue
                for b in x[1:]:
                    if state < 3 or index + 2 < len(buf): checksum_calc += b
                    if state == 0 and b == 0xAB: state = 1
                    elif state == 1 and b == 0xCD: state = 2
                    elif state == 2:
                        buf = bytearray(b)
                        index = 0
                        state = 3
                    elif state == 3:
                        buf[index] = b
                        index += 1
                        if index == len(buf):
                            received_sum = (buf[-2] << 8) + buf[-1]
                            if checksum_calc != received_sum: return None
                            return buf[:-2]
            except hid.HIDException:
                self.running = False
                return None
        return None
    def _read_loop(self):
        while self.running and self.dev:
            try:
                self._write_command(CMD_GET_DATA)
                response = self._read_response()
                if response and self.running:
                    try:
                        m = Measurement(response)
                        if self.callback: self.callback(m)
                    except Exception as e: log.warning(f'Parse error: {e}')
            except Exception as e:
                if self.running: log.error(f'Loop error: {e}')
                time.sleep(0.1)

def detect_and_create_driver():
    try:
        wch_devices = hid.enumerate(WCH_VID, WCH_PID)
        if wch_devices: return WCHDriver(), 'WCH'
    except: pass
    try:
        cp_devices = hid.enumerate(CP2110_VID, CP2110_PID)
        if cp_devices: return CP2110Driver(), 'CP2110'
    except: pass
    return None, None
