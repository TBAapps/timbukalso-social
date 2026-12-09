# Channel styles (style test v1, Dec 8 2026)

Nick's brief: three faceless channels, 8-15 min videos, 3-5 a week eventually, no character animation. Styles must
be our own: "It can be a known style but I want to make sure the look of our videos are unique enough to not be
copying others and not be what other claude users would get as output". The trades channel should look different.

Rule: the image model only makes the illustration plates. Everything that identifies the channel is built in code
(style-test/frames.py): typography, frame devices, colour rules, paper, recurring segments. So the look can't be
reproduced by prompting.

## Stoicism (true stories of Stoics and famous people living it)
- Plates: two-block relief woodcut. Black carved line + ONE extra colour, oxblood red (122,28,30), slightly
  mis-registered. Warm rag paper.
- Type: Cinzel (inscription caps) for titles/chapters, Cormorant for quotes.
- Devices: the vertical oxblood rule beside every title; roman-numeral chapter bars; quote cards in a double
  carved frame with source + translation credit (public-domain translations only, e.g. Carter 1758).

## Small histories (niche, little-known stories)
- Plates: 19th-century naturalist atlas. Copperplate engraving + hand-tinted watercolour, cream laid paper.
- Type: IM Fell English (roman + italic).
- Devices: every video is a numbered "Plate No."; objects get "Fig." specimen label cards; chapters open on an
  oval vignette "Chapter the first ...". Accent teal (46,112,112), ink sepia.

## Trades business (real numbers)
- Plates: mid-century shop manual / screen print. Three inks only: charcoal, safety orange, off-white on kraft,
  halftone, offset registration.
- Type: Archivo Black for heads, Courier Prime for numbers and notes.
- Devices: the JOB TICKET numbers card (recurring segment), "02 PRICING" chapter bars with hazard stripe,
  receipt tape motif.

Fonts are OFL from google/fonts (channels/fonts).
