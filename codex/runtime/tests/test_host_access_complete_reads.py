"""Issues #336 and #496 source acceptance: synthetic transport/refs; no installed custody access."""
import copy
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from email.message import Message
from types import SimpleNamespace
from unittest.mock import Mock, patch

from aisoft_host_access.broker import BrokerError, HostAccessBroker, ReadCollection, _pull_transport
from aisoft_host_access.cli import main
from aisoft_host_access.contract import load_access_contract
from tests.test_host_access import ACCESS, GOVERNANCE, StaticCredentials


def pull(number):
    return {"number": number, "state": "closed" if number % 2 else "open", "merged": number % 2 == 1,
            "title": "synthetic", "head": {"ref": "change/333-pat-rotation-acceptance" if number == 51 else "unrelated"},
            "base": {"repo": {"full_name": "admin/aisoft-platform"}, "ref": "main"}}


class ReadFixture:
    def __init__(self, count=125, cap=50):
        self.items = [pull(i + 1) for i in range(count)]
        self.cap, self.calls = cap, []
        self.mutate = None
        self.contract = load_access_contract(ACCESS, GOVERNANCE)
        self.broker = HostAccessBroker(self.contract, credentials=StaticCredentials(), transport=self.transport)

    def transport(self, method, url, headers, body, **kwargs):
        if url.endswith('/api/v1/user'):
            return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
        assert method == 'GET' and body is None
        assert 0 < kwargs['response_limit'] <= 4 * 1024 * 1024 and kwargs['follow_redirects'] is False
        self.calls.append(url)
        assert '/repos/admin/aisoft-platform/pulls?state=' in url and '&sort=oldest&limit=50&page=' in url
        page = int(url.rsplit('page=', 1)[1])
        start = (page - 1) * self.cap
        raw = json.dumps(self.items[start:start + self.cap]).encode()
        result = (200, {'X-Total-Count': str(len(self.items))}, raw)
        return self.mutate(len(self.calls), page, result) if self.mutate else result

    def read(self, state='all'):
        return self.broker.execute('aisoft-platform', 'gitea.pulls.read', state=state)


# These are synthetic entries in the existing test manifests. Keep expectations
# independent of the broker's selected project, byte limits and serializers.
PROJECTS = {'aisoft-platform': ('admin/aisoft-platform', 'aisoft-platform-agent'),
            'deltadb': ('admin/DeltaDB', 'deltadb-agent')}


def sample(count, project='aisoft-platform', *, output_size=None, state='all', legacy_body=None):
    items = [pull(i) for i in range(1, count + 1)]
    for item in items:
        if legacy_body is not None:
            item['body'] = 'x' * legacy_body
            continue
        number = item['number']
        item['base']['repo']['full_name'] = PROJECTS[project][0]
        item['state'] = 'open' if number % 3 == 1 else 'closed'
        item['merged'] = number % 3 == 0
        item['head']['ref'] = f'renamed/{number}' if number > 50 else f'original/{number}'
        item['title'] = f'{project} 清单 "{number}"'
        item['body'] = '换行\n反斜线\\' + ('🚀' if number == 1 else '')
    if output_size is not None:
        padding, extra = divmod(output_size - len(expected_bytes(items)), count)
        assert padding >= 0
        for i, item in enumerate(items):
            item['body'] += 'x' * (padding + (i < extra))
    return [item for item in items if state == 'all' or item['state'] == state]


def expected_row(item):
    return json.dumps(item, sort_keys=True, ensure_ascii=False, separators=(', ', ': ')).encode()


def expected_bytes(items):
    return b'[' + b', '.join(map(expected_row, items)) + b']\n'


def compact_pages(items, cap=50):
    return [json.dumps(items[i:i + cap], ensure_ascii=False, separators=(',', ':')).encode()
            for i in range(0, len(items), cap)] + [b'[]']


def scan_pages(items, *, page_size=None, scan=1, total_delta=None, second=None):
    """Padding is legal JSON whitespace. The two scans are compared after parsing."""
    first = compact_pages(items, 1 if total_delta is not None else 50)
    scans = [first, compact_pages(second) if second is not None else first.copy()]
    if page_size is not None:
        scans[scan - 1][0] = first[0].ljust(page_size)
    if total_delta is not None:
        for index, pages in enumerate(scans):
            lengths = (3_000_000, 3_000_000, 2_388_606 + index * total_delta, 2)
            scans[index] = [raw.ljust(n) for raw, n in zip(pages, lengths, strict=True)]
    return scans[0] + scans[1]


def verify_streams(raw, err, project, state, items, terminal):
    """A receiver must reject even a parseable prefix or a proof from another read."""
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError('duplicate key')
        return dict(pairs)

    proof = json.loads(err.decode(), object_pairs_hook=unique)
    if not isinstance(proof, dict) or type(proof.get('observed_at')) is not int or proof['observed_at'] <= 0:
        raise ValueError('invalid observation')
    repo, identity = PROJECTS[project]
    expected = dict(schema='aisoft.broker.pull-collection/v1', status='PASS', project=project,
                    repository=repo, identity=identity, operation='gitea.pulls.read', state=state,
                    count=len(items), server_total=len(items), scan_count=2, limit=50,
                    max_pages_per_scan=100, terminal_empty_pages=[terminal, terminal],
                    stdout_sha256=hashlib.sha256(raw).hexdigest(), observed_at=proof['observed_at'])
    if json.dumps(proof, sort_keys=True) != json.dumps(expected, sort_keys=True) or not raw.startswith(b'['):
        raise ValueError('untrusted collection')
    # Keep the original bytes. Decode one complete row at a time so a single
    # non-BMP character doesn't widen an entire near-limit array in memory.
    offset = 1
    for index, item in enumerate(items):
        row = expected_row(item)
        end = offset + len(row)
        actual = raw[offset:end]
        if actual != row or json.loads(actual, object_pairs_hook=unique) != item:
            raise ValueError('unexpected row')
        if index + 1 < len(items):
            if raw[end:end + 2] != b', ':
                raise ValueError('invalid separator')
            end += 2
        offset = end
    if raw[offset:] != b']\n':
        raise ValueError('invalid terminator')
    return proof


class OfflinePulls:
    """Exercise the real CLI and its default transport. Replace only custody and network IO."""
    def __init__(self, pages, count, project='aisoft-platform', state='all', framing='chunked'):
        self.pages, self.count, self.project, self.state = pages, count, project, state
        self.framing = framing
        self.login = PROJECTS[project][1]
        self.requests = []
        self.ticks = []
        self.delay = 0
        self.on_read = None

    def clock(self):
        now = time.monotonic() + self.delay
        self.ticks.append(now)
        return now

    def transport(self, method, url, headers, body, *, response_limit, deadline):
        call = dict(url=url, limit=response_limit, deadline=deadline, chunks=[], timeouts=[])
        self.requests.append(call)
        return _pull_transport(method, url, headers, body, response_limit=response_limit, deadline=deadline)

    def open(self, request, timeout):
        call = self.requests[-1]
        call.update(method=request.get_method(), open_timeout=timeout)
        index = len(self.requests) - 2
        message = Message()
        if request.full_url.endswith('/api/v1/user'):
            raw = json.dumps(dict(login=self.login, is_admin=False)).encode()
        else:
            raw = self.pages[index]
            message['X-Total-Count'] = str(self.count)
            if self.framing == 'length':
                message['Content-Length'] = str(len(raw))
            elif self.framing == 'chunked':
                message['Transfer-Encoding'] = 'chunked'
        call.update(headers=dict(message), size=len(raw))
        source = io.BytesIO(raw)

        def read1(limit):
            chunk = source.read(min(limit, 32768))
            call['chunks'].append((limit, len(chunk)))
            if self.on_read:
                self.on_read(index, call)
            return chunk

        sock = SimpleNamespace(settimeout=call['timeouts'].append)
        fp = SimpleNamespace(raw=SimpleNamespace(_sock=sock))
        return nullcontext(SimpleNamespace(status=200, fp=fp, headers=message, read1=read1))

    def cli(self, *args):
        clock = SimpleNamespace(monotonic=self.clock, time=time.time)
        with (patch('aisoft_host_access.broker.CredentialResolver', return_value=StaticCredentials()),
              patch('aisoft_host_access.broker.build_opener', return_value=self),
              patch('aisoft_host_access.broker._pull_transport', self.transport),
              patch('aisoft_host_access.broker.time', clock)):
            return main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                         'broker', '--project', self.project, '--operation', 'gitea.pulls.read',
                         '--state', self.state, *args])

    def capture(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = self.cli(*args)
        return rc, out.getvalue().encode(), err.getvalue().encode()


class CompletePullReads(unittest.TestCase):
    def fails(self, fixture, code):
        with self.assertRaises(BrokerError) as caught:
            fixture.read()
        self.assertEqual(caught.exception.code, code)
        self.assertFalse(hasattr(caught.exception, 'read_receipt'))

    def test_125_entries_include_merged_closed_and_source_after_page_one(self):
        fixture = ReadFixture()
        values = fixture.read()
        self.assertEqual(values, fixture.items)
        self.assertEqual(sum(p['head']['ref'].startswith('change/333-') for p in values), 1)
        self.assertEqual(values.read_receipt['terminal_empty_pages'], [4, 4])
        self.assertEqual(len(fixture.calls), 8)
        self.assertEqual(values.read_receipt['server_total'], 125)

    def test_full_page_always_needs_next_empty_page(self):
        for count in (0, 49, 50, 51, 100):
            with self.subTest(count=count):
                fixture = ReadFixture(count)
                values = fixture.read()
                self.assertEqual(len(values), count)
                self.assertEqual(values.read_receipt['terminal_empty_pages'], [(count + 49) // 50 + 1] * 2)

    def test_server_caps_below_requested_limit_do_not_hide_later_pages(self):
        fixture = ReadFixture(50, cap=25)
        self.assertEqual(len(fixture.read()), 50)
        self.assertEqual([int(url.rsplit('=', 1)[1]) for url in fixture.calls], [1, 2, 3, 1, 2, 3])

    def test_duplicates_after_page_one_fail(self):
        fixture = ReadFixture(51)
        fixture.items[50]['number'] = 1
        self.fails(fixture, 'READ_COLLECTION_DUPLICATE')

    def test_empty_page_with_nonzero_total_does_not_prove_absence(self):
        fixture = ReadFixture(1)
        fixture.mutate = lambda call, page, result: (200, {'X-Total-Count': '1'}, b'[]')
        self.fails(fixture, 'READ_COLLECTION_INCOMPLETE')

    def test_total_header_missing_duplicated_or_invalid_fail(self):
        for headers, code in [({}, 'READ_TOTAL_INVALID'),
                              ({'X-Total-Count': '1', 'x-total-count': '1'}, 'READ_TOTAL_INVALID'),
                              ({'X-Total-Count': '-1'}, 'READ_TOTAL_INVALID'),
                              ({'X-Total-Count': '01'}, 'READ_TOTAL_INVALID'),
                              ({'X-Total-Count': 1}, 'RESPONSE_SCHEMA_INVALID')]:
            with self.subTest(headers=headers):
                fixture = ReadFixture(1)
                fixture.mutate = lambda c, p, r: (r[0], headers, r[2])
                self.fails(fixture, code)

    def test_total_changes_during_scan_fail(self):
        fixture = ReadFixture(51)
        fixture.mutate = lambda c, p, r: (r[0], {'X-Total-Count': '52' if c == 2 else '51'}, r[2])
        self.fails(fixture, 'READ_COLLECTION_MOVED')

    def test_equal_count_but_changed_second_scan_fails(self):
        fixture = ReadFixture(1)
        def mutate(c, p, r):
            if c == 3:
                values = json.loads(r[2])
                values[0]['title'] = 'changed'
                return r[0], r[1], json.dumps(values).encode()
            return r
        fixture.mutate = mutate
        self.fails(fixture, 'READ_COLLECTION_MOVED')

    def test_transient_failure_and_redirect_are_never_complete(self):
        for status in (301, 401, 403, 404, 429, 500):
            with self.subTest(status=status):
                fixture = ReadFixture(51)
                fixture.mutate = lambda c, p, r: (status, {}, b'{}') if c == 2 else r
                self.fails(fixture, 'HTTP_' + str(status) if status in (401, 403, 404) else 'HTTP_ERROR')

    def test_transport_failure_is_sanitized(self):
        fixture = ReadFixture(1)
        def bad(*args):
            raise OSError('synthetic detail must not escape')
        fixture.mutate = bad
        with self.assertRaises(BrokerError) as caught:
            fixture.read()
        self.assertEqual(str(caught.exception), 'pull scan transport failed')

    def test_bad_json_duplicate_keys_or_non_array_fails(self):
        for raw in (b'{', b'{}', b'[{"number":1,"number":2}]', b'[NaN]'):
            with self.subTest(raw=raw):
                fixture = ReadFixture(1)
                fixture.mutate = lambda c, p, r: (200, {'X-Total-Count': '1'}, raw)
                self.fails(fixture, 'RESPONSE_SCHEMA_INVALID')

    def test_wrong_manifest_repo_bool_number_or_invalid_state_fails(self):
        for field, value in [('number', True), ('state', 'merged'), ('merged', 1), ('base', {'repo': {'full_name': 'other/repo'}})]:
            with self.subTest(field=field):
                fixture = ReadFixture(1)
                fixture.items[0][field] = value
                self.fails(fixture, 'RESPONSE_SCHEMA_INVALID')

    def test_filter_mismatch_fails(self):
        fixture = ReadFixture(1)
        with self.assertRaises(BrokerError):
            fixture.read(state='open')

    def test_count_and_terminal_page_bounds_fail_closed(self):
        for count, cap in [(5000, 50), (100, 1)]:
            with self.subTest(count=count):
                self.fails(ReadFixture(count, cap), 'READ_SCAN_BOUND')

    def test_time_bound_stops_before_any_page_request(self):
        fixture = ReadFixture(1)
        with patch('aisoft_host_access.broker.time.monotonic', side_effect=[0, 100]):
            self.fails(fixture, 'READ_SCAN_TIME_BOUND')
        self.assertEqual(fixture.calls, [])

    def test_both_former_output_failures_now_return_every_body(self):
        for count, size in ((125, 30000), (1, 2 * 1024 * 1024)):
            with self.subTest(count=count):
                fixture = ReadFixture(count)
                for item in fixture.items:
                    item['body'] = 'x' * size
                self.assertEqual(fixture.read(), fixture.items)
                self.assertEqual(len(fixture.calls), 2 * ((count + 49) // 50 + 1))

    def test_alternate_transport_cannot_return_more_than_its_limit(self):
        for delta, stop in ((None, 1), (1, 8), (3, 7)):
            with self.subTest(delta=delta):
                fixture = ReadFixture(3, cap=1)
                if delta is None:
                    pages = compact_pages(fixture.items, 1) * 2
                    pages[0] = pages[0].ljust(4_194_305)
                else:
                    pages = scan_pages(fixture.items, total_delta=delta)
                fixture.mutate = lambda call, page, result: (200, result[1], pages[call - 1])
                self.fails(fixture, 'READ_SCAN_BOUND')
                self.assertEqual(len(fixture.calls), stop)

    def test_empty_page_total_and_entry_count_must_agree(self):
        fixture = ReadFixture(1)
        fixture.mutate = lambda c, p, r: (r[0], {'X-Total-Count': '0'}, r[2])
        self.fails(fixture, 'READ_COLLECTION_INCOMPLETE')

    def test_cli_keeps_array_stdout_and_separate_coverage_receipt(self):
        fixture = ReadFixture(51)
        out, err = io.StringIO(), io.StringIO()
        with patch('aisoft_host_access.cli.HostAccessBroker', return_value=fixture.broker), redirect_stdout(out), redirect_stderr(err):
            code = main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                         'broker', '--project', 'aisoft-platform', '--operation', 'gitea.pulls.read', '--state', 'all'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue()), fixture.items)
        proof = json.loads(err.getvalue())
        import hashlib
        self.assertEqual(proof['stdout_sha256'], hashlib.sha256(out.getvalue().encode()).hexdigest())
        self.assertNotIn('Authorization', err.getvalue())

    def test_maximum_4950_entries_finish_with_page_100_empty_in_both_scans(self):
        fixture = ReadFixture(4950)
        result = fixture.read()
        self.assertEqual(result.read_receipt['terminal_empty_pages'], [100, 100])
        self.assertEqual(len(result), 4950)
        self.assertEqual(len(fixture.calls), 200)

    def test_open_and_closed_filters_retain_complete_observations(self):
        for state in ('open', 'closed'):
            with self.subTest(state=state):
                fixture = ReadFixture(125)
                fixture.items = [item for item in fixture.items if item['state'] == state]
                self.assertEqual(fixture.read(state), fixture.items)
                self.assertTrue(all('?state=' + state + '&' in url for url in fixture.calls))

    def test_repeated_raw_total_headers_are_not_coalesced_into_success(self):
        fixture = ReadFixture(0)
        fixture.mutate = lambda c, p, r: (200, [('X-Total-Count', '0'), ('X-Total-Count', '0')], b'[]')
        self.fails(fixture, 'READ_TOTAL_INVALID')

    def test_nested_duplicate_nonfinite_utf8_and_wrong_scalar_types_fail(self):
        for raw in (b'[{"meta":{"x":1,"x":2}}]', b'[Infinity]', b'[-Infinity]',
                    b'[{"extra":1e999}]', b'\xff', br'["\ud800"]'):
            with self.subTest(raw=raw):
                fixture = ReadFixture(1)
                fixture.mutate = lambda c, p, r: (200, {'X-Total-Count': '1'}, raw)
                self.fails(fixture, 'RESPONSE_SCHEMA_INVALID')
        for field, value in [('state', []), ('state', {}), ('number', 1.0), ('number', 0),
                             ('merged', None), ('base', [])]:
            with self.subTest(field=field, value=value):
                fixture = ReadFixture(1)
                fixture.items[0][field] = value
                self.fails(fixture, 'RESPONSE_SCHEMA_INVALID')

    def test_second_scan_type_change_is_detected_even_when_python_values_compare_equal(self):
        fixture = ReadFixture(1)
        fixture.items[0]['extra'] = True
        def mutate(call, page, result):
            if call == 3:
                items = json.loads(result[2])
                items[0]['extra'] = 1
                return result[0], result[1], json.dumps(items).encode()
            return result
        fixture.mutate = mutate
        self.fails(fixture, 'READ_COLLECTION_MOVED')

    def test_identity_and_late_second_scan_share_the_original_deadline(self):
        for expire_at in ('identity', 'second'):
            fixture = ReadFixture(1)
            current = [0]
            original = fixture.broker.transport
            def delayed(method, url, headers, body, **kwargs):
                result = original(method, url, headers, body, **kwargs)
                if (expire_at == 'identity' and url.endswith('/user')) or (expire_at == 'second' and len(fixture.calls) == 3):
                    current[0] = 56
                return result
            fixture.broker.transport = delayed
            with self.subTest(expire_at=expire_at), patch('aisoft_host_access.broker.time.monotonic', side_effect=lambda: current[0]):
                self.fails(fixture, 'READ_SCAN_TIME_BOUND')

    def test_cli_failure_has_no_partial_array_or_success_receipt(self):
        fixture = ReadFixture(51)
        fixture.mutate = lambda c, p, r: (500, {}, b'private error') if c == 5 else r
        out, err = io.StringIO(), io.StringIO()
        with patch('aisoft_host_access.cli.HostAccessBroker', return_value=fixture.broker), redirect_stdout(out), redirect_stderr(err):
            code = main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                         'broker', '--project', 'aisoft-platform', '--operation', 'gitea.pulls.read', '--state', 'all'])
        self.assertEqual(code, 20)
        self.assertEqual(len(fixture.calls), 5)
        self.assertEqual(out.getvalue(), '')
        self.assertEqual(json.loads(err.getvalue())['code'], 'HTTP_ERROR')
        self.assertNotIn('private error', err.getvalue())

    def test_cli_rejects_receipt_tampering_before_stdout(self):
        baseline = ReadFixture(1).read()
        modifications = [None, [], {'count': True}, {'server_total': 2}, {'scan_count': 1},
                         {'limit': 25}, {'terminal_empty_pages': [True, 2]}, {'stdout_sha256': '0' * 64},
                         {'project': 'other'}, {'repository': 'other/repo'}, {'identity': 'admin'},
                         {'state': 'open'}, {'extra': 'unapproved'}, {'observed_at': 0}]
        for change in modifications:
            value = copy.deepcopy(baseline)
            if type(change) is dict:
                value.read_receipt.update(change)
            else:
                value.read_receipt = change
            broker = Mock()
            broker.execute.return_value = value
            out, err = io.StringIO(), io.StringIO()
            with self.subTest(change=change), patch('aisoft_host_access.cli.HostAccessBroker', return_value=broker), redirect_stdout(out), redirect_stderr(err):
                code = main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                             'broker', '--project', 'aisoft-platform', '--operation', 'gitea.pulls.read', '--state', 'all'])
            self.assertEqual(code, 20)
            self.assertEqual(out.getvalue(), '')
            self.assertEqual(json.loads(err.getvalue())['code'], 'RESPONSE_SCHEMA_INVALID')

    def test_stdout_hash_covers_utf8_bytes_even_on_an_ascii_text_stream(self):
        fixture = ReadFixture(1)
        fixture.items[0]['title'] = '中文验收'
        output = SimpleNamespace(buffer=io.BytesIO(), encoding='ascii', write=Mock(side_effect=AssertionError('text encoding used')))
        err = io.StringIO()
        with patch('aisoft_host_access.cli.HostAccessBroker', return_value=fixture.broker), redirect_stdout(output), redirect_stderr(err):
            code = main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                         'broker', '--project', 'aisoft-platform', '--operation', 'gitea.pulls.read', '--state', 'all'])
        self.assertEqual(code, 0)
        raw = output.buffer.getvalue()
        self.assertIn('中文验收'.encode(), raw)
        self.assertEqual(json.loads(err.getvalue())['stdout_sha256'], hashlib.sha256(raw).hexdigest())


class PullCapacity(unittest.TestCase):
    def check_scan(self, items, pages, *, project='aisoft-platform', state='all', framing='chunked',
                   stop=None, output_failure=False):
        reader = OfflinePulls(pages, len(items), project, state, framing)
        rc, raw, err = reader.capture()
        terminal = len(pages) // 2
        identity, *calls = reader.requests
        self.assertTrue(identity['url'].endswith('/api/v1/user'))
        self.assertEqual(identity['deadline'], reader.ticks[0] + 55)
        self.assertEqual(identity['limit'], 131072)
        self.assertEqual(len(calls), stop or len(pages))
        remaining = 16_777_216
        for i, call in enumerate(calls):
            page = i % terminal + 1
            path = f'/repos/{PROJECTS[project][0]}/pulls?state={state}&sort=oldest&limit=50&page={page}'
            self.assertEqual(call['method'], 'GET')
            self.assertEqual(call['url'], identity['url'].removesuffix('/user') + path)
            limit = min(4_194_304, remaining)
            self.assertEqual(call['limit'], limit)
            self.assertEqual(call['deadline'], reader.ticks[0] + 55)
            self.assertEqual(len(call['timeouts']), len(call['chunks']))
            got = 0
            for requested, size in call['chunks']:
                self.assertEqual(requested, min(65536, limit + 1 - got))
                got += size
            if len(pages[i]) > limit:
                self.assertEqual(i + 1, stop)
                self.assertEqual(got, 0 if framing == 'length' else limit + 1)
            else:
                self.assertEqual(got, len(pages[i]))
                self.assertEqual(call['chunks'][-1][1], 0)
                remaining -= got
        if stop:
            self.assertEqual((rc, raw), (20, b''))
            reason = json.loads(err)
            declared = framing == 'length' and not output_failure
            self.assertEqual(reason['code'], 'RESPONSE_SCHEMA_INVALID' if declared else 'READ_SCAN_BOUND')
            detail = 'Content-Length' if declared else 'input'
            if output_failure:
                detail = 'complete pull output'
            self.assertIn(detail, reason['message'])
        else:
            self.assertEqual(rc, 0, err)
            verify_streams(raw, err, project, state, items, terminal)
        return raw, err

    def test_both_scans_enforce_page_bound_before_and_during_read(self):
        items = sample(1)
        for scan in (1, 2):
            for delta in (-1, 0, 1):
                pages = scan_pages(items, page_size=4_194_304 + delta, scan=scan)
                for framing in ('length', 'absent', 'chunked'):
                    with self.subTest(scan=scan, delta=delta, framing=framing):
                        self.check_scan(items, pages, framing=framing,
                                        stop=(2 * scan - 1) if delta > 0 else None)

    def test_shared_budget_includes_empty_pages_and_stops_on_first_excess(self):
        items = sample(3)
        for delta, stop in ((-1, None), (0, None), (1, 8), (3, 7)):
            pages = scan_pages(items, total_delta=delta)
            self.assertEqual(sum(map(len, pages)), 16_777_216 + delta)
            for framing in ('length', 'absent', 'chunked'):
                with self.subTest(delta=delta, framing=framing):
                    self.check_scan(items, pages, framing=framing, stop=stop)

    def test_serialized_output_includes_newline_and_each_scan_is_bounded(self):
        for size in (6_144_000, 8_388_607, 8_388_608, 8_388_609):
            with self.subTest(size=size):
                items = sample(500, output_size=size)
                self.assertEqual(len(expected_bytes(items)), size)
                pages = scan_pages(items)
                self.assertEqual(len(pages), 22)
                self.assertLess(sum(map(len, pages)), 16_777_216)
                self.check_scan(items, pages, stop=11 if size == 8_388_609 else None, output_failure=True)
        first = sample(500, output_size=8_388_608)
        pages = scan_pages(first, second=sample(500, output_size=8_388_609))
        self.assertLess(sum(map(len, pages)), 16_777_216)
        self.check_scan(first, pages, stop=22, output_failure=True)

    def test_filter_sets_short_pages_and_project_binding(self):
        for project in PROJECTS:
            for state in ('open', 'closed', 'all'):
                for count in (0, 50, 67):
                    with self.subTest(project=project, state=state, count=count):
                        items = sample(3 * count, project, state=state)[:count]
                        pages = compact_pages(items, 25 if count == 67 else 50) * 2
                        self.check_scan(items, pages, project=project, state=state)
        items = sample(4950)
        self.check_scan(items, scan_pages(items))

    def test_foreign_identity_repository_and_unapproved_parameters(self):
        for project, other in (('aisoft-platform', 'deltadb'), ('deltadb', 'aisoft-platform')):
            for fault, error, calls in [('login', 'IDENTITY_MISMATCH', 1),
                                        ('repo', 'RESPONSE_SCHEMA_INVALID', 2),
                                        ('extra', 'ARGUMENT_MISMATCH', 0),
                                        ('unknown', 'REQUEST_DENIED', 0)]:
                with self.subTest(project=project, fault=fault):
                    items = sample(1, other if fault == 'repo' else project)
                    reader = OfflinePulls(scan_pages(items), 1, project)
                    if fault == 'login':
                        reader.login = PROJECTS[other][1]
                    if fault == 'unknown':
                        reader.project = 'not-authorized'
                    rc, raw, err = reader.capture(*(['--number', '2'] if fault == 'extra' else []))
                    self.assertEqual((rc, raw, json.loads(err)['code']), (20, b'', error))
                    self.assertEqual(len(reader.requests), calls)
                    self.assertNotIn(b'token-agent', err)
        for args in (('--limit', '999'), ('--state', 'invalid')):
            reader = OfflinePulls([], 0)
            with self.assertRaises(SystemExit) as caught:
                reader.capture(*args)
            self.assertEqual(caught.exception.code, 2)
            self.assertFalse(reader.requests)

    def test_receiver_rejects_damaged_or_unrelated_data(self):
        items = sample(2)
        raw, err = self.check_scan(items, scan_pages(items))
        foreign = sample(2, 'deltadb')
        _, wrong_proof = self.check_scan(foreign, scan_pages(foreign), project='deltadb')
        for output, receipt in [(raw[:-1], err), (b'[]\n', err), (raw, b''), (raw, wrong_proof),
                                (raw, err + err), (raw, err.replace(b'"count":', b'"count":2,"count":'))]:
            with self.assertRaises(ValueError):
                verify_streams(output, receipt, 'aisoft-platform', 'all', items, 2)
        for field, value in [('state', 'closed'), ('identity', 'other'), ('count', 3),
                             ('server_total', 0), ('terminal_empty_pages', [2, 3]),
                             ('stdout_sha256', '0' * 64)]:
            bad = json.dumps(dict(json.loads(err), **{field: value})).encode()
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify_streams(raw, bad, 'aisoft-platform', 'all', items, 2)

    def test_equal_count_changed_number_order_or_body(self):
        items = sample(3)
        for fault in ('number', 'order', 'body'):
            second = copy.deepcopy(items)
            if fault == 'order':
                second.reverse()
            else:
                second[0][fault] = 9 if fault == 'number' else 'changed'
            reader = OfflinePulls(scan_pages(items, second=second), 3)
            rc, raw, err = reader.capture()
            with self.subTest(fault=fault):
                self.assertEqual((rc, raw, json.loads(err)['code']), (20, b'', 'READ_COLLECTION_MOVED'))
                self.assertEqual(len(reader.requests), 5)

    def test_identity_slow_chunk_and_second_terminal_share_one_deadline(self):
        items = sample(1)
        pages = scan_pages(items, page_size=100000)
        for index in (-1, 0, 3):
            for elapsed in (54.999, 55, 56):
                with self.subTest(index=index, elapsed=elapsed):
                    reader = OfflinePulls(pages, 1)
                    clock = [0]
                    reader.clock = lambda: clock[0]

                    def advance(i, call):
                        if i == index and len(call['chunks']) == (2 if i == 0 else 1):
                            clock[0] = elapsed

                    reader.on_read = advance
                    rc, raw, err = reader.capture()
                    self.assertEqual({r['deadline'] for r in reader.requests}, {55})
                    if elapsed < 55:
                        self.assertEqual(rc, 0)
                        verify_streams(raw, err, reader.project, reader.state, items, 2)
                    else:
                        self.assertEqual((rc, raw, json.loads(err)['code']), (20, b'', 'READ_SCAN_TIME_BOUND'))
                        self.assertEqual(len(reader.requests), index + 2)


class BoundedPullTransport(unittest.TestCase):
    def response(self, chunks, headers=()):
        message = Message()
        for key, value in headers:
            message[key] = value
        sock = Mock()
        response = Mock(status=200, headers=message, fp=SimpleNamespace(raw=SimpleNamespace(_sock=sock)))
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read1.side_effect = chunks
        return response, sock

    def read(self, response, limit=1024):
        opener = Mock()
        opener.open.return_value = response
        with patch('aisoft_host_access.broker.build_opener', return_value=opener):
            return _pull_transport('GET', 'http://example.invalid/fixed', {}, None,
                                   response_limit=limit, deadline=time.monotonic() + 55)

    def test_valid_large_page_and_chunked_response_use_incremental_socket_deadlines(self):
        for headers in ([('Content-Length', '131073')], [('Transfer-Encoding', 'chunked')]):
            response, sock = self.response([b'x' * 65536, b'x' * 65536, b'x', b''], headers)
            self.assertEqual(len(self.read(response, 140000)[2]), 131073)
            self.assertEqual(sock.settimeout.call_count, 4)
            self.assertTrue(all(0 < call.args[0] <= 55 for call in sock.settimeout.call_args_list))

    def test_ambiguous_or_compressed_framing_and_truncated_body_fail(self):
        for headers in ([('Content-Length', '2'), ('content-length', '2')],
                        [('Content-Length', '2'), ('Transfer-Encoding', 'chunked')],
                        [('Content-Encoding', 'gzip')], [('Transfer-Encoding', 'gzip')],
                        [('Content-Length', '1')], [('Content-Length', '3')],
                        [('Content-Length', '-2')], [('Content-Length', '00000002')],
                        [('Content-Length', '10000000')]):
            response, _ = self.response([b'[]', b''], headers)
            with self.subTest(headers=headers), self.assertRaises(BrokerError) as caught:
                self.read(response)
            self.assertEqual(caught.exception.code, 'RESPONSE_SCHEMA_INVALID')

    def test_input_overflow_and_slow_chunk_never_return_partial_body(self):
        response, _ = self.response([b'xxxx', b''])
        with self.assertRaises(BrokerError) as caught:
            self.read(response, 3)
        self.assertEqual(caught.exception.code, 'READ_SCAN_BOUND')
        response, _ = self.response([b'[]', b''])
        with patch('aisoft_host_access.broker.time.monotonic', side_effect=[0, 0, 0, 56]), self.assertRaises(BrokerError) as caught:
            self.read(response)
        self.assertEqual(caught.exception.code, 'READ_SCAN_TIME_BOUND')

    def test_socket_error_detail_is_sanitized(self):
        response, _ = self.response([TimeoutError('private socket detail')])
        with self.assertRaises(BrokerError) as caught:
            self.read(response)
        self.assertEqual(caught.exception.code, 'TRANSPORT_ERROR')
        self.assertNotIn('private', str(caught.exception))


class CompleteNamespaceReads(unittest.TestCase):
    def broker(self, responses, *, fetched='a' * 40):
        contract = load_access_contract(ACCESS, GOVERNANCE)
        self.commands, self.responses = [], iter(responses)
        def runner(argv, *, cwd=None, env=None, timeout=None):
            self.commands.append(list(argv))
            if argv[:3] == ['git', 'ls-remote', '--heads']:
                value = next(self.responses)
                return subprocess.CompletedProcess(argv, 1 if value is None else 0, value or '', '')
            if argv[:2] == ['git', 'rev-parse']:
                return subprocess.CompletedProcess(argv, 0, fetched + '\n', '')
            if argv[:2] == ['git', 'fetch']:
                return subprocess.CompletedProcess(argv, 0, '', '')
            raise AssertionError('unexpected synthetic command')
        broker = HostAccessBroker(contract, credentials=StaticCredentials(), runner=runner, invocation_cwd='/synthetic',
                                  transport=lambda *a, **k: (200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'))
        broker._validated_project_worktree = lambda canonical, checkout: '/synthetic'
        broker._validated_remote = lambda project, checkout: ('origin', 'http://example.invalid/fixed.git')
        return broker

    def read(self, broker):
        return broker.execute('aisoft-platform', 'git.fetch.change', branch='change/333-pat-rotation-acceptance')

    def test_namespace_read_refuses_target_remote_or_identity_before_git(self):
        for gate in ('_validated_project_worktree', '_validated_remote', '_verify_identity'):
            with self.subTest(gate=gate):
                broker = self.broker(['', ''])
                setattr(broker, gate, Mock(side_effect=BrokerError('TARGET_MISMATCH', 'synthetic refusal')))
                with self.assertRaises(BrokerError) as caught:
                    self.read(broker)
                self.assertEqual(caught.exception.code, 'TARGET_MISMATCH')
                self.assertEqual(self.commands, [])
                self.assertFalse(hasattr(caught.exception, 'public_receipt'))

    def test_namespace_read_uses_only_the_fixed_sanitized_git_environment(self):
        broker = self.broker(['', ''])
        original = broker.runner
        environments = []
        def runner(argv, **kwargs):
            environments.append(dict(kwargs['env']))
            return original(argv, **kwargs)
        broker.runner = runner
        foreign = {'GIT_CONFIG_PARAMETERS': 'synthetic override', 'GIT_SSH_COMMAND': 'synthetic command',
                   'PYTHONPATH': '/synthetic/foreign', 'LD_PRELOAD': '/synthetic/foreign'}
        with patch.dict(os.environ, foreign), self.assertRaises(BrokerError) as caught:
            self.read(broker)
        self.assertEqual(caught.exception.code, 'REMOTE_CHANGE_ABSENT')
        self.assertEqual(len(environments), 2)
        for env in environments:
            self.assertTrue(set(foreign).isdisjoint(env))
            pairs = [(env['GIT_CONFIG_KEY_' + str(i)], env['GIT_CONFIG_VALUE_' + str(i)])
                     for i in range(int(env['GIT_CONFIG_COUNT']))]
            self.assertEqual(pairs[-3:], [('credential.helper', ''),
                                         ('credential.helper', broker.contract.raw['mac_host']['credential_helper']),
                                         ('credential.useHttpPath', 'true')])
            self.assertIn(('core.hooksPath', '/dev/null'), pairs)
            self.assertIn(('submodule.recurse', 'false'), pairs)
            self.assertEqual(env['PATH'], '/usr/bin:/bin')
            self.assertEqual(env['GIT_CONFIG_GLOBAL'], '/dev/null')
            self.assertEqual(env['GIT_TERMINAL_PROMPT'], '0')

    def test_explicit_absence_keeps_nonzero_contract_with_two_empty_observations(self):
        with self.assertRaises(BrokerError) as caught:
            self.read(self.broker(['', '']))
        self.assertEqual(caught.exception.code, 'REMOTE_CHANGE_ABSENT')
        proof = caught.exception.public_receipt
        self.assertEqual(proof['refs'], [])
        self.assertIsNone(proof['requested_head'])
        self.assertEqual(proof['scan_count'], 2)
        self.assertFalse(any(a[:2] == ['git', 'fetch'] for a in self.commands))

    def test_alternate_slug_is_reported_without_claiming_empty_namespace(self):
        other = 'b' * 40 + '\trefs/heads/change/333-other-scope\n'
        with self.assertRaises(BrokerError) as caught:
            self.read(self.broker([other, other]))
        self.assertEqual(caught.exception.public_receipt['refs'], [{'branch': 'change/333-other-scope', 'sha': 'b' * 40}])

    def test_present_exact_branch_fetches_and_compares_head_then_second_scan(self):
        line = 'a' * 40 + '\trefs/heads/change/333-pat-rotation-acceptance\n'
        receipt = self.read(self.broker([line, line]))
        self.assertEqual(receipt['namespace']['requested_head'], 'a' * 40)
        self.assertEqual([a[:2] for a in self.commands], [['git', 'ls-remote'], ['git', 'fetch'], ['git', 'rev-parse'], ['git', 'ls-remote']])

    def test_transport_error_is_not_absence(self):
        with self.assertRaises(BrokerError) as caught:
            self.read(self.broker([None]))
        self.assertEqual(caught.exception.code, 'TRANSPORT_ERROR')
        self.assertFalse(hasattr(caught.exception, 'public_receipt'))

    def test_namespace_movement_and_wrong_fetched_head_fail(self):
        line = 'a' * 40 + '\trefs/heads/change/333-pat-rotation-acceptance\n'
        for responses, fetched in [([line, ''], 'a' * 40), ([line, line], 'b' * 40), (['', line], 'a' * 40)]:
            with self.subTest(responses=responses), self.assertRaises(BrokerError) as caught:
                self.read(self.broker(responses, fetched=fetched))
            self.assertEqual(caught.exception.code, 'READ_COLLECTION_MOVED')

    def test_duplicate_foreign_malformed_and_oversized_refs_fail(self):
        line = 'a' * 40 + '\trefs/heads/change/333-pat-rotation-acceptance\n'
        for value in [line + line, 'a' * 40 + '\trefs/heads/change/334-other-scope\n', 'wrong', 'x' * 65537]:
            with self.subTest(value=value[:60]), self.assertRaises(BrokerError) as caught:
                self.read(self.broker([value]))
            self.assertIn(caught.exception.code, {'RESPONSE_SCHEMA_INVALID', 'READ_SCAN_BOUND'})

    def test_cli_absence_retains_exit20_and_public_receipt_without_success_stdout(self):
        broker = self.broker(['', ''])
        out, err = io.StringIO(), io.StringIO()
        with patch('aisoft_host_access.cli.HostAccessBroker', return_value=broker), redirect_stdout(out), redirect_stderr(err):
            code = main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                         'broker', '--project', 'aisoft-platform', '--operation', 'git.fetch.change',
                         '--branch', 'change/333-pat-rotation-acceptance'])
        self.assertEqual(code, 20)
        self.assertEqual(out.getvalue(), '')
        value = json.loads(err.getvalue())
        self.assertEqual(value['code'], 'REMOTE_CHANGE_ABSENT')
        self.assertEqual(value['public_receipt']['refs'], [])

    def test_maximum_ref_count_and_legacy_ref_are_bounded_and_sorted(self):
        lines = ['a' * 40 + '\trefs/heads/change/333\n']
        lines += ['b' * 40 + '\trefs/heads/change/333-scope-' + str(i) + '\n' for i in range(99)]
        with self.assertRaises(BrokerError) as caught:
            self.read(self.broker([''.join(lines), ''.join(reversed(lines))]))
        self.assertEqual(caught.exception.code, 'REMOTE_CHANGE_ABSENT')
        self.assertEqual(len(caught.exception.public_receipt['refs']), 100)
        lines.append('c' * 40 + '\trefs/heads/change/333-extra-scope\n')
        with self.assertRaises(BrokerError) as caught:
            self.read(self.broker([''.join(lines)]))
        self.assertEqual(caught.exception.code, 'READ_SCAN_BOUND')
        self.assertFalse(hasattr(caught.exception, 'public_receipt'))

    def test_control_ref_invalid_sha_and_foreign_names_never_prove_absence(self):
        line = 'a' * 40 + '\trefs/heads/change/333-other-scope'
        for raw in (line + '\r\n', line + '\u2028', line + '\x00\n', line + '\n\n',
                    'A' * 40 + '\trefs/heads/change/333-other-scope\n',
                    'a' * 40 + '\trefs/tags/change/333-other-scope\n',
                    'a' * 40 + '\trefs/heads/change/3333-other-scope\n', '\ud800'):
            with self.subTest(raw=repr(raw)), self.assertRaises(BrokerError) as caught:
                self.read(self.broker([raw]))
            self.assertEqual(caught.exception.code, 'RESPONSE_SCHEMA_INVALID')
            self.assertFalse(hasattr(caught.exception, 'public_receipt'))

    def test_second_scan_transport_or_fetch_failure_has_no_absence_receipt(self):
        line = 'a' * 40 + '\trefs/heads/change/333-pat-rotation-acceptance\n'
        for responses in (['', None], [line, None]):
            with self.subTest(responses=responses), self.assertRaises(BrokerError) as caught:
                self.read(self.broker(responses))
            self.assertEqual(caught.exception.code, 'TRANSPORT_ERROR')
            self.assertFalse(hasattr(caught.exception, 'public_receipt'))
        broker = self.broker([line, line])
        original = broker.runner
        def bad_fetch(argv, **kwargs):
            if argv[:2] == ['git', 'fetch']:
                return subprocess.CompletedProcess(argv, 1, '', 'private failure')
            return original(argv, **kwargs)
        broker.runner = bad_fetch
        with self.assertRaises(BrokerError) as caught:
            self.read(broker)
        self.assertEqual(caught.exception.code, 'TRANSPORT_ERROR')
        self.assertFalse(hasattr(caught.exception, 'public_receipt'))

    def test_cli_rejects_tampered_absence_receipt(self):
        broker = self.broker(['', ''])
        with self.assertRaises(BrokerError) as caught:
            self.read(broker)
        baseline = caught.exception.public_receipt
        for changed in ({'scan_count': True}, {'complete': False}, {'requested_head': 'a' * 40},
                        {'issue': 334}, {'repository': 'other/repo'}, {'extra': 1},
                        {'refs': [{'branch': 'change/334-other-scope', 'sha': 'a' * 40}]}):
            error = BrokerError('REMOTE_CHANGE_ABSENT', 'synthetic absence')
            error.public_receipt = copy.deepcopy(baseline)
            error.public_receipt.update(changed)
            broker = Mock()
            broker.execute.side_effect = error
            out, err = io.StringIO(), io.StringIO()
            with self.subTest(changed=changed), patch('aisoft_host_access.cli.HostAccessBroker', return_value=broker), redirect_stdout(out), redirect_stderr(err):
                code = main(['--access-manifest', str(ACCESS), '--governance-manifest', str(GOVERNANCE),
                             'broker', '--project', 'aisoft-platform', '--operation', 'git.fetch.change',
                             '--branch', 'change/333-pat-rotation-acceptance'])
            self.assertEqual(code, 20)
            self.assertEqual(out.getvalue(), '')
            value = json.loads(err.getvalue())
            self.assertEqual(value['code'], 'RESPONSE_SCHEMA_INVALID')
            self.assertNotIn('public_receipt', value)


class BoundedNamespaceProcesses(unittest.TestCase):
    def run_fixture(self, source, timeout=2):
        broker = HostAccessBroker(load_access_contract(ACCESS, GOVERNANCE), credentials=StaticCredentials())
        with tempfile.TemporaryDirectory() as checkout:
            return broker._change_read_command([sys.executable, '-c', source], checkout,
                                               os.environ, time.monotonic() + timeout)

    def test_actual_process_byte_limit_accepts_exact_limit_and_rejects_one_more(self):
        self.assertEqual(len(self.run_fixture('import sys; sys.stdout.write("x" * 65536)')), 65536)
        with self.assertRaises(BrokerError) as caught:
            self.run_fixture('import sys; sys.stdout.write("x" * 65537)')
        self.assertEqual(caught.exception.code, 'READ_SCAN_BOUND')

    def test_actual_process_timeout_kills_child_and_discards_partial_output(self):
        spawned = []
        original = subprocess.Popen
        def capture(*args, **kwargs):
            process = original(*args, **kwargs)
            spawned.append(process)
            return process
        with patch('aisoft_host_access.broker.subprocess.Popen', side_effect=capture), self.assertRaises(BrokerError) as caught:
            self.run_fixture('import sys,time; print("partial", flush=True); time.sleep(5)', timeout=0.1)
        self.assertEqual(caught.exception.code, 'READ_SCAN_TIME_BOUND')
        self.assertEqual(len(spawned), 1)
        self.assertIsNotNone(spawned[0].poll())

    def test_actual_process_failure_and_non_utf8_are_sanitized(self):
        for source, code in [('import sys; print("private", file=sys.stderr); sys.exit(1)', 'TRANSPORT_ERROR'),
                             ('import os; os.write(1, b"\\xff")', 'RESPONSE_SCHEMA_INVALID')]:
            with self.subTest(source=source), self.assertRaises(BrokerError) as caught:
                self.run_fixture(source)
            self.assertEqual(caught.exception.code, code)
            self.assertNotIn('private', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
