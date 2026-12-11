# Created and owned by Shoukhin.
import struct
import unittest
from tool import encode,Decoder
class Tests(unittest.TestCase):
    def test_fragmentation(self):
        wire=encode(b"abc")+encode(b"defgh")
        d=Decoder();out=[]
        for byte in wire:out.extend(d.feed(bytes([byte])))
        d.finish()
        self.assertEqual(out,[b"abc",b"defgh"])
    def test_coalesced(self):
        d=Decoder()
        self.assertEqual(d.feed(encode(b"")+encode(b"abc")+encode(b"")), [b"",b"abc",b""])
        d.finish()
    def test_every_split(self):
        wire=encode(b"abcd")+encode(b"x")
        for i in range(len(wire)+1):
            d=Decoder()
            self.assertEqual(d.feed(wire[:i])+d.feed(wire[i:]),[b"abcd",b"x"])
            d.finish()
    def test_oversized(self):
        d=Decoder(4)
        with self.assertRaises(ValueError):d.feed(struct.pack(">I",5))
        with self.assertRaises(ValueError):d.feed(b"")
    def test_truncated_header(self):
        d=Decoder();d.feed(b"\0\0")
        with self.assertRaises(ValueError):d.finish()
    def test_truncated_payload(self):
        d=Decoder();d.feed(encode(b"abc")[:-1])
        with self.assertRaises(ValueError):d.finish()
        with self.assertRaises(ValueError):d.finish()
    def test_limit_boundary(self):
        d=Decoder(3)
        self.assertEqual(d.feed(encode(b"abc",3)),[b"abc"])
        d.finish()
        with self.assertRaises(ValueError):d.feed(b"")
    def test_invalid(self):
        for value in (True,0,-1,2**32):
            with self.assertRaises(ValueError):Decoder(value)
        with self.assertRaises(ValueError):encode(bytearray(b"a"))
        with self.assertRaises(ValueError):encode(b"123",2)
        with self.assertRaises(ValueError):Decoder().feed("a")
