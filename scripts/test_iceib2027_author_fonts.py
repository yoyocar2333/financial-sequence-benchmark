"""Font-package engineering checks; no native Word or financial validation claims."""
import struct,unittest
from iceib2027_embed_author_fonts import obfuscate,embedding_bits

class AuthorFontPackage(unittest.TestCase):
    def test_obfuscation_only_changes_first_32_bytes_and_is_reversible(self):
        raw=bytes(range(128));key='{00112233-4455-6677-8899-AABBCCDDEEFF}'
        encoded=obfuscate(raw,key)
        self.assertNotEqual(encoded[:32],raw[:32]);self.assertEqual(encoded[32:],raw[32:])
        self.assertEqual(obfuscate(encoded,key),raw)
        self.assertEqual(encoded[0],255)

    def test_embedding_rights_are_read_from_os2_not_assumed(self):
        # A synthetic sfnt directory tests parsing only; it is never used as a font.
        raw=bytearray(64);struct.pack_into('>H',raw,4,1)
        struct.pack_into('>4sIII',raw,12,b'OS/2',0,32,16)
        struct.pack_into('>H',raw,40,2);self.assertEqual(embedding_bits(raw),2)
        struct.pack_into('>H',raw,40,0);self.assertEqual(embedding_bits(raw),0)

if __name__=='__main__':unittest.main()
