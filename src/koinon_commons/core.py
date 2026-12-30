"""KOINON local, deterministic utilities. No file/network access or execution hooks."""
import hashlib
import json
from fractions import Fraction

MAX_BYTES = 16384
MAX_DEPTH = 16
MAX_NODES = 1024
MAX_INT = 10**128 - 1
MAX_TEXT = 4096

class Invalid(ValueError):
    pass

def fail(code):
    raise Invalid(code)

def pairs(items):
    result = {}
    for key, value in items:
        if key in result: fail('DUPLICATE_KEY')
        result[key] = value
    return result

def integer(s):
    if len(s.lstrip('-')) > 128: fail('INTEGER_LIMIT')
    return int(s)

def forbidden(_):
    fail('NON_INTEGER_NUMBER')

def check_tree(value):
    pending = [(value, 0)]
    n = 0
    while pending:
        x, depth = pending.pop(); n += 1
        if n > MAX_NODES: fail('NODE_LIMIT')
        if depth > MAX_DEPTH: fail('DEPTH_LIMIT')
        if isinstance(x, str):
            if len(x) > MAX_TEXT: fail('TEXT_LIMIT')
            try: x.encode('utf-8', 'strict')
            except UnicodeError: fail('INVALID_UNICODE')
        elif isinstance(x, dict):
            for k, v in x.items(): pending.extend(((k, depth+1), (v, depth+1)))
        elif isinstance(x, list): pending.extend((v, depth+1) for v in x)
        elif x is None or type(x) is bool: pass
        elif type(x) is int and abs(x) <= MAX_INT: pass
        else: fail('INVALID_VALUE')

def decode(raw):
    if type(raw) is not bytes: fail('EXPECTED_BYTES')
    if len(raw) > MAX_BYTES: fail('BYTE_LIMIT')
    try:
        value = json.loads(raw.decode('utf-8', 'strict'), object_pairs_hook=pairs,
                           parse_int=integer, parse_float=forbidden, parse_constant=forbidden)
    except Invalid: raise
    except (UnicodeError, json.JSONDecodeError, RecursionError): fail('INVALID_JSON')
    check_tree(value)
    return value

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')

def shape(obj, keys):
    if type(obj) is not dict or set(obj) != set(keys): fail('INVALID_FIELDS')

def rational(obj):
    shape(obj, ('num', 'den'))
    n, d = obj['num'], obj['den']
    if type(n) is not int or type(d) is not int: fail('EXPECTED_INTEGER')
    if not d: fail('ZERO_DENOMINATOR')
    return Fraction(n, d)

def is_pin(x):
    return type(x) is str and len(x) == 64 and all(c in '0123456789abcdef' for c in x)

def manifest_id(x):
    # Opaque labels only, not interpreted as paths.
    if type(x) is not str or not 1 <= len(x) <= 128 or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-' for c in x) or not x[0].isalnum() or x in ('.','..'):
        fail('INVALID_MANIFEST_ID')
    return x

def verify_text_manifest(data):
    shape(data, ('manifest_text','expected_manifest_sha256','observed'))
    text, pin, observations = data['manifest_text'], data['expected_manifest_sha256'], data['observed']
    if type(text) is not str: fail('EXPECTED_TEXT')
    if not is_pin(pin): fail('INVALID_PIN')
    actual_pin = hashlib.sha256(text.encode('utf-8')).hexdigest()
    if actual_pin != pin: fail('MANIFEST_PIN_MISMATCH')
    m = decode(text.encode('utf-8'))
    shape(m, ('profile','files'))
    if m['profile'] != 'KOINON-TEXT-MANIFEST/0.1': fail('INVALID_MANIFEST_PROFILE')
    if type(m['files']) is not list or not 1 <= len(m['files']) <= 32 or type(observations) is not list or len(observations) > 32:
        fail('MANIFEST_COUNT_LIMIT')
    expected, observed = {}, {}
    for entry in m['files']:
        shape(entry, ('id','bytes','sha256'))
        key = manifest_id(entry['id'])
        if key in expected: fail('DUPLICATE_MANIFEST_ID')
        if type(entry['bytes']) is not int or not 0 <= entry['bytes'] <= MAX_TEXT*4: fail('INVALID_MANIFEST_SIZE')
        if not is_pin(entry['sha256']): fail('INVALID_PIN')
        expected[key] = (entry['bytes'],entry['sha256'])
    for entry in observations:
        shape(entry, ('id','text'))
        key = manifest_id(entry['id'])
        if key in observed: fail('DUPLICATE_OBSERVED_ID')
        if type(entry['text']) is not str: fail('EXPECTED_TEXT')
        raw = entry['text'].encode('utf-8')
        observed[key] = (len(raw),hashlib.sha256(raw).hexdigest())
    missing, unexpected = sorted(expected.keys()-observed.keys()),sorted(observed.keys()-expected.keys())
    changed = []
    for key in sorted(expected.keys() & observed.keys()):
        size, digest = expected[key]; got_size,got_digest = observed[key]
        if (size,digest)!=(got_size,got_digest):
            changed.append({'id':key,'size_matches':size==got_size,'sha256_matches':digest==got_digest})
    return {'matches':not(missing or unexpected or changed),'missing_ids':missing,'unexpected_ids':unexpected,'changed':changed,'manifest_sha256':actual_pin,'observed_count':len(observed),'source_authenticated':False,'scientific_truth_established':False}

def evaluate(raw):
    """Return canonical UTF-8 bytes containing result or stable failure code only."""
    try:
        req = decode(raw)
        shape(req, ('tool', 'input'))
        tool, data = req['tool'], req['input']
        if tool == 'json.validate':
            shape(data, ('text',))
            if type(data['text']) is not str: fail('EXPECTED_TEXT')
            value = decode(data['text'].encode('utf-8'))
            result = {'valid': True, 'canonical': canonical(value).decode('utf-8')}
        elif tool == 'json.compare':
            shape(data, ('left', 'right'))
            result = {'equal': canonical(data['left']) == canonical(data['right'])}
        elif tool == 'sha256.utf8':
            shape(data, ('text',))
            if type(data['text']) is not str: fail('EXPECTED_TEXT')
            b = data['text'].encode('utf-8')
            result = {'sha256': hashlib.sha256(b).hexdigest(), 'byte_length': len(b)}
        elif tool == 'sha256.verify':
            shape(data, ('text', 'expected_sha256'))
            text, pin = data['text'], data['expected_sha256']
            if type(text) is not str: fail('EXPECTED_TEXT')
            if type(pin) is not str or len(pin) != 64 or any(c not in '0123456789abcdef' for c in pin): fail('INVALID_PIN')
            b = text.encode('utf-8'); actual = hashlib.sha256(b).hexdigest()
            result = {'matches': actual == pin, 'actual_sha256': actual, 'byte_length': len(b)}
        elif tool == 'manifest.verify_texts':
            result = verify_text_manifest(data)
        elif tool == 'rational.calculate':
            shape(data, ('op', 'left', 'right'))
            a, b = rational(data['left']), rational(data['right'])
            op = data['op']
            if op == 'add': c = a+b
            elif op == 'subtract': c = a-b
            elif op == 'multiply': c = a*b
            elif op == 'divide':
                if not b: fail('DIVIDE_BY_ZERO')
                c = a/b
            else: fail('UNKNOWN_OPERATION')
            if abs(c.numerator) > MAX_INT or c.denominator > MAX_INT: fail('RESULT_LIMIT')
            result = {'num': c.numerator, 'den': c.denominator}
        else: fail('UNKNOWN_TOOL')
        return canonical({'ok': True, 'result': result})
    except Invalid as exc:
        return canonical({'ok': False, 'error': str(exc)})
