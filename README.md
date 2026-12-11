# framed-stream-codec

Created and owned by Shoukhin.

Bounded incremental binary frame codec for fragmented and coalesced byte streams.

Python 3.10+. No external dependencies.

Import the codec as shown below.

```python
from tool import encode, Decoder
decoder = Decoder(1024)
wire = encode(b"sample", 1024)
assert decoder.feed(wire[:3]) == []
assert decoder.feed(wire[3:]) == [b"sample"]
decoder.finish()
```

Encodes a four-byte unsigned big-endian payload length followed by payload bytes. Empty frames are supported. Decoder input may arrive in fragments or contain multiple frames. A configurable positive size limit is enforced before buffering a payload; oversized lengths or a truncated final stream permanently invalidate the decoder. Each feed call returns complete payloads in order; the caller controls input batch size and must discard the decoder and any unpublished results if a feed fails. This library provides no sockets, encryption, integrity checking, authentication, or compression. Never use it as the sole protection for an untrusted network service.

Run tests: `python -m unittest -v`.

MIT License. See LICENSE.
