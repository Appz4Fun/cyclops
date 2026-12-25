import asyncio
import binascii
import io
import tempfile
import textwrap
import time
from pathlib import Path
import unittest


class FakeNntpServer:
    def __init__(
        self,
        *,
        stat_responses,
        username=None,
        password=None,
        initial_code="200 fake ready",
        greeting_delay=0,
        stat_delay=None,
        body_responses=None,
        body_delay=None,
    ):
        self.stat_responses = stat_responses
        self.username = username
        self.password = password
        self.initial_code = initial_code
        self.greeting_delay = greeting_delay
        self.stat_delay = stat_delay or {}
        self.body_responses = body_responses or {}
        self.body_delay = body_delay or {}
        self.server = None
        self.host = "127.0.0.1"
        self.port = None
        self.connection_count = 0
        self.commands = []
        self.stat_commands = []
        self.body_commands = []

    async def __aenter__(self):
        self.server = await asyncio.start_server(self._handle_client, self.host, 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, exc_type, exc, tb):
        self.server.close()
        await self.server.wait_closed()

    async def _handle_client(self, reader, writer):
        self.connection_count += 1
        if self.greeting_delay:
            await asyncio.sleep(self.greeting_delay)
        writer.write((self.initial_code + "\r\n").encode("ascii"))
        await writer.drain()
        authed = self.username is None

        try:
            while True:
                line = await reader.readline()
                if not line:
                    return
                command = line.decode("utf-8").rstrip("\r\n")
                self.commands.append(command)

                if command.startswith("AUTHINFO USER "):
                    if self.username is None:
                        writer.write(b"502 auth not required\r\n")
                        await writer.drain()
                        continue
                    if command[len("AUTHINFO USER ") :] != self.username:
                        writer.write(b"481 invalid username\r\n")
                        await writer.drain()
                        continue
                    writer.write(b"381 PASS required\r\n")
                    await writer.drain()
                    continue

                if command.startswith("AUTHINFO PASS "):
                    if self.password is None:
                        writer.write(b"502 auth not required\r\n")
                        await writer.drain()
                        continue
                    if command[len("AUTHINFO PASS ") :] != self.password:
                        writer.write(b"481 invalid password\r\n")
                        await writer.drain()
                        continue
                    authed = True
                    writer.write(b"281 authentication accepted\r\n")
                    await writer.drain()
                    continue

                if command.startswith("STAT "):
                    self.stat_commands.append(command[len("STAT ") :])
                    if self.username is not None and not authed:
                        writer.write(b"480 authentication required\r\n")
                        await writer.drain()
                        continue
                    message_id = command[len("STAT ") :]
                    delay = self.stat_delay.get(message_id, 0)
                    if delay:
                        await asyncio.sleep(delay)
                    code = self.stat_responses.get(message_id, 430)
                    writer.write(f"{code} {message_id}\r\n".encode("ascii"))
                    await writer.drain()
                    continue

                if command.startswith("BODY "):
                    self.body_commands.append(command[len("BODY ") :])
                    if self.username is not None and not authed:
                        writer.write(b"480 authentication required\r\n")
                        await writer.drain()
                        continue
                    message_id = command[len("BODY ") :]
                    delay = self.body_delay.get(message_id, 0)
                    if delay:
                        await asyncio.sleep(delay)
                    body = self.body_responses.get(message_id)
                    if body is None:
                        writer.write(f"430 {message_id}\r\n".encode("ascii"))
                        await writer.drain()
                        continue
                    writer.write(f"222 0 {message_id}\r\n".encode("ascii"))
                    for line in body:
                        if isinstance(line, str):
                            line = line.encode("latin-1")
                        if line.startswith(b"."):
                            line = b"." + line
                        writer.write(line + b"\r\n")
                    writer.write(b".\r\n")
                    await writer.drain()
                    continue

                writer.write(b"500 command unsupported\r\n")
                await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()


def make_nzb(contents):
    return textwrap.dedent(contents).lstrip()


def yenc_encode(data):
    encoded = bytearray()
    for byte in data:
        shifted = (byte + 42) % 256
        if shifted in (0, 10, 13, 61):
            encoded.append(61)
            encoded.append((shifted + 64) % 256)
        else:
            encoded.append(shifted)
    return bytes(encoded)


def yenc_body(data, *, crc=None):
    if crc is None:
        crc = binascii.crc32(data) & 0xFFFFFFFF
    return [
        f"=ybegin line=128 size={len(data)} name=test.bin".encode("ascii"),
        yenc_encode(data),
        f"=yend size={len(data)} crc32={crc:08x}".encode("ascii"),
    ]


class BrokenProgress:
    def write(self, text):
        raise BrokenPipeError("progress stream closed")

    def flush(self):
        raise BrokenPipeError("progress stream closed")


class TestVerifyNzbParsingAndConfig(unittest.TestCase):
    def test_parse_nzb_message_ids_streams_segment_text(self):
        import verify_nzb

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "sample.nzb"
            path.write_text(
                make_nzb(
                    """
                    <?xml version="1.0" encoding="utf-8"?>
                    <nzb>
                      <file>
                        <segments>
                          <segment>first@example.invalid</segment>
                          <segment>second@example.invalid</segment>
                        </segments>
                      </file>
                    </nzb>
                    """
                ),
                encoding="utf-8",
            )

            assert list(verify_nzb.parse_nzb_message_ids(path)) == [
                "first@example.invalid",
                "second@example.invalid",
            ]

    def test_parse_nzb_message_ids_reads_every_file_in_a_namespaced_nzb(self):
        import verify_nzb

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "sample.nzb"
            path.write_text(
                make_nzb(
                    """
                    <?xml version="1.0" encoding="utf-8"?>
                    <nzb xmlns="http://www.newzbin.com/DTD/2003/nzb">
                      <head><meta type="title">Sample</meta></head>
                      <file subject="one">
                        <groups><group>alt.binaries.test</group></groups>
                        <segments>
                          <segment number="1">one-1@example.invalid</segment>
                          <segment number="2">one-2@example.invalid</segment>
                        </segments>
                      </file>
                      <file subject="two">
                        <groups><group>alt.binaries.test</group></groups>
                        <segments>
                          <segment number="1">two-1@example.invalid</segment>
                        </segments>
                      </file>
                    </nzb>
                    """
                ),
                encoding="utf-8",
            )

            assert list(verify_nzb.parse_nzb_message_ids(path)) == [
                "one-1@example.invalid",
                "one-2@example.invalid",
                "two-1@example.invalid",
            ]

    def test_load_config_multiple_server_sections(self):
        import verify_nzb

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "nntp.ini"
            path.write_text(
                textwrap.dedent(
                    """
                    [server.primary]
                    host = news1.example.com
                    port = 563
                    ssl = true
                    username = alice
                    password = secret
                    max_connections = 2
                    timeout = 3.5

                    [server.secondary]
                    host = news2.example.com
                    port = 119
                    ssl = false
                    max_connections = 1
                    timeout = 8
                    """
                ).lstrip(),
                encoding="utf-8",
            )

            servers = verify_nzb.load_config(path)

            assert [server.name for server in servers] == ["primary", "secondary"]
            assert servers[0].host == "news1.example.com"
            assert servers[0].port == 563
            assert servers[0].ssl is True
            assert servers[0].username == "alice"
            assert servers[0].password == "secret"
            assert servers[0].max_connections == 2
            assert servers[0].timeout == 3.5
            assert servers[1].host == "news2.example.com"
            assert servers[1].ssl is False

    def test_yenc_body_validator_accepts_crc32(self):
        import verify_nzb

        result = verify_nzb.validate_yenc_body(yenc_body(b"hello world"))

        assert result.ok is True
        assert result.decoded_size == 11
        assert result.error is None

    def test_yenc_decoder_handles_escapes_and_every_byte_value(self):
        import verify_nzb

        payload = bytes(range(256)) * 4
        encoded = bytes((byte + 42) % 256 for byte in payload)
        escaped = b"".join(
            bytes([61, (byte + 64) % 256]) if byte in (0, 10, 13, 61) else bytes([byte])
            for byte in encoded
        )

        self.assertEqual(verify_nzb._decode_yenc_lines([escaped]), payload)
        self.assertEqual(verify_nzb._decode_yenc_lines([b"", b"=}=}", b"k"]), b"\x13\x13A")
        # An escaped "=" is data, not the start of another escape.
        self.assertEqual(verify_nzb._decode_yenc_lines([b"=="]), b"\xd3")
        for lines in ([b"="], [b"a="], [b"a=", b"b"], [b"==="]):
            with self.subTest(lines=lines), self.assertRaisesRegex(ValueError, "dangling"):
                verify_nzb._decode_yenc_lines(lines)

    def test_yenc_body_validator_rejects_bad_crc32(self):
        import verify_nzb

        result = verify_nzb.validate_yenc_body(yenc_body(b"hello world", crc=0))

        assert result.ok is False
        assert result.decoded_size == 11
        assert "crc32 mismatch" in result.error

    def test_yenc_body_validator_rejects_bad_ypart_range(self):
        import verify_nzb

        body = [
            b"=ybegin part=1 total=1 line=128 size=11 name=test.bin",
            b"=ypart begin=5 end=20",
            yenc_encode(b"hello world"),
            b"=yend size=11 pcrc32=0d4a1185",
        ]

        result = verify_nzb.validate_yenc_body(body)

        assert result.ok is False
        assert result.decoded_size == 11
        assert "ypart range mismatch" in result.error


class TestVerifyNzbAsync(unittest.IsolatedAsyncioTestCase):
    async def test_authentication_and_persistent_connection_reuse_stat_only(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<one@example.invalid>": 223,
                "<two@example.invalid>": 223,
            },
            username="alice",
            password="secret",
        ) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        f"""
                        <nzb>
                          <file><segments><segment>&lt;one@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;two@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        username = alice
                        password = secret
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    progress_stream=io.StringIO(),
                )

        assert summary.total_checked == 2
        assert summary.present == 2
        assert summary.missing == 0
        assert summary.error == 0
        assert server.connection_count == 1
        assert server.stat_commands == ["<one@example.invalid>", "<two@example.invalid>"]
        assert all(
            command.startswith("AUTHINFO ") or command.startswith("STAT ")
            for command in server.commands
        )

    async def test_stat_wraps_unbracketed_nzb_message_ids(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<bare@example.invalid>": 223,
            }
        ) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>bare@example.invalid</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    progress_stream=io.StringIO(),
                )

        assert summary.present == 1
        assert server.stat_commands == ["<bare@example.invalid>"]

    async def test_duplicate_segment_ids_deduplicate_network_checks_without_deadlock(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<dup@example.invalid>": 223,
            }
        ) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;dup@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;dup@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;dup@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                progress = io.StringIO()
                summary = await asyncio.wait_for(
                    verify_nzb.verify_nzb(
                        nzb_path,
                        config_path,
                        retries=0,
                        progress_stream=progress,
                    ),
                    timeout=2,
                )

        assert summary.total_checked == 3
        assert summary.present == 1
        assert summary.missing == 0
        assert summary.error == 0
        assert server.stat_commands == ["<dup@example.invalid>"]

    async def test_enqueue_unique_message_updates_pending_counter_atomically(self):
        import verify_nzb

        server = verify_nzb.ServerConfig(
            name="primary",
            host="127.0.0.1",
            port=119,
            ssl=False,
            username=None,
            password=None,
            max_connections=1,
            timeout=1,
        )
        verifier = verify_nzb._Verifier([server], retries=0, progress_stream=io.StringIO())
        verifier.states["<one@example.invalid>"] = verify_nzb._MessageState()

        queued = await verifier._enqueue_message("<one@example.invalid>")

        assert queued is True
        assert verifier._pending_messages == 1

    async def test_in_flight_duplicate_message_is_not_queued_again(self):
        import verify_nzb

        server = verify_nzb.ServerConfig(
            name="primary",
            host="127.0.0.1",
            port=119,
            ssl=False,
            username=None,
            password=None,
            max_connections=1,
            timeout=1,
        )
        verifier = verify_nzb._Verifier([server], retries=0, progress_stream=io.StringIO())
        verifier.states["<one@example.invalid>"] = verify_nzb._MessageState()
        assert await verifier._enqueue_message("<one@example.invalid>") is True

        job = await verifier._take_job(0)
        duplicate_queued = await verifier._enqueue_message("<one@example.invalid>")

        assert job is not None
        assert duplicate_queued is False
        assert verifier._pending_messages == 1

    async def test_deferred_job_goes_only_to_its_target_server(self):
        import verify_nzb

        servers = [
            verify_nzb.ServerConfig(
                name=name,
                host="127.0.0.1",
                port=119,
                ssl=False,
                username=None,
                password=None,
                max_connections=1,
                timeout=1,
            )
            for name in ("primary", "backup")
        ]
        verifier = verify_nzb._Verifier(servers, retries=0, progress_stream=io.StringIO())
        first, second = "<one@example.invalid>", "<two@example.invalid>"
        for message_id in (first, second):
            verifier.states[message_id] = verify_nzb._MessageState()
            assert await verifier._enqueue_message(message_id) is True

        assert (await verifier._take_job(0)).message_id == first
        async with verifier.job_condition:
            verifier._defer_message_locked(first, 1)

        # The deferred job must not block or reach the server that already tried it.
        assert (await verifier._take_job(0)).message_id == second
        with self.assertRaises(asyncio.TimeoutError):
            await asyncio.wait_for(verifier._take_job(0), timeout=0.05)
        # New messages go ahead of a server's deferred re-checks.
        third = "<three@example.invalid>"
        verifier.states[third] = verify_nzb._MessageState()
        assert await verifier._enqueue_message(third) is True
        assert (await verifier._take_job(1)).message_id == third
        deferred = await verifier._take_job(1)
        assert deferred.message_id == first
        assert deferred.target_server_index == 1

    async def test_non_ascii_message_id_finishes_as_error_without_deadlock(self):
        import verify_nzb

        async with FakeNntpServer(stat_responses={}) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                missing_output = tmp / "missing.txt"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>snow☃@example.invalid</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await asyncio.wait_for(
                    verify_nzb.verify_nzb(
                        nzb_path,
                        config_path,
                        retries=0,
                        missing_output=missing_output,
                        progress_stream=io.StringIO(),
                    ),
                    timeout=2,
                )

                output = missing_output.read_text(encoding="utf-8").splitlines()

        assert summary.total_checked == 1
        assert summary.present == 0
        assert summary.missing == 0
        assert summary.error == 1
        assert output == ["snow☃@example.invalid\terror"]

    async def test_progress_output_is_in_place_with_final_newline(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<one@example.invalid>": 223,
                "<two@example.invalid>": 223,
            }
        ) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;one@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;two@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                progress = io.StringIO()
                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    progress_stream=progress,
                )

        output = progress.getvalue()
        assert summary.present == 2
        assert output.count("\r") >= 2
        assert output.count("\n") == 1
        assert output.endswith("\n")

    async def test_broken_progress_stream_does_not_deadlock_completion(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<one@example.invalid>": 223,
            }
        ) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;one@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await asyncio.wait_for(
                    verify_nzb.verify_nzb(
                        nzb_path,
                        config_path,
                        retries=0,
                        progress_stream=BrokenProgress(),
                    ),
                    timeout=2,
                )

        assert summary.total_checked == 1
        assert summary.present == 1
        assert summary.missing == 0
        assert summary.error == 0

    async def test_shared_queue_keeps_fast_workers_busy(self):
        import verify_nzb

        slow_responses = {f"<slow-{index}@example.invalid>": 430 for index in range(8)}
        fast_responses = {f"<slow-{index}@example.invalid>": 223 for index in range(8)}

        async with FakeNntpServer(
            stat_responses=slow_responses,
            stat_delay={message_id: 0.2 for message_id in slow_responses},
        ) as slow_server, FakeNntpServer(
            stat_responses=fast_responses,
        ) as fast_server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;slow-0@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-1@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-2@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-3@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-4@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-5@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-6@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;slow-7@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {slow_server.host}
                        port = {slow_server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1

                        [server.secondary]
                        host = {fast_server.host}
                        port = {fast_server.port}
                        ssl = false
                        max_connections = 4
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    progress_stream=io.StringIO(),
                )

        assert summary.total_checked == 8
        assert summary.present == 8
        assert len(slow_server.stat_commands) < 8
        assert len(fast_server.stat_commands) > len(slow_server.stat_commands)
        assert slow_server.connection_count == 1
        assert fast_server.connection_count == 4

    async def test_active_active_multi_server_behavior_and_cross_server_verification(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<one@example.invalid>": 430,
                "<two@example.invalid>": 223,
            }
        ) as server_a, FakeNntpServer(
            stat_responses={
                "<one@example.invalid>": 223,
                "<two@example.invalid>": 430,
            }
        ) as server_b:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;one@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;two@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server_a.host}
                        port = {server_a.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1

                        [server.secondary]
                        host = {server_b.host}
                        port = {server_b.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    progress_stream=io.StringIO(),
                )

        assert summary.total_checked == 2
        assert summary.present == 2
        assert summary.missing == 0
        assert summary.error == 0
        assert server_a.connection_count == 1
        assert server_b.connection_count == 1
        assert "<one@example.invalid>" in server_a.stat_commands
        assert "<one@example.invalid>" in server_b.stat_commands
        assert "<two@example.invalid>" in server_a.stat_commands
        assert "<two@example.invalid>" in server_b.stat_commands

    async def test_timeout_and_transient_error_yields_error_and_missing_output(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={"<missing@example.invalid>": 430}
        ) as server_a, FakeNntpServer(
            stat_responses={"<missing@example.invalid>": 430},
            stat_delay={"<missing@example.invalid>": 0.25},
        ) as server_b:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                missing_output = tmp / "missing.txt"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;missing@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server_a.host}
                        port = {server_a.port}
                        ssl = false
                        max_connections = 1
                        timeout = 0.05

                        [server.secondary]
                        host = {server_b.host}
                        port = {server_b.port}
                        ssl = false
                        max_connections = 1
                        timeout = 0.05
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    missing_output=missing_output,
                    progress_stream=io.StringIO(),
                )

                output = missing_output.read_text(encoding="utf-8").splitlines()

        assert summary.total_checked == 1
        assert summary.present == 0
        assert summary.missing == 0
        assert summary.error == 1
        assert output == ["<missing@example.invalid>\terror"]

    async def test_deep_check_all_sampled_bodies_reports_ok_and_corrupt(self):
        import verify_nzb

        async with FakeNntpServer(
            stat_responses={
                "<good@example.invalid>": 223,
                "<bad@example.invalid>": 223,
            },
            body_responses={
                "<good@example.invalid>": yenc_body(b"good-data"),
                "<bad@example.invalid>": yenc_body(b"bad-data", crc=0),
            },
        ) as server:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                nzb_path = tmp / "input.nzb"
                config_path = tmp / "nntp.ini"
                deep_output = tmp / "deep.txt"
                nzb_path.write_text(
                    make_nzb(
                        """
                        <nzb>
                          <file><segments><segment>&lt;good@example.invalid&gt;</segment></segments></file>
                          <file><segments><segment>&lt;bad@example.invalid&gt;</segment></segments></file>
                        </nzb>
                        """
                    ),
                    encoding="utf-8",
                )
                config_path.write_text(
                    textwrap.dedent(
                        f"""
                        [server.primary]
                        host = {server.host}
                        port = {server.port}
                        ssl = false
                        max_connections = 1
                        timeout = 1
                        """
                    ).lstrip(),
                    encoding="utf-8",
                )

                summary = await verify_nzb.verify_nzb(
                    nzb_path,
                    config_path,
                    retries=0,
                    progress_stream=io.StringIO(),
                    deep_check=True,
                    sample_percent=100,
                    sample_seed=7,
                    deep_output=deep_output,
                )

                output = deep_output.read_text(encoding="utf-8").splitlines()

        assert summary.present == 2
        assert summary.deep is not None
        assert summary.deep.sampled == 2
        assert summary.deep.ok == 1
        assert summary.deep.corrupt == 1
        assert summary.deep.error == 0
        assert summary.deep.body_requests == 2
        assert sorted(server.body_commands) == ["<bad@example.invalid>", "<good@example.invalid>"]
        assert all(not command.startswith(("HEAD ", "ARTICLE ")) for command in server.commands)
        assert any(line.startswith("<good@example.invalid>\tok\t") for line in output)
        assert any(line.startswith("<bad@example.invalid>\tcorrupt\t") for line in output)

    def test_cli_accepts_deep_check_options(self):
        import verify_nzb

        args = verify_nzb.build_arg_parser().parse_args(
            [
                "input.nzb",
                "--config",
                "nntp.ini",
                "--deep-check",
                "--sample-percent",
                "2.5",
                "--sample-seed",
                "123",
                "--deep-output",
                "deep.txt",
            ]
        )

        assert args.deep_check is True
        assert args.sample_percent == 2.5
        assert args.sample_seed == 123
        assert args.deep_output == Path("deep.txt")


if __name__ == "__main__":
    unittest.main()
