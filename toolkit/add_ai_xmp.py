"""Add an XMP packet (IPTC DigitalSourceType = trainedAlgorithmicMedia) to an MP4 as a top-level 'uuid' box,
so platforms that read IPTC/XMP signals can auto-label the video as AI-generated. Usage: add_ai_xmp.py in.mp4 out.mp4"""
import sys, struct
XMP_UUID = bytes.fromhex('BE7ACFCB97A942E89C71999491E3AFAC')
xmp = ('<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>'
 '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
 '<rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" '
 'xmlns:dc="http://purl.org/dc/elements/1.1/">'
 '<Iptc4xmpExt:DigitalSourceType>http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia</Iptc4xmpExt:DigitalSourceType>'
 '<dc:description><rdf:Alt><rdf:li xml:lang="x-default">AI-generated reconstruction (Sounds Fake)</rdf:li></rdf:Alt></dc:description>'
 '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>').encode('utf-8')
data = open(sys.argv[1],'rb').read()
box = struct.pack('>I4s', 8+16+len(xmp), b'uuid') + XMP_UUID + xmp
# append at end of file (top level) - does not disturb moov/mdat offsets
open(sys.argv[2],'wb').write(data + box)
