"""3x5 pixel font with filled counters. Each glyph is five rows of three bits, written as octal digits."""
import numpy as np
GLYPHS = {
  'A': "27755",
  'B': "67676",
  'C': "34443",
  'D': "67776",
  'E': "74647",
  'F': "74644",
  'G': "34553",
  'H': "55755",
  'I': "72227",
  'J': "11152",
  'K': "55655",
  'L': "44447",
  'M': "57755",
  'N': "65555",
  'O': "27772",
  'P': "67644",
  'Q': "27763",
  'R': "67655",
  'S': "34216",
  'T': "72222",
  'U': "55557",
  'V': "55552",
  'W': "55775",
  'X': "55255",
  'Y': "55222",
  'Z': "71247",
  '0': "77777",
  '1': "26227",
  '2': "71747",
  '3': "71717",
  '4': "55711",
  '5': "74717",
  '6': "74777",
  '7': "71122",
  '8': "77277",
  '9': "77717",
  ',': "00024",
  '.': "00002",
  '[': "64446",
  ']': "31113",
  '$': "36363",
  '!': "22202",
  '-': "00700",
  ':': "02020",
  '/': "11244",
  '+': "02720",
  ' ': "00000",
  '?': "61202",
  '=': "07070",
}
AT = np.zeros((128, 6, 4), bool)
for c, p in GLYPHS.items():
  for r, v in enumerate(p):
    for x in range(3): AT[ord(c), r, x] = int(v) >> (2 - x) & 1
def grid(lines, cols):
  """fixed pitch text block, 4x6 cells"""
  a = np.array([list(l[:cols].ljust(cols).encode('ascii', 'replace')) for l in lines], int)
  return AT[a].transpose(0, 2, 1, 3).reshape(len(lines) * 6, cols * 4)
# wider letters for proportional setting
WIDE = dict(W="10001 10001 10101 10101 01010",V="10001 10001 01010 01010 00100",N="1001 1101 1011 1001 1001",M="10001 11011 10101 10001 10001")
def width(t, z): return sum((len(WIDE[c].split()[0]) if c in WIDE else 3) + 1 for c in t) * z - z
def text(im, s, x, y, z):
  p = []
  for c in s: p += [np.array([[v == '1' for v in r] for r in WIDE[c].split()]) if c in WIDE else AT[ord(c), :5, :3], np.zeros((5, 1), bool)]
  g = np.hstack(p[:-1]).repeat(z, 0).repeat(z, 1); im[y:y + 5 * z, x:x + g.shape[1]][g] = 255
