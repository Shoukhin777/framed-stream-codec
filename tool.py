# Created and owned by Shoukhin.
"""Bounded incremental length-prefixed framing."""
import struct

MAX_LIMIT = 64 * 1024 * 1024

def limit(value):
    if type(value) is not int or not 1 <= value <= MAX_LIMIT:
        raise ValueError("frame limit must be between 1 and 64 MiB")
    return value

def encode(payload, max_frame_bytes=1024*1024):
    maximum = limit(max_frame_bytes)
    if type(payload) is not bytes or len(payload)>maximum:
        raise ValueError("invalid payload")
    return struct.pack(">I",len(payload))+payload

class Decoder:
    def __init__(self,max_frame_bytes=1024*1024):
        self.maximum=limit(max_frame_bytes)
        self._header=bytearray()
        self._payload=bytearray()
        self._expected=None
        self._closed=False
        self._failed=False

    def _check(self):
        if self._closed or self._failed:
            raise ValueError("decoder is closed or invalid")

    def _fail(self,message):
        self._failed=True
        self._header.clear()
        self._payload.clear()
        self._expected=None
        raise ValueError(message)

    def feed(self,data):
        self._check()
        if type(data) is not bytes:
            raise ValueError("input must be immutable bytes")
        view=memoryview(data)
        out=[]
        pos=0
        while pos<len(view):
            if self._expected is None:
                take=min(4-len(self._header),len(view)-pos)
                self._header.extend(view[pos:pos+take]);pos+=take
                if len(self._header)<4:break
                size=struct.unpack(">I",self._header)[0]
                self._header.clear()
                if size>self.maximum:
                    self._fail("declared frame exceeds limit")
                if size==0:
                    out.append(b"")
                    continue
                self._expected=size
            take=min(self._expected-len(self._payload),len(view)-pos)
            self._payload.extend(view[pos:pos+take]);pos+=take
            if len(self._payload)==self._expected:
                out.append(bytes(self._payload))
                self._payload.clear()
                self._expected=None
        return out

    def finish(self):
        self._check()
        if self._header or self._expected is not None:
            self._fail("truncated stream")
        self._closed=True
