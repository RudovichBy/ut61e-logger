"""UT61E+ protocol core (pure Python, no Qt / no hid).

Извлечено из ut61e_driver.py ТОЛЬКО для android/ (десктоп не изменён).
"""
import decimal
import logging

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


# ===== Сборщик кадров (чистый Python, для Android-транспорта) =====
HEADER = b"\xAB\xCD"


def feed_frames(buf: bytearray, chunk: bytes) -> list:
    """Добавляет chunk в buf, возвращает список полезных нагрузок кадров.

    Кадр: AB CD LEN <payload...> SUM16(2 байта). LEN включает 2 байта суммы.
    Контрольная сумма = sum(кадр[:-2]) & 0xFFFF.
    Незавершённый кадр остаётся в buf.
    """
    buf.extend(chunk)
    payloads = []
    while True:
        idx = buf.find(HEADER)
        if idx < 0:
            del buf[:max(0, len(buf) - 1)]
            break
        if idx > 0:
            del buf[:idx]
        if len(buf) < 3:
            break
        length = buf[2]
        total = 3 + length
        if len(buf) < total:
            break
        frame = bytes(buf[:total])
        del buf[:total]
        if length < 2:
            continue
        calc = sum(frame[:-2]) & 0xFFFF
        recv = (frame[-2] << 8) | frame[-1]
        if calc == recv:
            payloads.append(frame[3:-2])
    return payloads
